import pytest
import glob
from parser import Parser, ParseError


@pytest.mark.parametrize("map_path",
                         glob.glob("maps/invalid/*.txt", recursive=False))
def test_invalid_map(map_path: str) -> None:
    """Check that the parser rejects each invalid map with ParseError."""
    with pytest.raises(ParseError):
        Parser().parse(map_path)
