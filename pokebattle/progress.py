"""Reglas de progreso: experiencia, niveles, ataques nuevos y evolución. Sin consola ni red."""
from typing import Dict, List

from .models import Pokemon, Species

MAX_LEVEL = 100


def experience_for_defeating(loser: Pokemon) -> int:
    """Experiencia que da un rival vencido: más cuanto más fuerte sea su especie y su nivel."""
    return max(1, loser.base_experience * loser.level // 7)


def gain_experience(pokemon: Pokemon, amount: int, table: Dict[int, int]) -> None:
    """Suma experiencia y sube los niveles que alcance. table: nivel -> experiencia total."""
    pokemon.experience = min(pokemon.experience + amount, table[MAX_LEVEL])
    while pokemon.level < MAX_LEVEL and pokemon.experience >= table[pokemon.level + 1]:
        pokemon.level += 1


def moves_learned_between(pokemon: Pokemon, old_level: int) -> List[str]:
    """Ataques que se aprenden al pasar de old_level al nivel actual, en orden."""
    learned = [(level, move_id) for move_id, level in pokemon.learnset.items() if old_level < level <= pokemon.level]
    return [move_id for _, move_id in sorted(learned)]


def moves_learned_on_evolving(evolved: Pokemon) -> List[str]:
    """Ataques del momento de evolucionar (nivel 0 en la PokeAPI) y los del nivel en que ocurre."""
    return [move_id for move_id, level in evolved.learnset.items() if level in (0, evolved.level)]


def possible_evolutions(pokemon: Pokemon, species: Species) -> List[int]:
    """Números de los Pokémon a los que ya puede evolucionar."""
    return [evolution.id for evolution in species.evolutions if pokemon.level >= evolution.level]
