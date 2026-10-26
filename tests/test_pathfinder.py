import pytest
from pathfinder import Pathfinder, NoPathError
from parser import Parser


def test_priority_tiebreaker() -> None:
    """Check that a priority zone wins a tie between equal-cost paths."""
    load: dict[str, int] = {}
    graph = Parser().parse("maps/valid/priority_tiebreak.txt")
    path = Pathfinder(graph).find_path(load)
    assert "b_priority" in path
    assert "a_normal" not in path


def test_goal_unreachable() -> None:
    """Check that NoPathError is raised when the end zone cannot be reached."""
    load: dict[str, int] = {}
    graph = Parser().parse("maps/valid/goal_unreachable.txt")
    pathfinder = Pathfinder(graph)
    with pytest.raises(NoPathError):
        pathfinder.find_path(load)
