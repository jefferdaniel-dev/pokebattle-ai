"""Menú principal: lleva a cada modo de juego."""
import requests

from . import adventure, match, storage, ui
from .players import EvenRival, HumanPlayer, Player, RandomPlayer


def quick_battles(human: Player, rival: Player, ask) -> None:
    """Batallas sueltas a nivel 50, sin guardar nada."""
    while True:
        ui.clear()
        mine = match.load(human)
        theirs = match.load(rival, mine) if mine else None
        if theirs:
            ui.show_image(mine if match.fight(mine, theirs, human, rival) else theirs)
        if ask("\n¿Deseas una batalla nueva? (s/n): ").strip().lower() == "n":
            return


def new_adventure(human: Player, rival: Player, ask) -> None:
    if storage.exists():
        answer = ask("Ya tienes una partida y se va a reemplazar. ¿Seguro? (s/n): ")
        if answer.strip().lower() != "s":
            return
    pokemon = adventure.new_game(human)
    if pokemon:
        adventure.play(pokemon, human, rival, ask)


def saved_game_label() -> str:
    """Texto del menú para continuar, o vacío si no hay una partida que se pueda leer."""
    if not storage.exists():
        return ""
    try:
        saved = storage.load()
        return f"Continuar: {saved.name}, nivel {saved.level}"
    except storage.SaveError as e:
        print(f"No se pudo leer tu partida ({storage.PATH}): {e}")
        return ""


def main(human: Player = None, rival: Player = None, ask=input):
    """rival es quien juega contra ti en todos los modos. Si no se indica, cada modo usa el suyo."""
    human = human or HumanPlayer(ask)
    ui.clear()
    try:
        while True:
            options = ["Batalla rápida", "Aventura: nueva partida"]
            saved = saved_game_label()
            if saved:
                options.append(saved)
            choice = ui.ask_menu(options, ask)
            try:
                if choice == 0:
                    break
                if choice == 1:
                    quick_battles(human, rival or RandomPlayer(), ask)
                elif choice == 2:
                    new_adventure(human, rival or EvenRival(), ask)
                else:
                    adventure.play(adventure.continue_game(), human, rival or EvenRival(), ask)
            except requests.RequestException as e:
                print(f"Error en la solicitud: {e}")
            except OSError as e:
                print(f"No se pudo guardar la partida: {e}")
    except KeyboardInterrupt:  # Ctrl+C: salir en cualquier momento
        print()
    print("Saliendo del programa. ¡Hasta luego!")
