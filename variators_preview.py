"""临时验收输出：把当前提取到的变量写到 tmp/variators_preview.txt。"""

from __future__ import annotations

import logging
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)


class VariatorPreviewWriter:
    def __init__(self, path: Path, error_log: Path) -> None:
        self._path = path
        self._error_log = error_log
        self._records: dict[tuple[str, str], tuple[str, list[str]]] = {}
        self.reset()

    def _write_error(self, message: str) -> None:
        logger.warning("%s", message)
        try:
            self._error_log.parent.mkdir(parents=True, exist_ok=True)
            line = f"[{datetime.now().isoformat(timespec='seconds')}] {message}\n"
            with self._error_log.open("a", encoding="utf-8") as handle:
                handle.write(line)
        except OSError:
            logger.exception("写入 variators 错误日志失败")

    def reset(self) -> None:
        self._records = {}
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            self._path.write_text("", encoding="utf-8")
        except OSError as exc:
            self._write_error(f"清空预览文件失败: {exc}")

    def upsert(
        self,
        trial_id: str,
        seed: str,
        trial_name: str,
        variators: list[str],
    ) -> None:
        if not variators:
            return
        key = (str(trial_id), str(seed))
        display_name = trial_name or str(trial_id)
        self._records[key] = (display_name, list(variators))
        self._write()

    def _write(self) -> None:
        blocks: list[str] = []
        for (trial_id, seed), (trial_name, variators) in self._records.items():
            lines = [
                f"关卡: {trial_name}（{trial_id}）",
                f"Seed: {seed}",
                "变量:",
                *variators,
            ]
            blocks.append("\n".join(lines))
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            self._path.write_text("\n===\n".join(blocks) + ("\n" if blocks else ""), encoding="utf-8")
        except OSError as exc:
            self._write_error(f"写入预览文件失败: {exc}")


__all__ = ["VariatorPreviewWriter"]
