"""Deterministic-with-seed move selection for Doctor D."""

from .game import DOCTOR_D_NAME, SHIELD, legal_moves


def choose_move(state, rng):
    """Choose a legal Doctor D move using the supplied random generator."""
    legal = legal_moves(state, DOCTOR_D_NAME)
    if (
        state.doctor_d.energy >= 3
        and state.thunder_god.charged
        and SHIELD in legal
    ):
        return SHIELD

    moves = legal
    weights = {
        "Strike": 5,
        "Guard": 2,
        "Shield": 3,
        "Recover": 2,
    }
    return rng.choices(moves, weights=[weights[move] for move in moves], k=1)[0]
