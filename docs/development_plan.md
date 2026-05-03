# 南明残局并行开发计划

## 1. 当前阶段目标

当前项目已经从 CLI MVP 进入 Web 原型阶段。下一步目标不是一次性做完整游戏，而是把“可并行扩展的骨架”立稳：

- Web 界面保持一屏可玩，逐步接近完整游戏 HUD。
- 剧本数据从 5 章样例扩展为可长期维护的数据集。
- 规则引擎从简单选项效果，拆成可测试的资源、可行性、历史约束、战斗判定模块。
- 每条开发线有清晰文件归属，减少互相覆盖。

优先级原则：

1. 不破坏现有可玩闭环。
2. AI 只做叙事和解析，不参与结果判定。
3. 数据字段先定协议，再扩内容。
4. 每次并行合并前必须跑数据校验和测试。

## 2. 当前代码基线

当前已经具备：

- Web UI：地图、简报、人物关系、资源条、策略卡、执行按钮。
- 策略预检：提前显示条件是否满足。
- 执行报告：时间推进、资源变化、史实参照、复盘判断、历史偏离。
- 剧本数据：5 章主线、每章 3 个策略。
- 数据校验器：校验章节时间、耗时、策略代价/风险/预期/历史说明等字段。
- CLI MVP 和基础单元测试。

当前不足：

- Web 和 Python 规则仍有重复逻辑。
- 地图仍是静态示意，没有随章节和选择变化。
- 章节内容深度不足，每章只有 3 个选项。
- 缺少地区、任务、历史约束等完整数据文件。
- 存档仍是浏览器 localStorage 的简单版本。
- 没有专门的章节复盘页和决策日志页。

## 3. 并行开发线

### A. 前端 UI 与交互线

负责人范围：

- `web/index.html`
- `web/styles.css`
- `web/app.js`

近期任务：

1. 继续打磨一屏 HUD 布局，确保常见窗口尺寸不出现整页滚动。
2. 策略卡支持详情折叠/展开，避免底部信息过挤。
3. 执行策略后增加资源变化高亮动画。
4. 地图根据章节切换关键城市高亮、路线、清军压力方向。
5. 增加“决策日志”侧栏或弹层。
6. 增加存档成功、读档失败、重开确认等明确反馈。

边界：

- 不直接改 `scenario.json` 的字段结构。
- 如需新字段，先在“数据协议线”登记。
- 不在前端新增决定游戏结果的复杂规则；临时预检逻辑后续要迁移或对齐 Python 规则。

### B. 剧本内容线

负责人范围：

- `nanming/data/nanming/scenario.json`

近期任务：

1. 每章从 3 个选项扩展到 4-5 个选项。
2. 增加 blocked 后的专属叙事字段，例如 `blocked_outcome`。
3. 增加章节目标完成度字段，例如 `success_criteria`。
4. 增加每章历史复盘文本和玩家表现评价。
5. 深化第一章“出滇序章”，让筹粮、疾进、安抚孙可望三条路线在第二章有更明显后果。

边界：

- 不改前端样式。
- 不新增 Python 规则函数。
- 每次改完必须跑 `python tools/data_validator.py`。

### C. 历史数据库线

负责人范围：

- `nanming/data/nanming/characters.json`
- `nanming/data/nanming/factions.json`
- `nanming/data/nanming/events.json`
- 新增 `nanming/data/nanming/regions.json`
- 新增 `nanming/data/nanming/missions.json`
- 新增 `nanming/data/nanming/constraints.json`

近期任务：

1. 人物卡从 9 张扩展到 15 张。
2. 势力卡从 5 张扩展到 6 张，补地方势力/土司或吴三桂部。
3. 事件卡从 5 张扩展到 20 张作为第一批，而不是一次性追 50 张。
4. 建立 12 张地区卡，先覆盖云南、贵州、广西、广东、湖南、福建、四川、缅甸等。
5. 建立 10 张历史约束卡作为第一批，覆盖清军结构优势、云贵地理、孙李内斗、联郑困难。

边界：

- 数据文件必须包含 `id`，且引用关系可被校验器检查。
- 历史争议处加 `source` 和 `confidence`，不要写成唯一确定事实。
- 不在这些数据文件里写前端展示样式。

### D. 规则引擎线

负责人范围：

