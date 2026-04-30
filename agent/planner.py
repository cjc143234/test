from __future__ import annotations

import re
from collections import defaultdict

from agent.llm import LLMClient
from agent.models import ApiSpec, DefectRecord, Feature, RiskItem, TestCase


FEATURE_RE = re.compile(r"^- \*\*(?P<module>[^*]+)\*\*: (?P<summary>.+)$")
ACCEPTANCE_RE = re.compile(r"^  - (?P<criteria>.+)$")


class TestPlanningAgent:
    def __init__(self, llm_client: LLMClient) -> None:
        self.llm_client = llm_client

    def extract_features(self, requirements_text: str) -> list[Feature]:
        features: list[Feature] = []
        current_feature: Feature | None = None

        for raw_line in requirements_text.splitlines():
            line = raw_line.rstrip()
            feature_match = FEATURE_RE.match(line)
            if feature_match:
                current_feature = Feature(
                    module=feature_match.group("module").strip(),
                    summary=feature_match.group("summary").strip(),
                    acceptance_criteria=[],
                )
                features.append(current_feature)
                continue

            criteria_match = ACCEPTANCE_RE.match(line)
            if criteria_match and current_feature is not None:
                current_feature.acceptance_criteria.append(criteria_match.group("criteria").strip())

        return features

    def identify_risks(
        self,
        features: list[Feature],
        defects: list[DefectRecord],
        api_spec: ApiSpec,
    ) -> list[RiskItem]:
        risks: list[RiskItem] = []

        for feature in features:
            for criteria in feature.acceptance_criteria:
                priority = "high" if any(token in criteria for token in ("失败", "错误", "异常", "权限")) else "medium"
                risks.append(
                    RiskItem(
                        module=feature.module,
                        risk=f"需求场景需要覆盖: {criteria}",
                        source="requirements",
                        priority=priority,
                    )
                )

        for defect in defects:
            priority = "high" if defect.severity in {"high", "critical"} else "medium"
            risks.append(
                RiskItem(
                    module=defect.module,
                    risk=f"历史缺陷回归: {defect.title} / 根因: {defect.root_cause}",
                    source="defects",
                    priority=priority,
                )
            )

        for endpoint in api_spec.endpoints:
            if not endpoint.request_fields or not endpoint.response_fields:
                risks.append(
                    RiskItem(
                        module=endpoint.module,
                        risk=f"接口契约字段不完整: {endpoint.method} {endpoint.path}",
                        source="api",
                        priority="high",
                    )
                )
            else:
                risks.append(
                    RiskItem(
                        module=endpoint.module,
                        risk=f"接口字段与状态码需要校验: {endpoint.method} {endpoint.path}",
                        source="api",
                        priority="medium",
                    )
                )

        deduplicated: dict[tuple[str, str], RiskItem] = {}
        for risk in risks:
            deduplicated[(risk.module, risk.risk)] = risk
        return list(deduplicated.values())

    def generate_test_cases(self, features: list[Feature], risks: list[RiskItem], api_spec: ApiSpec) -> list[TestCase]:
        cases: list[TestCase] = []
        grouped_risks: dict[str, list[RiskItem]] = defaultdict(list)
        grouped_endpoints: dict[str, list[str]] = defaultdict(list)

        for risk in risks:
            grouped_risks[risk.module].append(risk)
        for endpoint in api_spec.endpoints:
            grouped_endpoints[endpoint.module].append(f"{endpoint.method} {endpoint.path}")

        counter = 1
        for feature in features:
            module_risks = grouped_risks.get(feature.module, [])
            endpoints = grouped_endpoints.get(feature.module, [])

            cases.append(
                TestCase(
                    id=f"TC-{counter:03d}",
                    title=f"{feature.module} 正向功能验证",
                    module=feature.module,
                    level="functional",
                    preconditions=["测试环境可访问", "依赖服务已启动"],
                    steps=[
                        f"准备 {feature.module} 的有效输入数据",
                        "按业务主流程执行",
                        "检查页面或接口返回结果",
                    ],
                    expected_results=[
                        self.llm_client.summarize(feature.summary),
                        "结果与验收标准一致",
                    ],
                    linked_risks=[risk.risk for risk in module_risks[:3]],
                    tags=["auto-generated", "positive"],
                )
            )
            counter += 1

            if feature.acceptance_criteria:
                cases.append(
                    TestCase(
                        id=f"TC-{counter:03d}",
                        title=f"{feature.module} 边界与异常处理",
                        module=feature.module,
                        level="boundary",
                        preconditions=["测试环境可访问"],
                        steps=[
                            "构造缺失字段、错误权限或非法状态输入",
                            "执行同一业务流程",
                            "记录错误提示和恢复行为",
                        ],
                        expected_results=[
                            "系统返回明确错误提示",
                            "数据不应被错误写入",
                        ],
                        linked_risks=[risk.risk for risk in module_risks if risk.priority == "high"][:3],
                        tags=["auto-generated", "negative"],
                    )
                )
                counter += 1

            if endpoints:
                cases.append(
                    TestCase(
                        id=f"TC-{counter:03d}",
                        title=f"{feature.module} 接口回归校验",
                        module=feature.module,
                        level="regression",
                        preconditions=["接口鉴权 token 有效"],
                        steps=[
                            "遍历该模块核心接口",
                            f"校验接口集合: {', '.join(endpoints)}",
                            "比对核心字段、状态码和业务约束",
                        ],
                        expected_results=[
                            "状态码符合预期",
                            "核心响应字段完整且语义正确",
                        ],
                        linked_risks=[risk.risk for risk in module_risks if "接口" in risk.risk][:3],
                        tags=["auto-generated", "api"],
                    )
                )
                counter += 1

        return cases

    def select_regression_suite(self, test_cases: list[TestCase], changed_modules: list[str]) -> list[TestCase]:
        selected = [
            case
            for case in test_cases
            if case.module in changed_modules or case.level in {"smoke", "regression"}
        ]
        seen: set[str] = set()
        unique_selected: list[TestCase] = []
        for case in selected:
            if case.id not in seen:
                seen.add(case.id)
                unique_selected.append(case)
        return unique_selected
