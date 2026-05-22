"""
LLM 调用封装
使用 Anthropic API 调用 Claude Haiku 4.5
"""

import os
import time

from anthropic import Anthropic
import config


FALLBACK_OUTPUT = "（思想之流暂时中断）"


class LLMClient:
    def __init__(self, api_key: str | None = None):
        api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("缺少 ANTHROPIC_API_KEY 环境变量")
        self.client = Anthropic(api_key=api_key)

    def call(self, system: str, user: str) -> str:
        """
        发送一次 LLM 调用，返回纯文本响应。

        Args:
            system: system prompt
            user: user prompt

        Returns:
            模型返回的字符串（已去除首尾空白）。
            网络/限流等异常会指数退避重试，仍失败则返回 FALLBACK_OUTPUT。
        """
        attempts = 3
        delay = 1.0
        last_err: Exception | None = None
        for i in range(attempts):
            try:
                response = self.client.messages.create(
                    model=config.LLM_MODEL,
                    max_tokens=config.LLM_MAX_TOKENS,
                    temperature=config.LLM_TEMPERATURE,
                    system=system,
                    messages=[{"role": "user", "content": user}],
                )
                return response.content[0].text.strip()
            except Exception as e:
                last_err = e
                if i < attempts - 1:
                    time.sleep(delay)
                    delay *= 2
        print(f"[LLMClient] 调用失败 {attempts} 次：{last_err}")
        return FALLBACK_OUTPUT
