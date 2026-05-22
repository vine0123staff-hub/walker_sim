"""
Walker 类
管理一个数字生物的：身体状态 + 三份文档（集体潜意识、记忆、思想）

文档读写规则：
- collective_unconscious.txt：只读
- memory.txt：前 N 行核心锁定，其余可读写
- thought.txt：FIFO，新内容插入第 1 行，超出 MAX_LINES 丢弃末行
"""

import os
import re
from pathlib import Path
import config


class Walker:
    def __init__(self, walker_id: str, data_dir: str = config.DATA_DIR):
        self.walker_id = walker_id
        self.dir = Path(data_dir) / walker_id
        
        # 身体状态
        self.satiety = config.INITIAL_SATIETY
        self.max_satiety = config.MAX_SATIETY
        self.coord = (0, 0)
        self.status = "活"   # "活" | "死"
        self.death_cause = None  # None | "饿死" | "撑死"
        
        # 文档路径
        self.cu_path = self.dir / config.COLLECTIVE_UNCONSCIOUS_FILENAME
        self.mem_path = self.dir / config.MEMORY_FILENAME
        self.tht_path = self.dir / config.THOUGHT_FILENAME
        
        # 验证文档存在
        assert self.cu_path.exists(), f"缺失集体潜意识文档：{self.cu_path}"
        assert self.mem_path.exists(), f"缺失记忆文档：{self.mem_path}"
        assert self.tht_path.exists(), f"缺失思想文档：{self.tht_path}"
    
    # ============ 文档读取 ============
    
    def read_collective_unconscious(self) -> str:
        """读取集体潜意识全文"""
        return self.cu_path.read_text(encoding="utf-8")
    
    def read_memory(self) -> str:
        """读取记忆全文"""
        return self.mem_path.read_text(encoding="utf-8")
    
    def read_thought(self) -> str:
        """读取思想全文（从新到旧，第 1 行为最新）"""
        return self.tht_path.read_text(encoding="utf-8")
    
    # ============ 思想写入（核心方法）============
    
    def prepend_thought(self, line: str) -> None:
        """
        将一行内容插入思想第 1 行。
        - 自动应用截断逻辑（保留行动标签 + 90 字符思想正文）
        - 若超出 THOUGHT_MAX_LINES 则丢弃末尾行
        - 不允许多行：line 内含 \n 时只取第 1 行
        """
        if line is None:
            return
        stripped = line.strip()
        if "\n" in stripped:
            picked = ""
            for candidate in stripped.split("\n"):
                if candidate.strip():
                    picked = candidate.strip()
                    break
            stripped = picked

        processed = self._process_thought_line(stripped)
        if not processed:
            return

        existing = self.tht_path.read_text(encoding="utf-8")
        lines = existing.splitlines() if existing.strip() else []
        lines.insert(0, processed)
        if len(lines) > config.THOUGHT_MAX_LINES:
            lines = lines[: config.THOUGHT_MAX_LINES]
        self.tht_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    def prepend_thought_if_not_duplicate(self, line: str) -> bool:
        """
        如果思想第 1 行不是同样内容，则插入。
        返回是否实际插入了。
        用于感受的去重写入。
        """
        if line is None:
            return False
        target = line.strip()
        if not target:
            return False
        existing = self.tht_path.read_text(encoding="utf-8")
        first_line = ""
        if existing.strip():
            first_line = existing.splitlines()[0].strip()
        if first_line == target:
            return False
        self.prepend_thought(target)
        return True
    
    @staticmethod
    def _process_thought_line(line: str) -> str:
        """
        处理一行思想内容，应用字符限制规则：
        1. 用正则 config.ACTION_PATTERN 提取第一个行动标签（如果有）
        2. 移除所有行动标签后的剩余文字
        3. 剩余文字截断到 THOUGHT_TEXT_BUDGET_CHARS（90）
        4. 把行动标签拼回到截断文字末尾
        5. 返回最终字符串
        
        例子：
            输入: "我好饿啊，必须得吃东西了，再不吃就死了。<行动>[吃]"
            输出: "我好饿啊，必须得吃东西了，再不吃就死了。<行动>[吃]"
            
            输入: "（一段超过 90 字符的长思想） <行动>[吃]"
            输出: "（截断到 90 字符的思想）<行动>[吃]"
            
            输入: "纯思想，没有行动"
            输出: "纯思想，没有行动"  （不超过 90 字符直接返回）
        """
        if line is None:
            return ""
        matches = re.findall(config.ACTION_PATTERN, line)
        first_action_tag = f"<行动>[{matches[0]}]" if matches else None

        remaining = re.sub(config.ACTION_PATTERN, "", line).strip()
        if len(remaining) > config.THOUGHT_TEXT_BUDGET_CHARS:
            remaining = remaining[: config.THOUGHT_TEXT_BUDGET_CHARS]

        if first_action_tag:
            return remaining + first_action_tag
        return remaining
    
    # ============ 行动解析 ============
    
    @staticmethod
    def parse_action(llm_output: str) -> str | None:
        """
        从 LLM 输出中解析行动。
        - 严格匹配 config.ACTION_PATTERN
        - 只取第一个匹配的行动（避免一回合刷多次）
        - 必须是 config.VALID_ACTIONS 中的合法行动
        - 返回行动名（如 "吃"）或 None
        """
        if not llm_output:
            return None
        matches = re.findall(config.ACTION_PATTERN, llm_output)
        if not matches:
            return None
        first = matches[0]
        if first not in config.VALID_ACTIONS:
            return None
        return first
    
    # ============ 身体操作 ============
    
    def metabolize(self) -> None:
        """被动代谢：饱食度 -= METABOLISM_RATE"""
        if self.status != "活":
            return
        self.satiety -= config.METABOLISM_RATE
    
    def eat(self) -> bool:
        """
        进食：饱食度 += EAT_GAIN
        返回是否成功进食（由 world 在调用前检查资源）
        """
        if self.status != "活":
            return False
        self.satiety += config.EAT_GAIN
        return True
    
    def check_death(self) -> bool:
        """
        检查是否死亡。如果死亡，设置 status 和 death_cause。
        返回是否刚刚死亡（用于触发停止后续处理）。
        """
        if self.status != "活":
            return False
        if self.satiety <= 0:
            self.status = "死"
            self.death_cause = "饿死"
            return True
        if self.satiety >= self.max_satiety:
            self.status = "死"
            self.death_cause = "撑死"
            return True
        return False
    
    # ============ 感受生成 ============
    
    def compute_feeling(self) -> str | None:
        """
        基于当前饱食度，按优先级返回一条感受。
        判断顺序：饥饿三档（从最危险）→ 撑饱三档（从最危险）。
        命中即停，未命中返回 None。
        """
        if self.status != "活":
            return None
        for threshold, feeling in config.HUNGER_THRESHOLDS:
            if self.satiety < threshold:
                return feeling
        for ratio, feeling in config.FULLNESS_THRESHOLDS:
            if self.satiety > self.max_satiety * ratio:
                return feeling
        return None
    
    # ============ 状态快照 ============
    
    def snapshot(self) -> dict:
        """返回当前状态的字典，用于日志"""
        return {
            "walker_id": self.walker_id,
            "satiety": self.satiety,
            "coord": self.coord,
            "status": self.status,
            "death_cause": self.death_cause,
        }
