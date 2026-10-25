from zone import Zone
from drone import Drone
import sys


class ColorOutput:
    """Format and colorize the output."""

    FLYING_COLOR = "sky"

    DELIVERED_COLOR = "green"

    RESET = "\033[0m"

    COLOR_CODE = {
        "blue": "\033[38;5;21m",
        "brown": "\033[38;5;130m",
        "crimson": "\033[38;5;161m",
        "cyan": "\033[38;5;51m",
        "darkred": "\033[38;5;88m",
        "gold": "\033[38;5;220m",
        "green": "\033[38;5;34m",
        "lime": "\033[38;5;118m",
        "magenta": "\033[38;5;201m",
        "maroon": "\033[38;5;124m",
        "orange": "\033[38;5;208m",
        "purple": "\033[38;5;129m",
        "red": "\033[38;5;196m",
        "violet": "\033[38;5;177m",
        "yellow": "\033[38;5;226m",
        "gray": "\033[38;5;244m",
        "grey": "\033[38;5;244m",
        "white": "\033[38;5;255m",
        "black": "\033[38;5;240m",
        "sky": "\033[38;5;81m"
    }

    @staticmethod
    def colorize(text: str, color_name: str | None) -> str:
        """Wrap the text in the ANSI codes of the given color.

        Args:
            text: Text to colorize.
            color_name: Color to use in text.

        Returns:
            Text wrapped in the color's ANSI codes,
            or unchanged if the color is unknown
            or the output is not a terminal.
        """
        if color_name is None:
            return text
        if not sys.stdout.isatty():
            return text
        color = ColorOutput.COLOR_CODE.get(color_name)
        if color is None:
            return text
        return f"{color}{text}{ColorOutput.RESET}"

    @staticmethod
    def format_move(drone: Drone, zone: Zone) -> str:
        """Return the colored text of a move.

        Args:
            drone: Drone navigating the map.
            zone: Zone the drone has just entered.

        Returns:
            Formatted text to print.
        """
        drone_color = (ColorOutput.DELIVERED_COLOR if drone.is_delivered()
                       else None)
        drone_text = ColorOutput.colorize(f"D{drone.drone_id}", drone_color)
        zone_text = ColorOutput.colorize(zone.name, zone.color)
        return f"{drone_text}-{zone_text}"
