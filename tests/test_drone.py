import pytest
from drone import Drone


@pytest.mark.parametrize("position, flying, expected", [
    (1, False, False),
    (2, False, True),
    (2, True, False)
])
def test_is_delivered(position: int, flying: bool, expected: bool) -> None:
    """Check that a drone is delivered
    only on the end zone and on the ground."""
    drone = Drone(1, ["s", "a", "g"], position, flying)
    assert drone.is_delivered() == expected
