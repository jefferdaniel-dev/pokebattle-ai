"""Modelos de datos: un Pokémon en batalla, sus ataques y los datos de su especie."""
from dataclasses import dataclass, field
from typing import Dict, List, Optional

DEFAULT_LEVEL = 50


@dataclass(frozen=True)
class Move:
    id: str                  # identificador en la PokeAPI, p. ej. "ember"
    name: str                # nombre en español, p. ej. "Ascuas"
    type: str                # igual que en Pokemon.types, p. ej. "Fire"
    category: str            # "physical", "special" o "status" (no hace daño)
    power: Optional[int]     # None si no tiene un poder fijo
    accuracy: Optional[int]  # None si nunca falla


@dataclass(frozen=True)
class Evolution:
    id: int     # número del Pokémon al que evoluciona
    level: int  # nivel mínimo


@dataclass(frozen=True)
class Species:
    experience: Dict[int, int]  # nivel -> experiencia total necesaria
    evolutions: List[Evolution]


@dataclass
class Pokemon:
    id: int
    name: str
    types: List[str]
    stats: Dict[str, int]
    efforts: Dict[str, int] = field(default_factory=dict)
    learnset: Dict[str, int] = field(default_factory=dict)  # id del ataque -> nivel en que lo aprende
    level: int = DEFAULT_LEVEL
    moves: List[Move] = field(default_factory=list)         # los que usa en batalla (hasta 4)
    base_experience: int = 0  # lo que aporta al ser vencido
    experience: int = 0       # la que ha ganado en la aventura
    hp: float = field(init=False)

    def __post_init__(self):
        self.hp = self.max_hp

    @property
    def max_hp(self) -> int:
        return self.stat_at_level("hp")

    @property
    def attack(self) -> int:
        return self.stats.get("attack", 0)

    @property
    def special_attack(self) -> int:
        return self.stats.get("special-attack", 0)

    def stat_at_level(self, name: str) -> int:
        """Stat real según el nivel (fórmula de los juegos, sin IV, EV ni naturaleza)."""
        grown = 2 * self.stats.get(name, 0) * self.level // 100
        return grown + self.level + 10 if name == "hp" else grown + 5

    @property
    def is_fainted(self) -> bool:
        return self.hp <= 0

    def take_damage(self, amount: float) -> None:
        self.hp = max(0, self.hp - amount)

    def heal(self) -> None:
        self.hp = self.max_hp
