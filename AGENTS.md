# AGENTS.md

本文件是后续 AI/开发者的入口。开始修改前，先读：

1. `docs/PROJECT_STATE.md`
2. `docs/REVIEW_CHECKLIST.md`
3. `项目说明.md`

## 工作原则

- 先搜索现有实现，再决定是否新增模块；不要重新实现日志解析、策略注册表、变量存储或悬浮窗。
- 只做任务要求范围内的修改；不要顺手重构架构。
- 修改前先运行 `git status --short`，确认当前分支和未提交文件。
- 修改后至少运行：

```bash
python -m py_compile app_paths.py log_parser.py variators.py variator_overlay.py variator_strategies.py overlay.py
python -m unittest discover -s tests -v
python overlay.py --selftest
```

- 不改 `data/seed.db`、`data/variators.json` 中与任务无关的数据。
- 不自动合并、推送或发版，除非用户明确要求。

## 不能随意改的行为

- 重生：`None` / `programReborn` 只取 pre。
- 升级治疗：`programCHAIN` 只取 `StageReady` 之后的 post；没有 StageReady 时返回空，不能从 mid 兜底。
- 其它 Program ID：只取 mid。
- 变量统一叫 **Variator**，不要改回 Variable。
- 竖向悬浮窗只显示 Variator，不显示 Seed/关卡名。
- 隐藏名单位于 `variator_overlay.py` 的 `HIDDEN_VARIATORS`。
- 不再输出 `tmp` 文本预览文件。
- 变量悬浮窗使用单 QLabel，更新前先比较列表；不要恢复“每次删除重建全部标签”的实现。
- `data/variators.json` 是用户可编辑字典；未知变量追加空值，已有翻译不能覆盖。
- exe 发布必须把 `data/variators.json` 打进包，并在首次运行时复制到用户 data 目录。

## 关键文件

| 文件 | 职责 |
|---|---|
| `log_parser.py` | 日志定位、快照、GameStage/StageReady/Variator 事件、帧号/pre/mid/post |
| `variator_strategies.py` | Rebirth/Mid/Chain 策略与注册表 |
| `variators.py` | 当前变量、`variators.json` 读写、翻译显示 |
| `variator_overlay.py` | 竖向透明悬浮窗、隐藏名单、渲染优化 |
| `overlay.py` | 主窗口、轮询、刷新、变量/Seed 联动 |
| `app_paths.py` | 数据路径、首次复制数据库和 Variator 字典 |
| `seed_lookup.py` | Seed 查询，不应被 Variator 改动影响 |

## 已知限制

- 同一局变量标记 complete 后，自动轮询不会继续补新变量；手动刷新可重新提取。
- 日志轮换、退出补打印、重新进入不重复打印的特殊情况暂不处理。
- `tmp/` 不提交；回归测试使用 `tests/fixtures/`。
- 发布使用 GitHub Actions：推送 `v*` tag 触发构建。
