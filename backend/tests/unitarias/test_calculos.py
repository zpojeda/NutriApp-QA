import pytest
from app.calculos import calcular
items=[{'precio':4000,'calorias':100,'cantidad':1},{'precio':8000,'calorias':200,'cantidad':1}]
def test_costo(): assert calcular(items,4)['costo']==12000
def test_porcion(): assert calcular(items,4)['por_porcion']==3000
def test_calorias(): assert calcular(items,4)['calorias']==300
def test_cantidad_negativa():
    with pytest.raises(ValueError): calcular([dict(items[0],cantidad=-1)],4)
def test_cero_porciones():
    with pytest.raises(ValueError): calcular(items,0)
