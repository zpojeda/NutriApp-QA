def test_sin_token(client): assert client.get('/ingredientes').status_code==401
def test_token_invalido(client): assert client.get('/ingredientes',headers={'Authorization':'Bearer invalido'}).status_code==401
def test_otro_usuario(client,auth,ingrediente):
    r=client.post('/recetas',headers=auth,json={'nombre':'Arroz cocido','porciones':1,'items':[{'ingrediente_id':ingrediente['id'],'cantidad':1}]})
    assert r.status_code==201
    token=client.post('/login',json={'usuario':'luis','password':'NutriDemo2026!'}).json()['token']
    assert client.patch(f"/recetas/{r.json()['id']}?nombre=Intruso",headers={'Authorization':'Bearer '+token}).status_code==403
