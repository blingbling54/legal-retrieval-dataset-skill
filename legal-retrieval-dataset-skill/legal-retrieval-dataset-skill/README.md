# Legal Retrieval Dataset Skill

把分段的中文裁判材料变成可追溯的法律检索训练样本：每条包含一个检索问题和一段明确支持问题的正例。适合演示如何用大模型生成训练数据，并在导出前检查证据。

**处理流程：** 争议提取 → 程序校验原文与编号 → 模型复核 → 定向修复一次 → 输出训练对和审核记录。还可以单独整理规则依据，作为人工复核线索。

## 先跑离线示例

需要 Python 3.10 或以上，无第三方依赖。在仓库根目录运行：

```sh
python .agents/skills/legal-retrieval-dataset/scripts/build_dataset.py --input examples/documents.jsonl --library examples/source_library.json --mock-responses examples/mock_responses.json --out out/demo --emit-rules
```

预期输出：`documents=2 pairs=2 rules=1 errors=0`。两对来自同一篇虚构文书，其中一对在初次校验时被拒，修复引文后才通过；另一篇只有当事人引用，不产生训练对。

| 文件 | 内容 |
| --- | --- |
| `out/demo.train.jsonl` | Query–Pos。正例正文直接来自已核验的依据库。 |
| `out/demo.audit.jsonl` | 候选条目、原文定位、拒绝理由和修复结果。 |
| `out/demo.rules.jsonl` | 单独整理的规则依据，仅供人工复核。 |

运行回归测试：`python -m unittest discover -s tests -v`。

## 使用 Codex Skill 或 DeepSeek API

1. **在 Codex 中使用**：用 Codex 打开仓库目录，输入「用 `$legal-retrieval-dataset` 运行离线示例，解释哪些候选没有进入训练集」。入口位于 [SKILL.md](.agents/skills/legal-retrieval-dataset/SKILL.md)。
2. **用自己的材料试跑**：按 [数据格式](.agents/skills/legal-retrieval-dataset/references/format.md) 生成分段文书 JSONL 和依据库 JSON。离线模式只回放对应示例，新的材料需要模型响应。
3. **使用真实 API**：在自己的环境中设置 `DEEPSEEK_API_KEY`，从命令中去掉 `--mock-responses examples/mock_responses.json`，并把输入、依据库和输出路径换成自己的文件。默认模型为 `deepseek-flash`，可用 `--model` 或 `DEEPSEEK_MODEL` 调整。在线模式会把当前文书和提供的依据库发给 DeepSeek，先用有权发送的小样本试跑。

## 范围

示例文书、规则编号及依据均为虚构。公开版接收已分段的输入及调用者提供的依据库；模型复核不能替代人工核验，离线示例不衡量抽取准确率。公开包没有携带原项目的材料、规则库或真实训练样本。
