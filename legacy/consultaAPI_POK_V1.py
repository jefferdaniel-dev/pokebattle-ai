# pip install requests
# pip install Pillow

import requests
import os
from PIL import Image
from io import BytesIO
import time

def limpiar_consola():
    os.system('cls' if os.name == 'nt' else 'clear')

# Función para mostrar la imagen usando Pillow
def mostrar_imagen(identifier):
    # URL de la imagen
    url = f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/{identifier_pokemon}.png"
    # Realizar la solicitud a la URL
    response = requests.get(url)
    # Abrir la imagen usando Pillow
    img = Image.open(BytesIO(response.content))
    # Mostrar la imagen
    img.show()
    # Esperar 3 segundos antes de cerrar la imagen
    time.sleep(1)
    img.close()

while True:
    limpiar_consola()
    
    # Solicitar el ID del Pokémon al usuario
    identifier = input("Ingresa el código del Pokémon: ")

    # URL para obtener la información del Pokémon
    url = f'https://pokeapi.co/api/v2/pokemon/{identifier}'
    
    try:
        # Realizar la solicitud GET a la PokeAPI
        response = requests.get(url)
        response.raise_for_status()  # Verificar si la solicitud fue exitosa

        # Convertir la respuesta JSON en un diccionario
        data = response.json()

        # Obtener y mostrar el nombre del Pokémon
        name_pokemon = data['name'].capitalize()
        identifier_pokemon = data['id']
        
        display_image = input(f"Deseas ver a {name_pokemon} (s/n): ").strip().lower()
        limpiar_consola()
        
        print('\n******************************')
        print(f"**** {name_pokemon} {identifier_pokemon} ****")
        
        # Mostrar la imagen del Pokémon
        if display_image != "n":
            mostrar_imagen(identifier)

        # Iterar sobre las estadísticas y mostrarlas
        for stat in data['stats']:
            base_stat = stat['base_stat']
            effort = stat['effort']
            stat_name = stat['stat']['name'].capitalize()
            if effort > 0:
                print(f"{stat_name}: {base_stat} / Effort: {effort}")
            else:
                print(f"{stat_name}: {base_stat}")
        
        # Obtener y mostrar los tipos del Pokémon
        elementType = " ".join([types['type']['name'].capitalize() for types in data['types']])
        print(f"Type: {elementType}")

        print('******************************')

    except requests.exceptions.HTTPError:
        print("Error: No se encontró un Pokémon con ese código.")
    except requests.exceptions.RequestException as e:
        print(f"Error en la solicitud: {e}")
    
    # Preguntar si el usuario quiere realizar otra consulta
    continue_consulting = input("\n¿Deseas consultar otro Pokémon? (s/n): ").strip().lower()
    
    if continue_consulting == 'n':
        print("Saliendo del programa. ¡Hasta luego!")
        break
