"""
mock LLM 客户端：用固定/受控输出代替真实 API 调用，
方便在无 API key 的情况下跑通整个回合流程并写测试。
"""


class FixedMockLLM:
    """永远返回同一段文本。"""

    def __init__(self, output: str = "<行动>[吃]"):
        self.output = output
        self.calls = 0
        self.last_system = None
        self.last_user = None

    def call(self, system: str, user: str) -> str:
        self.calls += 1
        self.last_system = system
        self.last_user = user
        return self.output


class ScriptedMockLLM:
    """按预设脚本逐回合返回不同输出。脚本用尽后循环最后一个。"""

    def __init__(self, script: list[str]):
        assert script, "脚本不能为空"
        self.script = script
        self.calls = 0

    def call(self, system: str, user: str) -> str:
        if self.calls < len(self.script):
            out = self.script[self.calls]
        else:
            out = self.script[-1]
        self.calls += 1
        return out
