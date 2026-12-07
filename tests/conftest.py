import pytest

from pokebattle.models import Pokemon


def make(pid=1, name="Test", hp=100, attack=50, defense=50, speed=50):
    return Pokemon(
        id=pid, name=name, types=["Normal"],
        stats={"hp": hp, "attack": attack, "defense": defense,
               "special-attack": 50, "special-defense": 50, "speed": speed},
    )


@pytest.fixture
def make_pokemon():
    return make
