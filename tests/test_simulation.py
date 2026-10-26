import pytest
from parser import Parser
from simulation import Simulation


@pytest.mark.parametrize("map_path, expected_turns", [
    ("maps/easy/01_linear_path.txt", 4),
    ("maps/easy/02_simple_fork.txt", 4),
    ("maps/easy/03_basic_capacity.txt", 4),
    ("maps/medium/01_dead_end_trap.txt", 8),
    ("maps/medium/02_circular_loop.txt", 15),
    ("maps/medium/03_priority_puzzle.txt", 7),
    ("maps/hard/01_maze_nightmare.txt", 13),
    ("maps/hard/02_capacity_hell.txt", 16),
    ("maps/hard/03_ultimate_challenge.txt", 28),
    ("maps/challenger/01_the_impossible_dream.txt", 50)
])
def test_turns(map_path: str,
               expected_turns: int,
               capsys: pytest.CaptureFixture[str]) -> None:
    """Check that each subject map takes the expected number of turns."""
    graph = Parser().parse(map_path)
    Simulation(graph).run()
    lines = capsys.readouterr().out.splitlines()
    assert len(lines) == expected_turns