- `nanming/rules/`
- `nanming/engine/`
- `nanming/engine/models.py`

近期任务：

1. 从 `adjudicator.py` 拆出 `feasibility.py`。
2. 从 `adjudicator.py` 拆出 `resource_calc.py`。
3. 新增 `history_check.py`，先检查事件/人物/时间线硬错误。
4. 设计 `AdjudicationResult` 结构，统一给 CLI 和 Web 使用。
5. 把前端预检逻辑需要的数据结构固化，后续让 Web 调同一套结果。

边界：

- AI 不进入规则引擎。
- 规则函数优先做纯函数，输入状态和行动，输出结果，不直接改全局状态。
- 改规则必须同步加测试。

### E. 存档、复盘与记忆线

负责人范围：

- `nanming/persistence/`
- `web/app.js` 中 localStorage 相关部分
- 未来 `saves/`

近期任务：

1. Web 存档增加版本号，例如 `save_version: 1`。
2. 读档时检查版本和字段完整性。
3. 增加决策日志数据结构，记录每章选择、结果、时间推进、资源变化。
4. 增加章节复盘视图，展示“玩家选择 vs 历史实际”。
5. 设计多分支存档目录，但暂不急于实现完整 UI。

边界：

- 不直接改规则判定。
- 只记录结果，不重新计算结果。
- 存档结构变更必须考虑旧存档降级处理。

### F. 测试与数据校验线

负责人范围：

- `tests/`
- `nanming/tools/data_validator.py`
- `tools/data_validator.py`

近期任务：

1. 校验 `requires.flags` 是否由早前章节的 `effects.flags` 产生。
2. 校验资源变化路径是否真实存在于 `initial_state.resources`。
3. 校验百分制资源变化后不会明显越界。
4. 校验 `duration_months` 不超过本章 `time_limit_months` 时给 warning，特殊策略允许例外。
5. 增加高表现路线测试，确保能到 Tier 3。
6. 增加低表现路线测试，确保能到 Tier 1。

边界：

- 不改游戏内容的数值平衡，除非测试暴露硬错误。
- 校验器可以先报 warning，再逐步升级为 error。

## 4. 字段协议优先级

短期必须稳定的字段：

```json
{
  "chapter": {
    "id": 1,
    "title": "第一章：出滇序章",
    "date": "永历六年 春",
    "current_time": "1652年3月",
    "time_limit_months": 2,
    "briefing": "...",
    "objectives": [],
    "pressures": [],
    "pending_items": [],
    "historical_actual": "...",
    "choices": []
  },
  "choice": {
    "id": "prepare_logistics",
    "title": "...",
    "summary": "...",
    "duration_months": 2,
    "cost": "...",
    "risk": "...",
    "consequence_preview": "...",
    "historical_note": "...",
    "requires": {},
    "blocked_penalty": {},
    "outcome": "...",
    "effects": {
      "resources": {},
      "flags": [],
      "divergence": 0
    }
  }
}
```

下一批建议新增字段：

- `blocked_outcome`：条件不足时的专属叙事。
- `map_overlays`：章节地图状态。
- `success_criteria`：章节目标完成判断。
- `tags`：策略类型，如 `logistics`、`military`、`political`、`diplomacy`。
- `source`：历史依据。
- `confidence`：可信度或争议程度。

## 5. 并行合并规则

每条线合并前至少执行：

```bash
python tools/data_validator.py
python -m unittest discover -s tests
node --check web/app.js
```

如果只改 Python 且不改 Web，可跳过 `node --check`。

如果只改 Web 样式且不改 JS/数据，可至少执行：

```bash
node --check web/app.js
```

推荐提交粒度：

- `feat(ui): ...`
- `feat(data): ...`
- `feat(rules): ...`
- `test: ...`
- `docs: ...`
- `fix: ...`

## 6. 推荐下一步

最推荐立即并行启动：

1. UI 线：策略卡详情折叠和资源变化动画。
2. 数据库线：新增 `regions.json` 和第一批 12 张地区卡。
3. 测试线：校验 flags 来源和资源路径真实性。
4. 剧本线：第一章扩展到 5 个选项。

主线开发顺序：

1. 先补数据校验，防止内容扩展失控。
2. 再扩地区和约束数据。
3. 再加规则拆分。
4. 最后接 AI 叙事。

