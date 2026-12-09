import random
from dataclasses import replace

from duel.game import (
    CHARGE,
    GUARD,
    RECOVER,
    SHIELD,
    STRIKE,
    THUNDERBOLT,
    GameState,
    get_winner,
    new_game,
    resolve_turn,
)


def test_damage_is_halved_by_guard():
    state = new_game()
    unguarded, _ = resolve_turn(state, STRIKE, random.Random(8), GUARD)
    guarded_state = replace(state, doctor_d=replace(state.doctor_d, guarding=True))
    guarded, _ = resolve_turn(guarded_state, STRIKE, random.Random(8), GUARD)

    full_damage = state.doctor_d.hp - unguarded.doctor_d.hp
    half_damage = state.doctor_d.hp - guarded.doctor_d.hp
    assert half_damage == full_damage // 2


def test_shield_blocks_a_hit_and_spends_energy():
    state = new_game()
    state = replace(state, doctor_d=replace(state.doctor_d, energy=3))
    shielded, _ = resolve_turn(state, GUARD, random.Random(1), SHIELD)
    assert shielded.doctor_d.energy == 2  # 3 spent, then 2 gained for the turn.
    assert shielded.doctor_d.shielded

    after_hit, _ = resolve_turn(shielded, STRIKE, random.Random(2), GUARD)
    assert after_hit.doctor_d.hp == shielded.doctor_d.hp
    assert not after_hit.doctor_d.shielded


def test_charge_then_thunderbolt_deals_30_damage_next_turn():
    state, _ = resolve_turn(new_game(), CHARGE, random.Random(3), STRIKE)
    assert state.thunder_god.charged

    state, _ = resolve_turn(state, THUNDERBOLT, random.Random(4), GUARD)
    assert state.doctor_d.hp == 70
    assert not state.thunder_god.charged


def test_recover_cannot_exceed_max_hp():
    state = new_game()
    state = replace(state, thunder_god=replace(state.thunder_god, hp=95))
    recovered, _ = resolve_turn(state, RECOVER, random.Random(5), GUARD)
    assert recovered.thunder_god.hp == 100


def test_game_ends_at_zero_hp_and_reports_winner():
    state = new_game()
    state = replace(state, doctor_d=replace(state.doctor_d, hp=1))
    finished, logs = resolve_turn(state, STRIKE, random.Random(6), GUARD)
    assert finished.doctor_d.hp == 0
    assert get_winner(finished) == "Thunder God"
    assert logs[-1] == "Thunder God wins the duel."
