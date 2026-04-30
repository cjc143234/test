# Regression Test Agent

一个可直接运行的“测试用例/回归测试 Agent”示例项目。

它完成以下流程：

1. 读取需求文档、历史缺陷、接口定义
2. 提取业务能力与风险点
3. 自动生成测试用例
4. 根据变更模块筛选回归测试集
5. 执行模拟检查
6. 输出 JSON 与 Markdown 报告

## 快速开始

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m agent.cli `
  --requirements .\data\sample\requirements.md `
  --defects .\data\sample\defects.json `
  --api-spec .\data\sample\api_spec.json `
  --changed-modules auth,orders `
  --output-dir .\output
```

运行后会在 `output/` 下生成：

- `report.json`
- `report.md`

## 运行测试

```powershell
python -m unittest discover -s tests -p "test_*.py"
```

## 项目结构

```text
agent/
  cli.py
  executor.py
  llm.py
  loaders.py
  models.py
  planner.py
  reporting.py
data/sample/
tests/
```

## 可扩展方向

- 将 `llm.py` 中的 `StubLLMClient` 替换成真实 OpenAI / 其他模型调用
- 将 `executor.py` 中的模拟执行替换为真实接口调用或测试框架
- 接入 Jira、禅道、GitHub PR、接口平台等系统
