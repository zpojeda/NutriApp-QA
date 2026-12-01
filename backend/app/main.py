import os, secrets, hashlib, hmac
from datetime import datetime, timedelta, timezone
from contextlib import asynccontextmanager
import jwt
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, ForeignKey, event, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session
from app.calculos import calcular

class Base(DeclarativeBase): pass
class Ingrediente(Base):
    __tablename__ = 'ingredientes'
    id: Mapped[int] = mapped_column(primary_key=True)
    usuario: Mapped[str]
    nombre: Mapped[str]
    precio: Mapped[float]
    calorias: Mapped[float]
class Receta(Base):
    __tablename__ = 'recetas'
    id: Mapped[int] = mapped_column(primary_key=True)
    usuario: Mapped[str]
    nombre: Mapped[str]
    porciones: Mapped[int]
class Detalle(Base):
    __tablename__ = 'detalles'
    id: Mapped[int] = mapped_column(primary_key=True)
    receta_id: Mapped[int] = mapped_column(ForeignKey('recetas.id'))
    ingrediente_id: Mapped[int] = mapped_column(ForeignKey('ingredientes.id'))
    cantidad: Mapped[float]
class EntradaIngrediente(BaseModel):
    nombre: str = Field(min_length=3, max_length=100)
    precio: float = Field(gt=0, le=100000000)
    calorias: float = Field(ge=0, le=100000)
class Item(BaseModel):
    ingrediente_id: int = Field(gt=0)
    cantidad: float = Field(gt=0, le=10000)
class EntradaReceta(BaseModel):
    nombre: str = Field(min_length=3, max_length=100)
    porciones: int = Field(gt=0, le=1000)
    items: list[Item] = Field(min_length=1, max_length=100)
class Credenciales(BaseModel):
    usuario: str
    password: str

def create_app(url=None):
    engine = create_engine(url or os.getenv('DATABASE_URL','sqlite:///./nutriapp.db'), connect_args={'check_same_thread':False})
    @event.listens_for(engine, 'connect')
    def fk(conn, _): conn.execute('PRAGMA foreign_keys=ON')
    @asynccontextmanager
    async def lifespan(app):
        Base.metadata.create_all(engine)
        yield
        engine.dispose()
    app = FastAPI(title='NutriApp', lifespan=lifespan)
    app.add_middleware(CORSMiddleware, allow_origins=['http://localhost:5173','http://127.0.0.1:5173'], allow_methods=['*'], allow_headers=['*'])
    secret = os.getenv('JWT_SECRET') or secrets.token_hex(32)
    # Cuentas locales de demostración; no destinadas a producción.
    salt = secrets.token_bytes(16)
    def hash_pw(p): return hashlib.scrypt(p.encode(), salt=salt, n=16384,r=8,p=1)
    cuentas = {u:hash_pw(os.getenv('DEMO_PASSWORD','NutriDemo2026!')) for u in ('ana','luis')}
    def db():
        with Session(engine) as s: yield s
    bearer = HTTPBearer(auto_error=False)
    def usuario(c: HTTPAuthorizationCredentials | None = Depends(bearer)):
        try:
            if not c: raise ValueError()
            return jwt.decode(c.credentials,secret,algorithms=['HS256'],options={'require':['exp','sub']})['sub']
        except (jwt.InvalidTokenError,ValueError): raise HTTPException(401,'Autenticación requerida')
    def propio(s, modelo, id, u):
        obj=s.get(modelo,id)
        if not obj: raise HTTPException(404,'Recurso inexistente')
        if obj.usuario != u: raise HTTPException(403,'Acceso denegado')
        return obj
    def datos(i): return {k:getattr(i,k) for k in ('id','nombre','precio','calorias')}
    def resumen(s,r):
        items=[dict(cantidad=d.cantidad,precio=i.precio,calorias=i.calorias) for d,i in s.execute(select(Detalle,Ingrediente).join(Ingrediente).where(Detalle.receta_id==r.id))]
        return dict(id=r.id,nombre=r.nombre,porciones=r.porciones,**calcular(items,r.porciones))
    @app.get('/health')
    def health(): return {'status':'ok'}
    @app.post('/login')
    def login(c:Credenciales):
        if c.usuario not in cuentas or not hmac.compare_digest(hash_pw(c.password),cuentas[c.usuario]): raise HTTPException(401,'Credenciales inválidas')
        return {'token':jwt.encode({'sub':c.usuario,'exp':datetime.now(timezone.utc)+timedelta(hours=2)},secret,algorithm='HS256')}
    @app.get('/ingredientes')
    def listar(u=Depends(usuario),s=Depends(db)): return [datos(i) for i in s.scalars(select(Ingrediente).where(Ingrediente.usuario==u))]
    @app.post('/ingredientes',status_code=201)
    def crear(e:EntradaIngrediente,u=Depends(usuario),s=Depends(db)):
        i=Ingrediente(usuario=u,**e.model_dump()); s.add(i); s.commit(); s.refresh(i); return datos(i)
    @app.get('/ingredientes/{id}')
    def consultar(id:int,u=Depends(usuario),s=Depends(db)): return datos(propio(s,Ingrediente,id,u))
    @app.put('/ingredientes/{id}')
    def actualizar(id:int,e:EntradaIngrediente,u=Depends(usuario),s=Depends(db)):
        i=propio(s,Ingrediente,id,u)
        for k,v in e.model_dump().items(): setattr(i,k,v)
        s.commit(); return datos(i)
    @app.delete('/ingredientes/{id}',status_code=204)
    def eliminar(id:int,u=Depends(usuario),s=Depends(db)):
        i=propio(s,Ingrediente,id,u)
        if s.scalar(select(Detalle.id).where(Detalle.ingrediente_id==id).limit(1)): raise HTTPException(409,'Ingrediente asociado a una receta')
        s.delete(i); s.commit()
    @app.get('/recetas')
    def recetas(u=Depends(usuario),s=Depends(db)): return [resumen(s,r) for r in s.scalars(select(Receta).where(Receta.usuario==u))]
    @app.post('/recetas',status_code=201)
    def receta(e:EntradaReceta,u=Depends(usuario),s=Depends(db)):
        for i in e.items: propio(s,Ingrediente,i.ingrediente_id,u)
        r=Receta(usuario=u,nombre=e.nombre,porciones=e.porciones); s.add(r); s.flush()
        for i in e.items: s.add(Detalle(receta_id=r.id,**i.model_dump()))
        s.commit(); return resumen(s,r)
    @app.patch('/recetas/{id}')
    def renombrar(id:int,nombre:str,u=Depends(usuario),s=Depends(db)):
        r=propio(s,Receta,id,u)
        if not 3<=len(nombre)<=100: raise HTTPException(422,'Nombre inválido')
        r.nombre=nombre; s.commit(); return resumen(s,r)
    return app
app=create_app()
