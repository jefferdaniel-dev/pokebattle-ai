"""Interfaz de consola: todo lo que se imprime o se muestra va aquí."""
import os
import time
from io import BytesIO

from colorama import Fore, init

from .api import get_sprite_bytes
from .models import Pokemon

init(autoreset=True)

PLAYER_COLOR = Fore.CYAN
RIVAL_COLOR = Fore.MAGENTA
TURN_DELAY = 0.5

STAT_LABELS = [
    ("attack", "Attack"),
    ("defense", "Defense"),
    ("special-attack", "Special Attack"),
    ("special-defense", "Special Defense"),
    ("speed", "Speed"),
]


def clear():
    os.system("cls" if os.name == "nt" else "clear")


def hp_bar(current: float, maximum: int, length: int = 20) -> str:
    current = max(0, current)
    filled = int(length * current / maximum) if maximum else 0
    return f"Hp: [{'█' * filled}{'-' * (length - filled)}] {int(current)}/{maximum}"


def stat_line(label: str, value: int, effort: int) -> str:
    return f"{label}: {value}" + (f" (Effort: {effort})" if effort > 0 else "")


def print_card(p: Pokemon, color: str):
    print(color + f"\n**** {p.name} {p.id} ****")
    print(stat_line("Hp", p.max_hp, p.efforts.get("hp", 0)))
    for key, label in STAT_LABELS:
        print(stat_line(label, p.stats.get(key, 0), p.efforts.get(key, 0)))
    print(f"Type: {' '.join(p.types)}")


def draw_battle(player: Pokemon, rival: Pokemon):
    clear()
    print_card(player, PLAYER_COLOR)
    print_card(rival, RIVAL_COLOR)
    print(f"\nBattle starts: {PLAYER_COLOR}{player.name}{Fore.RESET} VS {RIVAL_COLOR}{rival.name}\n")
    print(PLAYER_COLOR + f"{player.name}\n{hp_bar(player.hp, player.max_hp)}")
    print(RIVAL_COLOR + f"{rival.name}\n{hp_bar(rival.hp, rival.max_hp)}")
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
        print(Fore.GREEN + f"\nYour {player.name} wins")
    else:
        print(Fore.RED + f"\n{player.name} Lost")
    show_image(winner)
