def test_persistencia(client,auth,ingrediente):
    assert client.get('/ingredientes/'+str(ingrediente['id']),headers=auth).json()==ingrediente
def test_receta(client,auth,ingrediente):
    segundo=client.post('/ingredientes',headers=auth,json={'nombre':'Pollo','precio':8000,'calorias':200}).json()
    r=client.post('/recetas',headers=auth,json={'nombre':'Almuerzo','porciones':4,'items':[{'ingrediente_id':i['id'],'cantidad':1} for i in (ingrediente,segundo)]})
    assert r.status_code==201 and r.json()['por_porcion']==3000
    assert client.get('/recetas',headers=auth).json()[0]==r.json()
def test_restriccion(client,auth,ingrediente):
    r=client.post('/recetas',headers=auth,json={'nombre':'Arroz cocido','porciones':1,'items':[{'ingrediente_id':ingrediente['id'],'cantidad':1}]})
    assert r.status_code==201
    assert client.delete('/ingredientes/'+str(ingrediente['id']),headers=auth).status_code==409
