"""统一的路径与配置解析：源码运行和 PyInstaller 打包后的行为一致。

打包成 exe 后，`__file__` 指向临时解包目录（onefile 模式），
数据库必须落在 exe 旁边而不是临时目录里，否则用户录入的数据会随进程退出消失。
所以这里用 sys.frozen 判断：冻结时以 exe 所在目录为根，否则以源码目录为根。

数据库位置按以下优先级解析：
    1. 环境变量 OPPOVERLAY_DB
    2. data/config.json 里的 "database"
    3. 默认 data/seed.db
相对路径一律相对 data/ 目录，所以配置里写个文件名即可。
"""

from __future__ import annotations

import json
import logging
import os
import shutil
import sys
from pathlib import Path

logger = logging.getLogger(__name__)


def _app_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def _bundle_dir() -> Path:
    """打包后是 onefile 的解包目录；源码运行时就是本目录。"""
    return Path(getattr(sys, "_MEIPASS", _app_dir()))


APP_DIR = _app_dir()
DATA_DIR = APP_DIR / "data"
CONFIG_PATH = DATA_DIR / "config.json"
XLSX_PATH = DATA_DIR / "seed.xlsx"
TRIAL_INFO_DIR = _bundle_dir() / "data" / "trial_info"
VARIATORS_PATH = DATA_DIR / "variators.json"
LOGS_DIR = APP_DIR / "logs"
VARIATOR_ERROR_LOG = LOGS_DIR / "variators-error.log"
DEFAULT_DB_NAME = "seed.db"


def trial_info_path(trial_id: str) -> Path:
    """关卡额外配置路径：data/trial_info/<trial_id小写>.json。"""
    return TRIAL_INFO_DIR / f"{trial_id.lower()}.json"

DEFAULT_CONFIG = {
    "database": DEFAULT_DB_NAME,
    "poll_seconds": 60,
    "shortcuts": {
        "toggle_interactive": "Alt+B",
        "refresh_global": "Alt+N",
        "refresh_window": "F5",
        "force_save": "Ctrl+Return",
        "sync": "Ctrl+F5",
    },
    "_help": {
        "database": "答案库文件名（相对 data/ 目录）。测试可用 seed_local.db",
        "poll_seconds": "扫描游戏日志的间隔秒数",
        "shortcuts": {
            "toggle_interactive": "全局：进入交互模式并自动编辑",
            "refresh_global": "全局：刷新当前日志",
            "refresh_window": "窗口：刷新当前日志",
            "force_save": "窗口：强制保存",
            "sync": "窗口：立即同步远端数据",
        },
    },
}


def load_config() -> dict:
    """读 data/config.json；没有文件、读不动、JSON 坏掉都退回默认值。"""
    try:
        # 记事本另存为 UTF-8 时可能带 BOM，utf-8-sig 能正常读
        raw = CONFIG_PATH.read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        return dict(DEFAULT_CONFIG)
    except OSError as exc:
        logger.warning("读取配置失败，使用默认值: %s", exc)
        return dict(DEFAULT_CONFIG)

    try:
        parsed = json.loads(raw)
    except ValueError as exc:
        logger.warning("config.json 不是合法 JSON，使用默认值: %s", exc)
        return dict(DEFAULT_CONFIG)

    if not isinstance(parsed, dict):
        logger.warning("config.json 顶层不是对象，使用默认值")
        return dict(DEFAULT_CONFIG)

    merged = dict(DEFAULT_CONFIG)
    merged.update(parsed)
    shortcuts = dict(DEFAULT_CONFIG["shortcuts"])
    raw_shortcuts = parsed.get("shortcuts")
    if isinstance(raw_shortcuts, dict):
        shortcuts.update(raw_shortcuts)
    elif "shortcuts" in parsed:
        logger.warning("config.json 的 shortcuts 不是对象，使用默认快捷键")
    merged["shortcuts"] = shortcuts
    return merged


def declared_database() -> str | None:
    """配置文件里是否明确写了 database。用于区分"默认值"和"用户指定"。

    只在 config.json 存在且能解析、且确实带了 database 键时返回非 None。
    """
    try:
        raw = CONFIG_PATH.read_text(encoding="utf-8-sig")
        parsed = json.loads(raw)
    except (OSError, ValueError):
        return None
    if not isinstance(parsed, dict):
        return None
    value = parsed.get("database")
    return str(value).strip() or None if value else None


def _resolve_db_path() -> Path:
    override = os.environ.get("OPPOVERLAY_DB")
    if override:
        candidate = Path(override).expanduser()
        return candidate if candidate.is_absolute() else DATA_DIR / candidate

    name = str(load_config().get("database") or DEFAULT_DB_NAME)
    candidate = Path(name).expanduser()
    return candidate if candidate.is_absolute() else DATA_DIR / candidate


DB_PATH = _resolve_db_path()
BUNDLED_DB = _bundle_dir() / "data" / DEFAULT_DB_NAME
BUNDLED_VARIATORS = _bundle_dir() / "data" / "variators.json"


def ensure_variators_file() -> bool:
    """首次运行时把内置 Variator 字典复制到用户 data 目录。"""
    if VARIATORS_PATH.is_file():
        return True
    if not BUNDLED_VARIATORS.is_file() or BUNDLED_VARIATORS == VARIATORS_PATH:
        return False
    VARIATORS_PATH.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(BUNDLED_VARIATORS, VARIATORS_PATH)
    logger.info("已从内置模板创建 Variator 字典: %s", VARIATORS_PATH)
    return True


def ensure_database() -> bool:
    """保证 DB_PATH 指向的库存在，返回是否可用。

    单文件 exe 里带了一份模板库；首次运行时复制到目标位置，
    之后的录入都写这份副本（不会因为重新下载 exe 而丢失）。
    """
    if DB_PATH.is_file():
        return True

    # 用户明确指定了库名却不存在：多半是拼错了，报错比给他一个空库安全
    explicit = bool(os.environ.get("OPPOVERLAY_DB")) or declared_database() is not None
    if explicit:
        raise SystemExit(
            f"配置指定的数据库不存在: {DB_PATH}\n"
            f"请检查 data/config.json 的 database 字段，或先创建该文件。"
        )

    if not BUNDLED_DB.is_file() or BUNDLED_DB == DB_PATH:
        return False
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(BUNDLED_DB, DB_PATH)
    logger.info("已从内置模板创建数据库: %s", DB_PATH)
    return True


def enable_utf8_stdout() -> None:
    """让 print 中文在 Windows 控制台不再崩。

    cmd.exe 和 CI runner 的默认代码页是 cp936 / cp1252，直接 print 中文会
    UnicodeEncodeError；这里统一改成 UTF-8，编不出来的字符用替代符而不是抛异常。
    """
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):  # 被重定向到不支持 reconfigure 的对象
            pass
