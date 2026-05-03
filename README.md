# 南明残局 CLI MVP

这是《南明残局》项目的离线规则原型。当前版本不接入大模型，先验证最小玩法闭环：

- 5 章主线：出滇、桂林、衡阳、战略窗口、内讧危机
- 选项式策略决策
- 资源、士气、人物关系、历史偏离度的确定性变更
- JSON 存档与读取，包含章节复盘与长期记忆线
- 3 层结局：历史重演、延缓败局、局部改写

## 运行

```bash
python nanming.py
```

图形界面原型：

```bash
python -m http.server 8765
```

然后在浏览器打开：

```text
http://localhost:8765/web/
```

读取自动存档：

```bash
python nanming.py --load autosave
```

列出已有存档：

```bash
python nanming.py --list-saves
```

游戏中可输入：

- `s`：写入当前存档
- `r`：查看已完成章节复盘
- `m`：查看长期记忆线
- `q`：保存后退出

## 测试

```bash
python -m unittest discover -s tests
```

校验剧本数据：

```bash
python tools/data_validator.py
```

## 当前边界

MVP 刻意不包含图形界面、LLM API、自由文本解析和完整史料库。规则引擎先判定结果，叙事层只描述结果；这是后续接入 AI 叙事时仍会保留的核心边界。
