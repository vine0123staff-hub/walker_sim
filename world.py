"""
World 类
管理：资源点 + walker 列表 + 回合调度

回合流程（每 tick 对每个活的 walker 依次执行）：
1. 身体阶段：metabolize → check_death
2. 感受阶段：compute_feeling → prepend_thought_if_not_duplicate
3. 思考阶段：build_prompt → call_llm → prepend_thought
4. 行动阶段：parse_action → 若是吃且资源充足 → 消费 + 进食 → check_death
5. 日志阶段：写入 jsonl
"""

import json
import time
from pathlib import Path
from datetime import datetime

import config
from walker import Walker
from prompts import build_messages
from llm_client import LLMClient


class ResourcePoint:
    def __init__(self, id: int, coord: tuple, abundance: int, type: str):
        self.id = id
        self.coord = coord
        self.abundance = abundance
        self.type = type
    
    def consume(self, amount: int = 1) -> bool:
        """消费指定量的资源，返回是否成功"""
        if self.abundance < amount:
            return False
        self.abundance -= amount
        return True
    
    def snapshot(self) -> dict:
        return {
            "id": self.id,
            "coord": self.coord,
            "abundance": self.abundance,
            "type": self.type,
        }


class World:
    def __init__(self, walkers: list[Walker], llm_client: LLMClient):
        self.walkers = walkers
        self.llm = llm_client
        self.resources = [
            ResourcePoint(
                id=rp["id"],
                coord=rp["coord"],
                abundance=rp["abundance"],
                type=rp["type"],
            )
            for rp in config.RESOURCE_POINTS
        ]
        self.tick_count = 0
        
        # 日志文件
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.log_path = Path(config.LOGS_DIR) / f"run_{ts}.jsonl"
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
    
    def find_resource_at(self, coord: tuple) -> ResourcePoint | None:
        """查找指定坐标的资源点（返回第一个匹配的）"""
        for rp in self.resources:
            if rp.coord == coord and rp.abundance > 0:
                return rp
        return None
    
    def run_tick(self) -> None:
        """运行一个回合"""
        self.tick_count += 1
        
        for walker in self.walkers:
            if walker.status != "活":
                continue
            
            log_entry = {
                "tick": self.tick_count,
                "walker_id": walker.walker_id,
                "satiety_before": walker.satiety,
            }
            
            # ========== 1. 身体阶段 ==========
            walker.metabolize()
            if walker.check_death():
                log_entry["satiety_after"] = walker.satiety
                log_entry["death_cause"] = walker.death_cause
                log_entry["died_at_phase"] = "metabolism"
                self._write_log(log_entry)
                continue
            
            # ========== 2. 感受阶段 ==========
            feeling = walker.compute_feeling()
            log_entry["feeling"] = None
            log_entry["feeling_inserted"] = False
            if feeling:
                inserted = walker.prepend_thought_if_not_duplicate(feeling)
                log_entry["feeling"] = feeling
                log_entry["feeling_inserted"] = inserted

            # ========== 3. 思考阶段 ==========
            system, user = build_messages(
                walker.walker_id,
                walker.read_collective_unconscious(),
                walker.read_memory(),
                walker.read_thought(),
            )
            llm_output = self.llm.call(system, user)
            log_entry["llm_output"] = llm_output
            walker.prepend_thought(llm_output)

            # ========== 4. 行动阶段 ==========
            action = Walker.parse_action(llm_output)
            log_entry["action"] = None
            log_entry["action_executed"] = False
            if action == "吃":
                log_entry["action"] = "吃"
                rp = self.find_resource_at(walker.coord)
                if rp:
                    rp.consume(config.EAT_COST)
                    walker.eat()
                    log_entry["action_executed"] = True
                    log_entry["resource_remaining"] = rp.abundance
                    if walker.check_death():
                        log_entry["death_cause"] = walker.death_cause
                        log_entry["died_at_phase"] = "eating"

            # ========== 5. 日志阶段 ==========
            log_entry["satiety_after"] = walker.satiety
            self._write_log(log_entry)
    
    def _write_log(self, entry: dict) -> None:
        """追加一行 jsonl 日志"""
        with open(self.log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    
    def all_dead(self) -> bool:
        """所有 walker 是否都死了"""
        return all(w.status == "死" for w in self.walkers)
    
    def snapshot(self) -> dict:
        """整个世界的状态快照"""
        return {
            "tick": self.tick_count,
            "resources": [rp.snapshot() for rp in self.resources],
            "walkers": [w.snapshot() for w in self.walkers],
        }
