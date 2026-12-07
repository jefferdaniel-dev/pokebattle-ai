# C:\Users\jromeroa\AppData\Local\Programs\Python\Python312\python.exe -m pip install xxxx
# pip install requests
# pip install Pillow
# pip install colorama

import requests
import os
import random
from PIL import Image
from io import BytesIO
import time
from colorama import init, Fore, Style
import sys

# Inicializar colorama para que funcione en Windows
init(autoreset=True)

nivel = 50
poder = 20

def limpiar_consola():
    os.system('cls' if os.name == 'nt' else 'clear')

def battle(pokemon1, pokemon2):
    flag_pokemon1 = True
    flag_pokemon2 = True
 
    if pokemon1.speed > pokemon2.speed and flag_pokemon1:
        dano = (((2 * nivel / 5 + 2) * poder * pokemon1.attack / pokemon2.defense) / 50) + 2
        pokemon2.hp -= dano
        if pokemon2.hp <= 0:
            print(Fore.GREEN + f"Your {pokemon1.name_pokemon} wins")
            pokemon1.mostrar_imagen()
        else:
            print(Fore.CYAN + f"Effective {pokemon1.name_pokemon} attack, {pokemon2.name_pokemon} {power_bar(pokemon2.hp,pokemon2.full_power)}")
            flag_pokemon1 = False
            flag_pokemon2 = True
            pokemon1.speed, pokemon2.speed = pokemon2.speed, pokemon1.speed
            battle(pokemon1, pokemon2)

    elif pokemon2.speed > pokemon1.speed and flag_pokemon2:
        dano = (((2 * nivel / 5 + 2) * poder * pokemon2.attack / pokemon1.defense) / 50) + 2
        pokemon1.hp -= dano
        if pokemon1.hp <= 0:
            print(Fore.RED + f"{pokemon1.name_pokemon} Lost")
            pokemon2.mostrar_imagen()
        else:
            print(Fore.MAGENTA + f"Effective {pokemon2.name_pokemon} attack, {pokemon1.name_pokemon} {power_bar(pokemon1.hp,pokemon1.full_power)}")
            flag_pokemon1 = True
            flag_pokemon2 = False
            pokemon1.speed, pokemon2.speed = pokemon2.speed, pokemon1.speed
            battle(pokemon1, pokemon2)

    elif pokemon1.speed == pokemon2.speed:
        random_attack = random.choice([pokemon1, pokemon2])
        random_attack.speed += 1
        battle(pokemon1, pokemon2)
    else:
        print(f"No encontramos ningun lado:\nPkemon1:{pokemon1.speed}\nPokemon2:{pokemon2.speed}")        

def power_bar(current_value, max_value, length=20):
        percentage = current_value / max_value
        filled_length = int(length * percentage)
        bar = '█' * filled_length + '-' * (length - filled_length)
        return f"Hp: [{bar}] {int(current_value)}/{max_value}"
        # return f"Hp: [{bar}]"

class Pokemon:
    def __init__(self, name_pokemon, identifier_pokemon, hp, effort_hp, attack, effort_attack,
                 defense, effort_defense, special_attack, effort_special_attack,
                 special_defense, effort_special_defense, speed, effort_speed, elementType, full_power):
        self.name_pokemon = name_pokemon
        self.identifier_pokemon = identifier_pokemon
        self.hp = hp
        self.effort_hp = effort_hp
        self.attack = attack
        self.effort_attack = effort_attack
        self.defense = defense
        self.effort_defense = effort_defense
        self.special_attack = special_attack
        self.effort_special_attack = effort_special_attack
        self.special_defense = special_defense
        self.effort_special_defense = effort_special_defense
        self.speed = speed
        self.effort_speed = effort_speed
        self.elementType = elementType 
        self.full_power = full_power
    
    def imprimir_pokemon(self):
        print(Fore.GREEN + f"**** {self.name_pokemon} {self.identifier_pokemon} ****")
        print(f"Hp: {self.hp} {f"(Effort: {self.effort_hp})" if self.effort_hp > 0 else""}")
        print(f"Attack: {self.attack} {f"(Effort: {self.effort_attack})" if self.effort_attack > 0 else ""}")
        print(f"Defense: {self.defense} {f"(Effort: {self.effort_defense})" if self.effort_defense > 0 else ""}")
        print(f"Special Attack: {self.special_attack} {f"(Effort: {self.effort_special_attack})" if self.effort_special_attack > 0 else ""}")
        print(f"Special Defense: {self.special_defense} {f"(Effort: {self.effort_special_defense})" if self.effort_special_defense > 0 else ""}")
        print(f"Speed: {self.speed} {f"(Effort: {self.effort_speed})" if self.effort_speed > 0 else ""}")
        print(f"Type: {self.elementType}")

    # Función para mostrar la imagen usando Pillow
    def mostrar_imagen(self):
        # URL de la imagen
        url = f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/{self.identifier_pokemon}.png"
        # Realizar la solicitud a la URL
        response = requests.get(url)
        # Abrir la imagen usando Pillow
        img = Image.open(BytesIO(response.content))
        # Mostrar la imagen
        img.show()
        # Esperar 3 segundos antes de cerrar la imagen
        time.sleep(3)
        img.close()

