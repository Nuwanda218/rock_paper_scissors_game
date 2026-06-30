from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Move(str, Enum):
    ROCK = "Rock"
    SCISSORS = "Scissors"
    PAPER = "Paper"

    @property
    def chinese(self) -> str:
        return {
            Move.ROCK: "石头",
            Move.SCISSORS: "剪刀",
            Move.PAPER: "布",
        }[self]


@dataclass(frozen=True)
class RoundResult:
    english: str
    chinese: str


MOVE_ALIASES = {
    "rock": Move.ROCK,
    "石头": Move.ROCK,
    "scissors": Move.SCISSORS,
    "剪刀": Move.SCISSORS,
    "paper": Move.PAPER,
    "布": Move.PAPER,
}

WINNING_PAIRS = {
    (Move.ROCK, Move.SCISSORS),
    (Move.SCISSORS, Move.PAPER),
    (Move.PAPER, Move.ROCK),
}


def normalize_move(value: Move | str) -> Move:
    if isinstance(value, Move):
        return value

    normalized = str(value).strip().lower()
    try:
        return MOVE_ALIASES[normalized]
    except KeyError as exc:
        raise ValueError(f"Unsupported move: {value}") from exc


def judge_round(player: Move | str, computer: Move | str) -> RoundResult:
    player_move = normalize_move(player)
    computer_move = normalize_move(computer)

    if player_move is computer_move:
        return RoundResult("Draw", "平局")

    if (player_move, computer_move) in WINNING_PAIRS:
        return RoundResult("You win", "你赢了")

    return RoundResult("Computer wins", "电脑赢了")
