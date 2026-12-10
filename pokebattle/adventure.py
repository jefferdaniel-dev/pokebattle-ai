"""Modo aventura: un Pokémon que gana experiencia, aprende ataques, evoluciona y se guarda."""
import random
from typing import Iterable, Optional

import requests

from . import match, progress, storage, ui
from .api import MAX_POKEMON_ID, get_move, get_pokemon, get_species
from .models import Pokemon
from .moves import MAX_MOVES, is_usable
from .players import Player

START_LEVEL = 5
MIN_RIVAL_LEVEL = 2


def new_game(human: Player) -> Optional[Pokemon]:
    """Crea y guarda la partida. None si no se pudo traer el Pokémon elegido."""
    pokemon = match.load(human, level=START_LEVEL)
    if pokemon is None:
        return None
    if pokemon.id > MAX_POKEMON_ID:
        print(f"{pokemon.name} no está disponible en la aventura. Elige uno del 1 al {MAX_POKEMON_ID}.")
        return None
    pokemon.experience = get_species(pokemon.id).experience[START_LEVEL]
    storage.save(pokemon)
    return pokemon


def continue_game() -> Pokemon:
    saved = storage.load()
    pokemon = get_pokemon(saved.id, saved.level)
    pokemon.experience = saved.experience
    pokemon.moves = [get_move(move_id) for move_id in saved.moves]
    return pokemon


def learn(pokemon: Pokemon, move_ids: Iterable[str], ask) -> None:
    """Enseña los ataques nuevos que hacen daño. Si ya tiene 4, se elige cuál olvida."""
    for move_id in move_ids:
        move = get_move(move_id)
        if move in pokemon.moves or not is_usable(move):
            continue
        if len(pokemon.moves) < MAX_MOVES:
            pokemon.moves.append(move)
            print(f"¡{pokemon.name} aprendió {move.name}!")
            continue
        forget = ui.ask_move_to_forget(pokemon, move, ask)
        if forget is None:
            print(f"{pokemon.name} no aprendió {move.name}.")
        else:
            print(f"{pokemon.name} olvidó {pokemon.moves[forget].name} y aprendió {move.name}.")
            pokemon.moves[forget] = move


def evolve(pokemon: Pokemon, rng: random.Random) -> Pokemon:
    """Devuelve el Pokémon evolucionado, o el mismo si todavía no puede evolucionar."""
    options = progress.possible_evolutions(pokemon, get_species(pokemon.id))
    if not options:
        return pokemon
    evolved = get_pokemon(rng.choice(options), pokemon.level)
    evolved.experience = pokemon.experience
    evolved.moves = list(pokemon.moves)
    return evolved


def reward(pokemon: Pokemon, loser: Pokemon, ask, rng: random.Random) -> Pokemon:
    """Da la experiencia de una victoria y todo lo que trae. Devuelve el Pokémon con que se sigue."""
    table = get_species(pokemon.id).experience
    old_level, gained = pokemon.level, progress.experience_for_defeating(loser)
    progress.gain_experience(pokemon, gained, table)
    storage.save(pokemon)  # desde aquí la experiencia está a salvo aunque se cierre el juego
    ui.announce_experience(pokemon, gained, old_level)
    try:
        learn(pokemon, progress.moves_learned_between(pokemon, old_level), ask)
        evolved = evolve(pokemon, rng)
        if evolved is not pokemon:
            before, pokemon = pokemon, evolved
            storage.save(pokemon)
            ui.announce_evolution(before, pokemon)
            learn(pokemon, progress.moves_learned_on_evolving(pokemon), ask)
    except requests.RequestException as e:
        print(f"Tu experiencia se guardó, pero no se pudo consultar la PokeAPI: {e}")
    storage.save(pokemon)
    ui.print_experience(pokemon, table)
    return pokemon


def play(pokemon: Pokemon, human: Player, rival: Player, ask, rng: Optional[random.Random] = None) -> None:
    """Batallas seguidas contra rivales de nivel parecido, hasta que se responda que no."""
    rng = rng or random.Random()
    get_species(pokemon.id)  # si no hay internet, que falle antes de pelear y no al ganar
    while True:
        level = max(MIN_RIVAL_LEVEL, pokemon.level - rng.randint(0, 2))
        theirs = match.load(rival, pokemon, level)
        if theirs is not None:
            pokemon.heal()
            if match.fight(pokemon, theirs, human, rival):
                pokemon = reward(pokemon, theirs, ask, rng)
            else:
                print("No pierdes nada de lo que habías ganado.")
        if ask("\n¿Otra batalla? (s/n): ").strip().lower() == "n":
            print("Partida guardada.")
            return
