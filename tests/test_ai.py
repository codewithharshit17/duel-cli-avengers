import random
from dataclasses import replace

from duel.ai import choose_move
from duel.game import DOCTOR_D_NAME, legal_moves, new_game


def test_choose_move_never_returns_an_illegal_move_across_seeded_runs():
    base = new_game()
    for seed in range(1000):
        energy = seed % 6
        charged = (seed % 2) == 0
        shielded = (seed % 3) == 0
        state = replace(
            base,
            thunder_god=replace(base.thunder_god, charged=charged),
            doctor_d=replace(base.doctor_d, energy=energy, shielded=shielded),
        )
        move = choose_move(state, random.Random(seed))
        assert move in legal_moves(state, DOCTOR_D_NAME)


def test_same_seed_produces_same_ai_choice():
    state = new_game()
    first = choose_move(state, random.Random(42))
    second = choose_move(state, random.Random(42))
    assert first == second
