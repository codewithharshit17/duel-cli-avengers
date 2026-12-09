"""Rich terminal rendering for duel-cli."""

from rich.console import Console, Group
from rich.panel import Panel
from rich.text import Text

from .game import DOCTOR_D_NAME, THUNDER_GOD_NAME, GameState


# Fighter palettes. Keep every terminal color here for easy theme changes.
THUNDER_GOD_BRIGHT = "#3ba3ff"
THUNDER_GOD_EMPTY = "#1f4e8c"
THUNDER_GOD_PANEL = "#3ba3ff"
DOCTOR_D_BRIGHT = "#00ff41"
DOCTOR_D_EMPTY = "#0b3d1a"
DOCTOR_D_PANEL = "#00ff41"
NEUTRAL_TEXT = "white"


def _hp_bar(hp: int, max_hp: int, bright: str, empty: str, width: int = 20) -> Text:
    safe_max = max(1, max_hp)
    filled = max(0, min(width, round(width * hp / safe_max)))
    bar = Text()
    bar.append("█" * filled, style=bright)
    bar.append("░" * (width - filled), style=empty)
    return bar


def _fighter_panel(name: str, hp: int, max_hp: int, energy: int, bright: str, empty: str, border: str) -> Panel:
    content = Text()
    content.append(name + "\n", style=bright + " bold")
    content.append("HP  ")
    content.append_text(_hp_bar(hp, max_hp, bright, empty))
    content.append("  {}/{}\n".format(max(0, hp), max_hp))
    content.append("Energy: {}".format(energy), style=bright)
    return Panel(content, title=name, border_style=border, padding=(0, 1))


def _log_style(line: str) -> str:
    if line.startswith(THUNDER_GOD_NAME):
        return THUNDER_GOD_BRIGHT
    if line.startswith(DOCTOR_D_NAME) or line.startswith("Latverian Tyrant"):
        return DOCTOR_D_BRIGHT
    return NEUTRAL_TEXT


def render_battle(console: Console, state: GameState, log_lines) -> None:
    """Render fighter status and the last five battle log lines."""
    thunder = _fighter_panel(
        THUNDER_GOD_NAME,
        state.thunder_god.hp,
        state.thunder_god.max_hp,
        state.thunder_god.energy,
        THUNDER_GOD_BRIGHT,
        THUNDER_GOD_EMPTY,
        THUNDER_GOD_PANEL,
    )
    doctor = _fighter_panel(
        DOCTOR_D_NAME,
        state.doctor_d.hp,
        state.doctor_d.max_hp,
        state.doctor_d.energy,
        DOCTOR_D_BRIGHT,
        DOCTOR_D_EMPTY,
        DOCTOR_D_PANEL,
    )

    battle_log = Text()
    recent_lines = list(log_lines)[-5:]
    if not recent_lines:
        recent_lines = ["The duel is ready."]
    for index, line in enumerate(recent_lines):
        if index:
            battle_log.append("\n")
        battle_log.append(line, style=_log_style(line))

    body = Group(
        Group(thunder, doctor),
        Panel(battle_log, title="Battle log", border_style=NEUTRAL_TEXT),
    )
    console.print(
        Panel(body, title="DUEL-CLI · Turn {}".format(state.turn), border_style=NEUTRAL_TEXT)
    )


def winner_message(winner: str) -> Text:
    """Return a palette-colored winner message for display by the UI."""
    if winner == THUNDER_GOD_NAME:
        style = THUNDER_GOD_BRIGHT
    elif winner in (DOCTOR_D_NAME, "Latverian Tyrant"):
        style = DOCTOR_D_BRIGHT
    else:
        style = NEUTRAL_TEXT
    return Text("{} wins the duel!".format(winner), style=style + " bold")


def show_invalid_input(console: Console) -> None:
    """Show the neutral invalid-input message used by the menu."""
    console.print("Invalid input. Choose 1, 2, 3, 4, or Q.", style=NEUTRAL_TEXT)
