import pytest
from fastapi.testclient import TestClient
from app.main import create_app
@pytest.fixture
def client(tmp_path):
    with TestClient(create_app(f'sqlite:///{tmp_path / "test.db"}')) as c: yield c
@pytest.fixture
def auth(client):
    return {'Authorization':'Bearer '+client.post('/login',json={'usuario':'ana','password':'NutriDemo2026!'}).json()['token']}
@pytest.fixture
def ingrediente(client,auth):
    return client.post('/ingredientes',headers=auth,json={'nombre':'Arroz','precio':4000,'calorias':100}).json()
