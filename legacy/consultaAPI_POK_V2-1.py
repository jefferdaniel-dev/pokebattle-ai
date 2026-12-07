# pip install requests
# pip install Pillow
# pip install colorama
# Si genera error al instalar, posiblmente es un tema de la version de python, se debe usar esta ruta para instalar:
# C:\Users\jromeroa\AppData\Local\Programs\Python\Python312\python.exe -m pip install xxxx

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

# Parámetros de batalla globales
LEVEL = 50
POWER = 20
PLAYER = Fore.CYAN
MACHINE = Fore.MAGENTA

def clean_console():
    os.system('cls' if os.name == 'nt' else 'clear')

def obtener_datos_pokemon(identifier):
    url = f'https://pokeapi.co/api/v2/pokemon/{identifier}'
    
    try:
        response = requests.get(url)
        response.raise_for_status()  # Verificar si la solicitud fue exitosa

        # Convertir la respuesta JSON en un diccionario
        data = response.json()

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
        speed_variation = stats.get("speed", 0)

        # Obtener y mostrar los tipos del Pokémon
        elementType = " ".join([types['type']['name'].capitalize() for types in data['types']])
        
        # Crear y retornar la instancia del Pokémon
        return Pokemon(name_pokemon, identifier_pokemon, hp, effort_hp, attack, effort_attack,
                       defense, effort_defense, special_attack, effort_special_attack,
                       special_defense, effort_special_defense, speed, effort_speed, elementType, full_power, speed_variation)

    except requests.exceptions.HTTPError:
        print("Error: No se encontró un Pokémon con ese código.")
        return None
    except requests.exceptions.RequestException as e:
        print(f"Error en la solicitud: {e}")
        return None

class Pokemon:
    def __init__(self, name_pokemon, identifier_pokemon, hp, effort_hp, attack, effort_attack,
                 defense, effort_defense, special_attack, effort_special_attack,
                 special_defense, effort_special_defense, speed, effort_speed, elementType, full_power, speed_variation):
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
        self.speed_variation = speed_variation
    
    def print_pokemon(self):
        # print(Fore.GREEN + f"**** {self.name_pokemon} {self.identifier_pokemon} ****")
        print(f"Hp: {self.full_power} {f"(Effort: {self.effort_hp})" if self.effort_hp > 0 else""}")
        print(f"Attack: {self.attack} {f"(Effort: {self.effort_attack})" if self.effort_attack > 0 else ""}")
        print(f"Defense: {self.defense} {f"(Effort: {self.effort_defense})" if self.effort_defense > 0 else ""}")
        print(f"Special Attack: {self.special_attack} {f"(Effort: {self.effort_special_attack})" if self.effort_special_attack > 0 else ""}")
        print(f"Special Defense: {self.special_defense} {f"(Effort: {self.effort_special_defense})" if self.effort_special_defense > 0 else ""}")
        print(f"Speed: {self.speed} {f"(Effort: {self.effort_speed})" if self.effort_speed > 0 else ""}")
        print(f"Type: {self.elementType}")

    # Función para mostrar la imagen usando Pillow
    def display_pokemon(self):
        url = f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/{self.identifier_pokemon}.png"
        response = requests.get(url)
        # Abrir la imagen usando Pillow
        img = Image.open(BytesIO(response.content))
        # Mostrar la imagen
        img.show()
        time.sleep(2)
        img.close()
    
def calculate_damage(level, power, attack, defense):
    return (((2 * level / 5 + 2) * power * attack.attack / defense.defense) / 50) + 2

def battle(pokemon1, pokemon2):
    if pokemon1.speed_variation > pokemon2.speed_variation:
        damage = calculate_damage(LEVEL, POWER, pokemon1, pokemon2)
        pokemon2.hp -= damage
        if pokemon2.hp <= 0:
            reset_data()
            print(Fore.GREEN + f"\nYour {pokemon1.name_pokemon} wins")
            pokemon1.display_pokemon()
        else:
            reset_data()
            pokemon1.speed_variation, pokemon2.speed_variation = pokemon2.speed_variation, pokemon1.speed_variation
            battle(pokemon1, pokemon2)

    elif pokemon2.speed_variation > pokemon1.speed_variation:
        damage = calculate_damage(LEVEL, POWER, pokemon2, pokemon1)
        pokemon1.hp -= damage
        if pokemon1.hp <= 0:
            reset_data()
            print(Fore.RED + f"\n{pokemon1.name_pokemon} Lost")
            pokemon2.display_pokemon()
        else:
            reset_data()
            pokemon1.speed_variation, pokemon2.speed_variation = pokemon2.speed_variation, pokemon1.speed_variation
            battle(pokemon1, pokemon2)

    else:
        random.choice([pokemon1, pokemon2]).speed_variation += 1
        battle(pokemon1, pokemon2)      

def power_bar(current_value, max_value, length=20):
        percentage = current_value / max_value
        filled_length = int(length * percentage)
        bar = '█' * filled_length + '-' * (length - filled_length)
        current_value = int(current_value) if current_value > 0 else 0
        return f"Hp: [{bar}] {current_value}/{max_value}"
        
def reset_data():
    clean_console()
    print(PLAYER + f"\n**** {pokemon1.name_pokemon} {pokemon1.identifier_pokemon} ****")
    pokemon1.print_pokemon()
    print(MACHINE + f"\n**** {pokemon2.name_pokemon} {pokemon2.identifier_pokemon} ****")
    pokemon2.print_pokemon()
    print("\nBattle starts: " + Fore.RESET + PLAYER + pokemon1.name_pokemon + Fore.RESET + " VS " + MACHINE + pokemon2.name_pokemon + "\n")
    print(PLAYER + f"{pokemon1.name_pokemon} \n{power_bar(pokemon1.hp,pokemon1.full_power)}")
    print(MACHINE + f"{pokemon2.name_pokemon} \n{power_bar(pokemon2.hp,pokemon2.full_power)}")
    time.sleep(0.5)

while True:
    clean_console()
    
    player_identifier = input("Ingresa el código de tu Pokémon: ")
    # machine_identifier = input("Ingresa el código del Pokémon: ")
    
    # player_identifier = random.randint(1, 898)
    # machine_identifier = random.randint(1, 898)
    
    # player_identifier = 644
    machine_identifier = 644
    
    pokemon1 = obtener_datos_pokemon(player_identifier)
    pokemon2 = obtener_datos_pokemon(machine_identifier)

    if pokemon1 and pokemon2:
        battle(pokemon1, pokemon2)

    continue_consulting = input("\n¿Deseas una batalla nueva? (s/n): ").strip().lower()
    
    if continue_consulting == 'n':
        print("Saliendo del programa. ¡Hasta luego!")
        break