def obtener_datos_pokemon(identifier):
    # URL para obtener la información del Pokémon
    url = f'https://pokeapi.co/api/v2/pokemon/{identifier}'
    
    try:
        # Realizar la solicitud GET a la PokeAPI
        response = requests.get(url)
        response.raise_for_status()  # Verificar si la solicitud fue exitosa

        # Convertir la respuesta JSON en un diccionario
        data = response.json()

        # Obtener el nombre e ID del Pokémon
        name_pokemon = data['name'].capitalize()
        identifier_pokemon = data['id']

        # Variables para las estadísticas y esfuerzos
        stats = {stat['stat']['name']: stat['base_stat'] for stat in data['stats']}
        efforts = {stat['stat']['name']: stat['effort'] for stat in data['stats']}

        # Obtener estadísticas y esfuerzos
        hp = stats.get("hp", 0)
        effort_hp = efforts.get("hp", 0)
        attack = stats.get("attack", 0)
        effort_attack = efforts.get("attack", 0)
        defense = stats.get("defense", 0)
        effort_defense = efforts.get("defense", 0)
        special_attack = stats.get("special-attack", 0)
        effort_special_attack = efforts.get("special-attack", 0)
        special_defense = stats.get("special-defense", 0)
        effort_special_defense = efforts.get("special-defense", 0)
        speed = stats.get("speed", 0)
        effort_speed = efforts.get("speed", 0)
        full_power = stats.get("hp", 0)

        # Obtener y mostrar los tipos del Pokémon
        elementType = " ".join([types['type']['name'].capitalize() for types in data['types']])
        
        # Crear y retornar la instancia del Pokémon
        return Pokemon(name_pokemon, identifier_pokemon, hp, effort_hp, attack, effort_attack,
                       defense, effort_defense, special_attack, effort_special_attack,
                       special_defense, effort_special_defense, speed, effort_speed, elementType, full_power)

    except requests.exceptions.HTTPError:
        print("Error: No se encontró un Pokémon con ese código.")
        return None
    except requests.exceptions.RequestException as e:
        print(f"Error en la solicitud: {e}")
        return None

while True:
    limpiar_consola()
    
    # Solicitar el ID del primer Pokémon al usuario
    identifier = input("Ingresa el código de tu Pokémon: ")
    pokemon1 = obtener_datos_pokemon(identifier)

    if pokemon1:
        print(Fore.CYAN + "You:")
        pokemon1.imprimir_pokemon()
        random_identifier = random.randint(1, 898)
        # random_identifier = 6
        print(Fore.MAGENTA + "NPC:")
        pokemon2 = obtener_datos_pokemon(random_identifier)
        
        if pokemon2:
            pokemon2.imprimir_pokemon()

        
        print("\nThe battle starts:")
        battle(pokemon1, pokemon2)

    # Preguntar si el usuario quiere realizar otra consulta
    continue_consulting = input("\n¿Deseas consultar otros Pokémon? (s/n): ").strip().lower()
    
    if continue_consulting == 'n':
        print("Saliendo del programa. ¡Hasta luego!")
        break
