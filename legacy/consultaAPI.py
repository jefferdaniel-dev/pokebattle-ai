# pip install requests
import requests

# URL para obtener las tasas de cambio de MXN a todas las monedas
# url = 'https://open.er-api.com/v6/latest/USD'
url = 'https://open.er-api.com/v6/latest/CRC'

response = requests.get(url)
data = response.json()

# Verifica si la solicitud fue exitosa
if data['result'] == 'success':
    # Obtén el precio del peso mexicano en términos de dolares
    mxn_to_usd = data['rates']['USD']
    print(f"1 MXN = {round(mxn_to_usd,6)} CRC")
else:
    print("Error al obtener las tasas de cambio:", data['error-type'])
    mxn_to_usd = 0.058
    print(f"Vamos a usar un valor promedio {mxn_to_usd} USD")
    print(mxn_to_usd)
