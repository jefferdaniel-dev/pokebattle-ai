"""Modelo de datos de un Pokémon en batalla."""
from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class Pokemon:
    id: int
    name: str
    types: List[str]
    stats: Dict[str, int]
    efforts: Dict[str, int] = field(default_factory=dict)
    hp: float = field(init=False)

    def __post_init__(self):
        self.hp = self.max_hp

    @property
    def max_hp(self) -> int:
        return self.stats.get("hp", 0)

    @property
    def attack(self) -> int:
        return self.stats.get("attack", 0)

    @property
    def defense(self) -> int:
        return self.stats.get("defense", 0)

    @property
    def speed(self) -> int:
        return self.stats.get("speed", 0)

    @property
    def is_fainted(self) -> bool:
        return self.hp <= 0

    def take_damage(self, amount: float) -> None:
        self.hp = max(0, self.hp - amount)

    def heal(self) -> None:
        self.hp = self.max_hp
