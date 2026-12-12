# 项目状态

## 当前版本

```text
版本：v0.6.0
分支：master
最近发布提交：1cc88c9 chore(release): v0.6.0
GitHub Release：
https://github.com/ShigureYu/outlast-seed-tracker/releases/tag/v0.6.0
```

## 已完成功能

### Seed 查询

- 从最新 OPP 日志读取 Trial ID / Seed / Stage；
- 按 Trial ID 查询 SQLite；
- 悬浮窗显示对应密码；
- 支持 FPI_MT01、FPI_MT02、CHJ、RES、MHS、TSR 等关卡；
- 未知关卡自动登记到 `TRIAL_META`。

### FPI_MT02

- 双轮房间 + 图案 + 数字录入；
- 允许房间图案数字部分为空；
- 同一轮房间禁止重复选择；
- 已合并到发布版。

### Variator

- 从日志解析 `Variator Active`；
- 按 Program ID 使用策略：
  - `None` / `programReborn` → pre；
  - `programCHAIN` → StageReady 之后的 post；
  - 其它 → mid；
- pre 优先同帧，回退 5ms；
- 过滤 `None`、空值、重复项；
- 持久化到 `data/variators.json`；
- 左上角透明竖向悬浮窗，只显示 Variator；
- 隐藏名单在 `variator_overlay.py`；
- exe 首次运行自动复制 `variators.json`。

## 关键设计

### 日志快照

`log_parser.read_log_snapshot()` 返回：

```text
LogSnapshot(
    events: tuple[LogEvent, ...],
    program_id,
    trial_id,
    seed,
    stage,
)
```

事件类型：

```text
gamestage
stageready
variator
```

### 策略注册表

```python
STRATEGIES = {
    "None": RebirthStrategy(),
    "programReborn": RebirthStrategy(),
    "programCHAIN": ChainStrategy(),
}
DEFAULT_STRATEGY = MidStrategy()
```

### 窗口

`variator_overlay.VariatorOverlay`：

- 单 QLabel 多行文本；
- 列表不变直接返回；
- 已显示时不重复 `show()/raise_()`；
- 白色字体、透明背景、点击穿透、置顶；
- 固定屏幕左上角。

## 当前未提交/未合并

- `feature/fpi-mt02-nullable-fields`：已合并到 master（`bc6a7f3`），但尚未包含在 v0.6.0 Release 中。
- `feature/log-variators`：功能已合并到 master。
- 当前工作区如新增 `AGENTS.md`、`docs/`、`tests/`，提交前先运行 `git status --short`。

## 测试

```bash
python -m unittest discover -s tests -v
```

测试夹具：

```text
tests/fixtures/rebirth.log
tests/fixtures/activity.log
tests/fixtures/chain.log
tests/fixtures/chain_no_ready.log
```

覆盖：

- Rebirth 取 pre；
- Activity 取 mid；
- Chain 取 post；
- Chain 无 StageReady 返回空；
- 隐藏名单。

## 发布流程

1. 在 master 完成修改并测试；
2. 更新 `pyproject.toml` 和 `uv.lock` 版本；
3. 提交；
4. 创建 annotated tag `vX.Y.Z`；
5. 推送 master 和 tag；
6. GitHub Actions `build-release` 自动构建并发布 exe。

发布前确认：

- `data/seed.db` 存在且为空模板；
- `data/variators.json` 存在；
- workflow 含 `--add-data "data/variators.json;data"`；
- `app_paths.ensure_variators_file()` 正常。

## 已知限制

- 同一局 complete 后，自动轮询不会补同局后出现的变量；手动刷新可重新解析。
- 日志特殊退出/重新进入场景不完整支持。
- 帧号可能重置，pre 必须结合当前 GameStage 和事件顺序判断。
- `tmp/` 不提交，测试依赖 `tests/fixtures/`。
