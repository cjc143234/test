from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class DefectRecord(BaseModel):
    id: str
    title: str
    module: str
    severity: Literal["low", "medium", "high", "critical"]
    root_cause: str


class EndpointSpec(BaseModel):
    path: str
    method: str
    module: str
    description: str
    request_fields: list[str] = Field(default_factory=list)
    response_fields: list[str] = Field(default_factory=list)


class ApiSpec(BaseModel):
    service: str
    endpoints: list[EndpointSpec]


class Feature(BaseModel):
    module: str
    summary: str
    acceptance_criteria: list[str] = Field(default_factory=list)


class RiskItem(BaseModel):
    module: str
    risk: str
    source: Literal["requirements", "defects", "api"]
    priority: Literal["low", "medium", "high"]


class TestCase(BaseModel):
    id: str
    title: str
    module: str
    level: Literal["smoke", "functional", "regression", "boundary"]
    preconditions: list[str] = Field(default_factory=list)
    steps: list[str] = Field(default_factory=list)
    expected_results: list[str] = Field(default_factory=list)
    linked_risks: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)


class ExecutionResult(BaseModel):
    test_case_id: str
    status: Literal["passed", "failed", "blocked"]
    summary: str
    evidence: list[str] = Field(default_factory=list)


class AgentReport(BaseModel):
    features: list[Feature]
    risks: list[RiskItem]
    test_cases: list[TestCase]
    selected_regression_suite: list[TestCase]
    execution_results: list[ExecutionResult]
