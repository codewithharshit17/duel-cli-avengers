"""Menu loop and console input for duel-cli."""

import random

from rich.console import Console

from .ai import choose_move
from .game import CHARGE, GUARD, RECOVER, STRIKE, THUNDERBOLT, get_winner, legal_moves, new_game, resolve_turn
from .render import render_battle, show_invalid_input, winner_message


def main() -> None:
    console = Console()
    rng = random.Random()
    state = new_game()
    logs = ["Thunder God faces Doctor D.", "Turn 1 begins."]

    while True:
        console.clear()
        render_battle(console, state, logs)
        winner = get_winner(state)
        if winner:
            console.print(winner_message(winner))
            break

        if state.thunder_god.charged:
            special_label = "Thunderbolt"
        else:
            special_label = "Charge"
        console.print("1 Strike  2 Guard  3 Special ({})  4 Recover  Q Quit".format(special_label))
        choice = input("> ").strip().lower()

        if choice == "q":
            break
        moves = {
            "1": STRIKE,
            "2": GUARD,
            "3": THUNDERBOLT if state.thunder_god.charged else CHARGE,
            "4": RECOVER,
        }
        player_move = moves.get(choice)
        if player_move not in legal_moves(state, "Thunder God"):
            show_invalid_input(console)
            input("Press Enter to continue...")
            continue

        opponent_move = choose_move(state, rng)
        state, turn_logs = resolve_turn(state, player_move, rng, opponent_move)
        logs.extend(turn_logs)


if __name__ == "__main__":
    main()
