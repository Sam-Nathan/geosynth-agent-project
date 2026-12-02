import pytest

from geosynth.registry import crime_heads, holdout_unit_ids, resolve_unit, units


def test_38_units():
    assert len(units()) == 38


def test_holdout_is_the_three_bengaluru_units():
    assert holdout_unit_ids() == {"bengaluru_city", "bengaluru_district", "bengaluru_south"}


@pytest.mark.parametrize(
    "printed, unit_id",
    [
        ("Ramanagara", "bengaluru_south"),
        ("Bengaluru South", "bengaluru_south"),
        ("Shimoga", "shivamogga"),
        ("K.G.F", "kgf"),
        ("KGF", "kgf"),
        ("Kalaburgi City", "kalaburagi_city"),
        ("  bengaluru   CITY ", "bengaluru_city"),
        ("Mangalooru City", "mangaluru_city"),
        ("KRailways", "karnataka_railways"),
        ("Yadgiri", "yadgir"),
    ],
)
def test_aliases(printed, unit_id):
    assert resolve_unit(printed) == unit_id


def test_unknown_name_fails_loudly():
    with pytest.raises(KeyError):
        resolve_unit("Atlantis City")


def test_22_major_heads():
    assert len(crime_heads()) == 22
