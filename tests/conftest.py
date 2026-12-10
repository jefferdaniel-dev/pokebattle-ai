import pytest

from pokebattle.models import Move, Pokemon

TACKLE = Move("tackle", "Placaje", "Normal", "physical", power=40, accuracy=100)


def make(pid=1, name="Test", hp=100, attack=50, defense=50, speed=50, moves=None):
    return Pokemon(
        id=pid, name=name, types=["Normal"],
        stats={"hp": hp, "attack": attack, "defense": defense,
               "special-attack": 50, "special-defense": 50, "speed": speed},
        moves=[TACKLE] if moves is None else moves,
    )


@pytest.fixture
def make_pokemon():
    return make
