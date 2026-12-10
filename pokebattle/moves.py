"""Elige los ataques de un Pokémon. Lógica pura: sin consola ni red."""
from typing import List

from .models import Move, Pokemon

MAX_MOVES = 4
SAME_TYPE_BONUS = 1.5

# Su gran poder se compensa con una desventaja que este juego no simula.
EXCLUDED = frozenset({
    # Descansan el turno siguiente
    "hyper-beam", "giga-impact", "blast-burn", "frenzy-plant", "hydro-cannon",
    "rock-wrecker", "roar-of-time", "prismatic-laser", "eternabeam", "meteor-assault",
    # Se preparan un turno o golpean más tarde
    "solar-beam", "solar-blade", "sky-attack", "skull-bash", "razor-wind", "fly", "dig", "dive",
    "bounce", "phantom-force", "shadow-force", "freeze-shock", "ice-burn", "meteor-beam",
    "future-sight", "doom-desire",
    # Debilitan o hieren mucho a quien los usa
    "explosion", "self-destruct", "misty-explosion", "mind-blown", "steel-beam",
    # Solo funcionan en ciertas condiciones
    "focus-punch", "dream-eater", "last-resort", "fake-out", "first-impression",
    "burn-up", "belch", "snore", "synchronoise", "spit-up",
})


def is_usable(move: Move) -> bool:
    """Si el ataque hace daño y este juego puede simularlo."""
    return bool(move.power) and move.category != "status" and move.id not in EXCLUDED


def score(pokemon: Pokemon, move: Move) -> float:
    """Qué tan bueno es un ataque para este Pokémon, sin saber quién es el rival."""
    attack = pokemon.attack if move.category == "physical" else pokemon.special_attack
    accuracy = 100 if move.accuracy is None else move.accuracy
    bonus = SAME_TYPE_BONUS if move.type in pokemon.types else 1
    return (move.power or 0) * accuracy / 100 * bonus * attack


def choose_moves(pokemon: Pokemon, known: List[Move]) -> List[Move]:
    """Hasta 4 ataques con daño: primero el mejor de cada tipo, luego los que sigan."""
    usable = [m for m in known if is_usable(m)]
    ranked = sorted(usable, key=lambda m: score(pokemon, m), reverse=True)
    best_by_type, rest, seen = [], [], set()
    for move in ranked:
        (rest if move.type in seen else best_by_type).append(move)
        seen.add(move.type)
    return (best_by_type + rest)[:MAX_MOVES]
