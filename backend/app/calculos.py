from decimal import Decimal, ROUND_HALF_UP

def calcular(items, porciones):
    if porciones <= 0 or not items or any(i['cantidad'] <= 0 for i in items):
        raise ValueError('Cantidades y porciones deben ser positivas')
    costo = sum(Decimal(str(i['precio'])) * Decimal(str(i['cantidad'])) for i in items)
    calorias = sum(i['calorias'] * i['cantidad'] for i in items)
    return {'costo': float(costo.quantize(Decimal('.01'), rounding=ROUND_HALF_UP)), 'por_porcion': float((costo / porciones).quantize(Decimal('.01'), rounding=ROUND_HALF_UP)), 'calorias': calorias}
