import requests

def obtener_poder_movimiento(identifier):
    # Consultar la información del Pokémon
    url = f'https://pokeapi.co/api/v2/pokemon/{identifier}'
    response = requests.get(url)
    data = response.json()

    # Iterar por los movimientos del Pokémon
    for move in data['moves']:
        move_name = move['move']['name']
        move_url = move['move']['url']
        
        # Obtener la información detallada del movimiento
        move_response = requests.get(move_url)
        move_data = move_response.json()

        # Verificar si el movimiento tiene un poder definido
        if 'power' in move_data:
            power = move_data['power']
            print(f"Movimiento: {move_name.capitalize()}, Poder: {power}")
        else:
            print(f"Movimiento: {move_name.capitalize()} no tiene poder definido.")

# Ejemplo de uso con el Pokémon Bulbasaur (ID 1)
obtener_poder_movimiento(6)
