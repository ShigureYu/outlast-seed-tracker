# 审阅清单

主 Agent 审阅后续对话时，不只看实现者的总结，要基于仓库证据。

## 1. 范围

- [ ] 改动是否只覆盖本次任务？
- [ ] 是否出现无关重构或重复模块？
- [ ] 是否复用了现有 `log_parser` / 策略 / 存储 / 悬浮窗？

## 2. 代码

- [ ] `git diff` 已逐文件检查；
- [ ] 没有把 Variator 改回 Variable；
- [ ] 没有恢复 Chain 的 mid 兜底；
- [ ] 隐藏名单仍在 `variator_overlay.py`；
- [ ] 没有恢复 tmp 文本预览；
- [ ] 悬浮窗没有恢复“每次重建全部标签”；
- [ ] `data/variators.json` 未被无关覆盖；
- [ ] 打包仍包含 `data/variators.json`。

## 3. 验证

要求实现者提供并实际运行：

```bash
python -m py_compile app_paths.py log_parser.py variators.py variator_overlay.py variator_strategies.py overlay.py
python -m unittest discover -s tests -v
python overlay.py --selftest
```

- [ ] 测试通过；
- [ ] 新增行为有测试覆盖；
- [ ] 不是只贴“应该可以”。

## 4. Git

- [ ] 当前分支正确；
- [ ] 提交哈希可追溯；
- [ ] 没有把 `tmp/`、日志、测试数据库误提交；
- [ ] 没有未说明的未提交文件；
- [ ] 需要发布时才检查 tag/Release。

## 5. 发布（仅发版任务）

- [ ] 版本号已更新；
- [ ] `data/seed.db` 仍为空模板；
- [ ] `data/variators.json` 存在；
- [ ] PyInstaller 包含 variators JSON；
- [ ] GitHub Actions 成功；
- [ ] Release 资产存在。

## 审阅结论格式

```text
结论：通过 / 有条件通过 / 不通过

阻塞问题：
- ...

非阻塞建议：
- ...

已运行验证：
- ...

未覆盖风险：
- ...
```
