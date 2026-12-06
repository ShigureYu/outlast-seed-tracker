"""日志变量的内存状态与 variables.json 持久化。"""

from __future__ import annotations

import json
import logging
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)


class VariableStore:
    def __init__(self, path: Path, error_log: Path) -> None:
        self._path = path
        self._error_log = error_log
        self._map: dict[str, str] = {}
        self._key: tuple[str, str] | None = None
        self._variables: list[str] = []
        self._complete = False
        self._load()

    def _load(self) -> None:
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            if not self._path.is_file():
                self._map = {}
                self._persist()
                return
            raw = json.loads(self._path.read_text(encoding="utf-8-sig"))
            if not isinstance(raw, dict):
                raise ValueError("顶层不是对象")
            self._map = {
                str(key): "" if value is None else str(value)
                for key, value in raw.items()
            }
        except (OSError, ValueError) as exc:
            self._map = {}
            self._write_error(f"加载 variables.json 失败: {exc}")

    def _write_error(self, message: str) -> None:
        logger.warning("%s", message)
        try:
            self._error_log.parent.mkdir(parents=True, exist_ok=True)
            line = f"[{datetime.now().isoformat(timespec='seconds')}] {message}\n"
            with self._error_log.open("a", encoding="utf-8") as handle:
                handle.write(line)
        except OSError:
            logger.exception("写入 variables 错误日志失败")

    def _persist(self) -> None:
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            self._path.write_text(
                json.dumps(self._map, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except OSError as exc:
            self._write_error(f"写入 variables.json 失败: {exc}")

    def update(
        self,
        trial_id: str,
        seed: str,
        variables: list[str],
        complete: bool = False,
    ) -> list[str]:
        key = (str(trial_id), str(seed))
        if key != self._key:
            self._key = key
            self._variables = []
            self._complete = False

        known_changed = False
        for name in variables:
            if not name or name == "None":
                continue
            if name not in self._variables:
                self._variables.append(name)
            if name not in self._map:
                self._map[name] = ""
                known_changed = True

        if known_changed:
            self._persist()
        self._complete = self._complete or complete
        return list(self._variables)

    def current(self) -> list[str]:
        return list(self._variables)

    def is_complete(self, trial_id: str, seed: str) -> bool:
        return self._key == (str(trial_id), str(seed)) and self._complete

    def display_name(self, name: str) -> str:
        value = self._map.get(name, "")
        return value or name


__all__ = ["VariableStore"]
