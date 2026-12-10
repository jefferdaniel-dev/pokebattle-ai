"""Interfaz de consola: todo lo que se imprime o se muestra va aquí."""
import os
import time
from io import BytesIO
from typing import Callable, Dict, List, Optional, Sequence

from colorama import Fore, init

from .api import get_sprite_bytes
from .battle import Turn, move_damage
from .models import Move, Pokemon
from .type_chart import TYPELESS, effectiveness

init(autoreset=True)

PLAYER_COLOR = Fore.CYAN
RIVAL_COLOR = Fore.MAGENTA
TURN_DELAY = 1.2  # tiempo para leer cada mensaje

STAT_LABELS = [
    ("attack", "Ataque"),
    ("defense", "Defensa"),
    ("special-attack", "At. esp."),
    ("special-defense", "Def. esp."),
    ("speed", "Velocidad"),
]

TYPE_LABELS = {
    "Normal": "Normal", "Fighting": "Lucha", "Flying": "Volador", "Poison": "Veneno",
    "Ground": "Tierra", "Rock": "Roca", "Bug": "Bicho", "Ghost": "Fantasma", "Steel": "Acero",
    "Fire": "Fuego", "Water": "Agua", "Grass": "Planta", "Electric": "Eléctrico",
    "Psychic": "Psíquico", "Ice": "Hielo", "Dragon": "Dragón", "Dark": "Siniestro", "Fairy": "Hada",
    TYPELESS: "Sin tipo",
}


def clear():
    os.system("cls" if os.name == "nt" else "clear")


def hp_bar(current: float, maximum: int, length: int = 20) -> str:
    filled = int(length * current / maximum) if maximum else 0
    return f"Hp: [{'█' * filled}{'-' * (length - filled)}] {int(current)}/{maximum}"


def type_names(p: Pokemon) -> str:
    return " / ".join(TYPE_LABELS.get(t, t) for t in p.types)


def print_status(p: Pokemon, color: str):
    print(color + f"{p.name} · {type_names(p)} · nivel {p.level}")
    print(color + hp_bar(p.hp, p.max_hp))
    print(" · ".join(f"{label} {p.stat_at_level(key)}" for key, label in STAT_LABELS) + "\n")


def effectiveness_text(multiplier: float) -> str:
    if multiplier == 0:
        return "No le afecta."
    if multiplier > 1:
        return "¡Es muy eficaz!"
    return "Es poco eficaz." if multiplier < 1 else "Daño normal"


def print_matchup(attacker: Pokemon, defender: Pokemon, moves: List[Move]):
    """Cuánto daño haría cada ataque contra un rival concreto."""
    for number, move in enumerate(moves, 1):
        multiplier = effectiveness(move.type, defender.types)
        damage = move_damage(attacker, defender, move)
        print(f" {number}. {move.name:<20} {TYPE_LABELS.get(move.type, move.type):<10} "
              f"x{multiplier:<5g} daño {damage:>3} de {defender.max_hp} HP   {effectiveness_text(multiplier)}")


def print_moves(moves: List[Move]):
    if not moves:
        print("No conoce ataques que hagan daño.")
    for number, move in enumerate(moves, 1):
        accuracy = "nunca falla" if move.accuracy is None else f"precisión {move.accuracy}"
        print(f" {number}. {move.name:<20} {TYPE_LABELS.get(move.type, move.type):<10} "
              f"poder {move.power:<4} {accuracy}")


def ask_number(prompt: str, low: int, high: int, ask: Callable[[str], str]) -> int:
    """Pregunta hasta recibir un número entre low y high."""
    while True:
        answer = ask(prompt).strip()
        if answer in [str(n) for n in range(low, high + 1)]:
            return int(answer)
        print(f"Escribe un número del {low} al {high}.")


def ask_menu(options: List[str], ask: Callable[[str], str]) -> int:
    """Menú principal. Devuelve el número de la opción, o 0 para salir."""
    print(Fore.YELLOW + "\n=== PokeBattle AI ===\n")
    for number, option in enumerate(options, 1):
        print(f" {number}. {option}")
    print(" 0. Salir\n")
    return ask_number("Elige una opción: ", 0, len(options), ask)


def ask_move_to_forget(p: Pokemon, new: Move, ask: Callable[[str], str]) -> Optional[int]:
    """Posición del ataque que se olvida para aprender new, o None para no aprenderlo."""
    print(f"\n{p.name} quiere aprender un ataque, pero ya conoce {len(p.moves)}:\n")
    print_moves(p.moves)
    print("\nAtaque nuevo:\n")
    print_moves([new])
    answer = ask_number(f"\n¿Cuál olvida? (1-{len(p.moves)}, o 0 para no aprenderlo): ", 0, len(p.moves), ask)
    return answer - 1 if answer else None


def print_move_menu(p: Pokemon, moves: List[Move]):
    print(f"\n¿Qué debe hacer {p.name}?\n")
    print_moves(moves)
    print()


def turn_text(turn: Turn) -> str:
    """Cuenta lo que pasó en un turno, p. ej. «Charizard usó Lanzallamas. ¡Es muy eficaz!»"""
    text = f"{turn.attacker.name} usó {turn.move.name}."
    if not turn.hit:
        return text + " ¡Pero falló!"
    multiplier = effectiveness(turn.move.type, turn.defender.types)
    if multiplier != 1:
        text += f" {effectiveness_text(multiplier)}"
    return text + (f" (-{turn.damage} HP)" if turn.damage else "")


def draw_battle(player: Pokemon, rival: Pokemon, turns: Sequence[Turn] = ()):
    """Dibuja el estado de los dos y lo que ha pasado en la última ronda."""
    clear()
    print_status(player, PLAYER_COLOR)
    print_status(rival, RIVAL_COLOR)
    for turn in turns:
        if turn.round == turns[-1].round:
            print((PLAYER_COLOR if turn.attacker is player else RIVAL_COLOR) + turn_text(turn))
    if turns:
        time.sleep(TURN_DELAY)


def show_image(p: Pokemon):
    """Abre la imagen oficial del Pokémon con el visor del sistema."""
    content = get_sprite_bytes(p.id)
    if not content:
        return
    try:
        from PIL import Image
        img = Image.open(BytesIO(content))
        img.show()
    except Exception:
        pass


def announce(winner: Pokemon, player: Pokemon):
    if winner is player:
        print(Fore.GREEN + f"\n¡Tu {player.name} ganó!")
    else:
        print(Fore.RED + f"\nTu {player.name} se debilitó. Ganó {winner.name}.")


def announce_experience(p: Pokemon, gained: int, old_level: int):
    print(f"{p.name} ganó {gained} puntos de experiencia.")
    if p.level > old_level:
        print(Fore.YELLOW + f"¡{p.name} subió al nivel {p.level}!")


def announce_evolution(before: Pokemon, after: Pokemon):
    print(Fore.YELLOW + f"\n¡{before.name} evolucionó a {after.name}!")
    show_image(after)


def print_experience(p: Pokemon, table: Dict[int, int]):
    if p.level + 1 in table:
        print(f"Le faltan {table[p.level + 1] - p.experience} puntos para el nivel {p.level + 1}.")
