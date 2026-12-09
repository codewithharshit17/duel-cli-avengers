"""Pure game state and turn resolution for duel-cli."""

from dataclasses import dataclass, replace
from typing import List, Optional, Tuple


THUNDER_GOD_NAME = "Thunder God"
DOCTOR_D_NAME = "Doctor D"

STRIKE = "Strike"
GUARD = "Guard"
CHARGE = "Charge"
THUNDERBOLT = "Thunderbolt"
SHIELD = "Shield"
RECOVER = "Recover"


@dataclass(frozen=True)
class Fighter:
    name: str
    hp: int = 100
    max_hp: int = 100
    energy: int = 0
    guarding: bool = False
    shielded: bool = False
    charged: bool = False


@dataclass(frozen=True)
class GameState:
    thunder_god: Fighter
    doctor_d: Fighter
    turn: int = 1


def new_game() -> GameState:
    """Return the initial state for a duel."""
    return GameState(
        thunder_god=Fighter(name=THUNDER_GOD_NAME),
        doctor_d=Fighter(name=DOCTOR_D_NAME),
    )


def get_winner(state: GameState) -> Optional[str]:
    """Return the winner's name when a fighter has reached zero HP."""
    if state.thunder_god.hp <= 0:
        return DOCTOR_D_NAME
    if state.doctor_d.hp <= 0:
        return THUNDER_GOD_NAME
    return None


def legal_moves(state: GameState, fighter_name: str) -> Tuple[str, ...]:
    """Return the legal moves for a fighter in the supplied state."""
    if fighter_name == THUNDER_GOD_NAME:
        if state.thunder_god.charged:
            return (THUNDERBOLT,)
        return (STRIKE, GUARD, CHARGE, RECOVER)
    if fighter_name == DOCTOR_D_NAME:
        moves = [STRIKE, GUARD, RECOVER]
        if state.doctor_d.energy >= 3 and not state.doctor_d.shielded:
            moves.append(SHIELD)
        return tuple(moves)
    raise ValueError("Unknown fighter: {}".format(fighter_name))


def _damage_to(target: Fighter, damage: int) -> Tuple[Fighter, int, str]:
    """Apply a hit, consuming Shield or Guard if either is active."""
    if target.shielded:
        return replace(target, shielded=False), 0, "Shield blocks the hit completely."
    if target.guarding:
        reduced = damage // 2
        return replace(target, hp=max(0, target.hp - reduced), guarding=False), reduced, "Guard halves the incoming damage."
    return replace(target, hp=max(0, target.hp - damage)), damage, ""


def _strike_damage(fighter_name: str, rng) -> int:
    if fighter_name == THUNDER_GOD_NAME:
        return rng.randint(10, 14)
    return rng.randint(8, 12)


def resolve_turn(
    state: GameState,
    player_move: str,
    rng,
    opponent_move: Optional[str] = None,
) -> Tuple[GameState, List[str]]:
    """Resolve one full turn and return a new state plus battle log lines.

    Thunder God acts first. ``opponent_move`` is optional so the core resolver
    can also be used directly; when omitted, Doctor D chooses a legal move with
    the supplied RNG. Damage and any random move choice use only that RNG.
    """
    if get_winner(state) is not None:
        return state, ["The duel is already over."]

    allowed_player_moves = legal_moves(state, THUNDER_GOD_NAME)
    if player_move not in allowed_player_moves:
        raise ValueError("Illegal Thunder God move: {}".format(player_move))

    if opponent_move is None:
        opponent_move = rng.choice(legal_moves(state, DOCTOR_D_NAME))
    if opponent_move not in legal_moves(state, DOCTOR_D_NAME):
        raise ValueError("Illegal Doctor D move: {}".format(opponent_move))

    thunder_god = state.thunder_god
    doctor_d = state.doctor_d
    logs = ["Turn {} begins.".format(state.turn)]

    # A selected Shield can react to a charged Thunderbolt this turn.
    shield_reaction = player_move == THUNDERBOLT and opponent_move == SHIELD
    if shield_reaction:
        doctor_d = replace(doctor_d, energy=doctor_d.energy - 3, shielded=True)
        logs.append("Doctor D raises a Shield and spends 3 energy.")

    if player_move == STRIKE:
        damage = _strike_damage(THUNDER_GOD_NAME, rng)
        doctor_d, dealt, mitigation = _damage_to(doctor_d, damage)
        logs.append("Thunder God strikes Doctor D for {} damage.".format(dealt))
        if mitigation:
            logs.append("Doctor D: " + mitigation)
    elif player_move == GUARD:
        thunder_god = replace(thunder_god, guarding=True)
        logs.append("Thunder God guards against the next hit.")
    elif player_move == CHARGE:
        thunder_god = replace(thunder_god, charged=True)
        logs.append("Thunder God charges a Thunderbolt for the next turn.")
    elif player_move == THUNDERBOLT:
        thunder_god = replace(thunder_god, charged=False)
        doctor_d, dealt, mitigation = _damage_to(doctor_d, 30)
        logs.append("Thunder God unleashes Thunderbolt on Doctor D for {} damage.".format(dealt))
        if mitigation:
            logs.append("Doctor D: " + mitigation)
    elif player_move == RECOVER:
        recovered = min(12, thunder_god.max_hp - thunder_god.hp)
        thunder_god = replace(thunder_god, hp=thunder_god.hp + recovered)
        logs.append("Thunder God recovers {} HP.".format(recovered))

    if doctor_d.hp > 0:
        if opponent_move == STRIKE:
            damage = _strike_damage(DOCTOR_D_NAME, rng)
            thunder_god, dealt, mitigation = _damage_to(thunder_god, damage)
            logs.append("Doctor D strikes Thunder God for {} damage.".format(dealt))
            if mitigation:
                logs.append("Thunder God: " + mitigation)
        elif opponent_move == GUARD:
            doctor_d = replace(doctor_d, guarding=True)
            logs.append("Doctor D guards against the next hit.")
        elif opponent_move == SHIELD and not shield_reaction:
            doctor_d = replace(doctor_d, energy=doctor_d.energy - 3, shielded=True)
            logs.append("Doctor D raises a Shield and spends 3 energy.")
        elif opponent_move == RECOVER:
            recovered = min(10, doctor_d.max_hp - doctor_d.hp)
            doctor_d = replace(doctor_d, hp=doctor_d.hp + recovered)
            logs.append("Doctor D recovers {} HP.".format(recovered))

    if doctor_d.hp > 0:
        doctor_d = replace(doctor_d, energy=doctor_d.energy + 2)
        logs.append("Doctor D gains 2 energy.")

    next_state = GameState(
        thunder_god=thunder_god,
        doctor_d=doctor_d,
        turn=state.turn + 1,
    )
    winner = get_winner(next_state)
    if winner:
        logs.append("{} wins the duel.".format(winner))
    return next_state, logs
