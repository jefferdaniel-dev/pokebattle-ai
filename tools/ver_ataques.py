"""Muestra los ataques que tendría un Pokémon a cierto nivel (50 si no se indica).

    python tools/ver_ataques.py charmander 12
    python tools/ver_ataques.py charizard --contra venusaur
"""
import argparse
import sys
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pokebattle import api, ui  # noqa: E402
from pokebattle.moves import choose_moves  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description="Muestra los ataques de un Pokémon según su nivel.")
    parser.add_argument("pokemon", help="número o nombre, p. ej. 4 o charmander")
    parser.add_argument("nivel", nargs="?", type=int, default=50, help="de 1 a 100 (50 si no se indica)")
    parser.add_argument("--contra", metavar="rival", help="muestra el daño contra este Pokémon, al mismo nivel")
    args = parser.parse_args()
    if not 1 <= args.nivel <= 100:
        sys.exit("El nivel debe estar entre 1 y 100.")
    try:
        pokemon = api.get_pokemon(args.pokemon, args.nivel)
        known = api.get_known_moves(pokemon)
        rival = api.get_pokemon(args.contra, args.nivel) if args.contra else None
    except api.PokemonNotFound:
        sys.exit("No se encontró un Pokémon con ese código o nombre.")
    except requests.RequestException as e:
        sys.exit(f"Error en la solicitud: {e}")

    print(f"\n{pokemon.name} · {ui.type_names(pokemon)} · nivel {args.nivel}")
    print(f"Ha aprendido {len(known)} de sus {len(pokemon.learnset)} ataques por nivel. Para pelear usaría:\n")
    moves = choose_moves(pokemon, known)
    ui.print_moves(moves)
    if rival and moves:
        print(f"\nContra {rival.name} · {ui.type_names(rival)} · nivel {args.nivel}:\n")
        ui.print_matchup(pokemon, rival, moves)


if __name__ == "__main__":
    main()
