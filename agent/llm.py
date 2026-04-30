from __future__ import annotations

from typing import Protocol


class LLMClient(Protocol):
    def summarize(self, text: str) -> str:
        ...


class StubLLMClient:
    """本地演示版 LLM client。

    真实接入时可以替换为 OpenAI 或企业模型网关。
    """

    def summarize(self, text: str) -> str:
        normalized = " ".join(text.split())
        if len(normalized) <= 180:
            return normalized
        return normalized[:177] + "..."
