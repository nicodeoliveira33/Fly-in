import pytest
from zone import Zone, ZoneType


@pytest.mark.parametrize("zone_type, expected", [
    (ZoneType.NORMAL, 1),
    (ZoneType.RESTRICTED, 2),
    (ZoneType.PRIORITY, 1)
])
def test_entry_cost(zone_type: ZoneType, expected: int) -> None:
    """Check the turns needed to enter each zone type."""
    zone = Zone("zone", 1, 1, zone_type)
    assert zone.entry_cost() == expected
