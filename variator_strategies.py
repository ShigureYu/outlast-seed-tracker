"""按 Program ID 选择变量提取窗口。"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from log_parser import LogEvent, LogSnapshot, PRE_LOOKBACK_SECONDS


@dataclass(frozen=True)
class ExtractionResult:
    variables: list[str]
    complete: bool


class VariatorStrategy(Protocol):
    def extract(self, snapshot: LogSnapshot) -> ExtractionResult: ...


def _clean(events: list[LogEvent]) -> list[str]:
    result: list[str] = []
    for event in events:
        name = event.variable
        if not name or name == "None":
            continue
        if name not in result:
            result.append(name)
    return result


def _game_index(events: tuple[LogEvent, ...]) -> int | None:
    for index in range(len(events) - 1, -1, -1):
        if events[index].kind == "gamestage":
            return index
    return None


def _pre_events(events: tuple[LogEvent, ...], game_index: int) -> list[LogEvent]:
    game = events[game_index]
    before = [
        event for event in events[:game_index] if event.kind == "variator"
    ]
    same_frame = [event for event in before if event.frame == game.frame]
    if same_frame:
        return same_frame
    near = [
        event
        for event in before
        if 0 <= (game.timestamp - event.timestamp).total_seconds() <= PRE_LOOKBACK_SECONDS
    ]
    if not near:
        return []
    latest_ts = max(event.timestamp for event in near)
    return [event for event in near if event.timestamp == latest_ts]


def _stage_ready_index(
    events: tuple[LogEvent, ...], game_index: int
) -> int | None:
    for index in range(game_index + 1, len(events)):
        if events[index].kind == "stageready":
            return index
        if events[index].kind == "gamestage":
            return None
    return None


def _mid_events(
    events: tuple[LogEvent, ...], game_index: int, ready_index: int | None
) -> list[LogEvent]:
    end = ready_index if ready_index is not None else len(events)
    return [
        event
        for event in events[game_index + 1 : end]
        if event.kind == "variator"
    ]


def _post_events(
    events: tuple[LogEvent, ...], ready_index: int | None
) -> list[LogEvent]:
    if ready_index is None:
        return []
    result: list[LogEvent] = []
    for event in events[ready_index + 1 :]:
        if event.kind == "gamestage":
            break
        if event.kind == "variator":
            result.append(event)
    return result


class RebirthStrategy:
    def extract(self, snapshot: LogSnapshot) -> ExtractionResult:
        game_index = _game_index(snapshot.events)
        if game_index is None:
            return ExtractionResult([], False)
        variables = _clean(_pre_events(snapshot.events, game_index))
        return ExtractionResult(variables, bool(variables))


class MidStrategy:
    def extract(self, snapshot: LogSnapshot) -> ExtractionResult:
        game_index = _game_index(snapshot.events)
        if game_index is None:
            return ExtractionResult([], False)
        ready_index = _stage_ready_index(snapshot.events, game_index)
        variables = _clean(_mid_events(snapshot.events, game_index, ready_index))
        return ExtractionResult(variables, bool(variables))


class ChainStrategy:
    def extract(self, snapshot: LogSnapshot) -> ExtractionResult:
        game_index = _game_index(snapshot.events)
        if game_index is None:
            return ExtractionResult([], False)
        ready_index = _stage_ready_index(snapshot.events, game_index)
        if ready_index is None:
            # 没有 StageReady 时退化为 mid，避免直接丢变量
            variables = _clean(_mid_events(snapshot.events, game_index, None))
        else:
            variables = _clean(_post_events(snapshot.events, ready_index))
        return ExtractionResult(variables, bool(variables))


REBIRTH = RebirthStrategy()
MID = MidStrategy()
CHAIN = ChainStrategy()

STRATEGIES = {
    "None": REBIRTH,
    "programReborn": REBIRTH,
    "programCHAIN": CHAIN,
}

DEFAULT_STRATEGY = MID


def strategy_for(program_id: str | None):
    if program_id is None:
        return DEFAULT_STRATEGY
    return STRATEGIES.get(program_id, DEFAULT_STRATEGY)


__all__ = [
    "CHAIN",
    "DEFAULT_STRATEGY",
    "ExtractionResult",
    "MID",
    "REBIRTH",
    "STRATEGIES",
    "ChainStrategy",
    "MidStrategy",
    "RebirthStrategy",
    "VariatorStrategy",
    "strategy_for",
]
