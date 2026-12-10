import pytest

from pokebattle.type_chart import EFFECTIVENESS, effectiveness


@pytest.mark.parametrize("move_type, defender_types, expected", [
    ("Fire", ["Grass"], 2),
    ("Fighting", ["Grass"], 1),
    ("Fighting", ["Grass", "Poison"], 0.5),
    ("Fire", ["Water"], 0.5),
    ("Rock", ["Fire", "Flying"], 4),
    ("Electric", ["Water", "Ground"], 0),
])
def test_effectiveness(move_type, defender_types, expected):
    assert effectiveness(move_type, defender_types) == expected


def test_chart_only_uses_the_18_types():
    assert len(EFFECTIVENESS) == 18
    assert all(set(row) <= set(EFFECTIVENESS) for row in EFFECTIVENESS.values())
