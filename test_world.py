"""
world.py 集成测试
用 mock LLM 跑回合流程，验证 5 阶段都按 README 顺序执行。
"""

import json
import shutil
import tempfile
import unittest
from pathlib import Path

import config
from walker import Walker
from world import World
from mock_llm import FixedMockLLM, ScriptedMockLLM


def _seed_walker_dir(root: Path, walker_id: str) -> Path:
    d = root / walker_id
    d.mkdir(parents=True, exist_ok=True)
    (d / config.COLLECTIVE_UNCONSCIOUS_FILENAME).write_text(
        "存在即是受苦。\n", encoding="utf-8"
    )
    (d / config.MEMORY_FILENAME).write_text(
        "我要活下去，尽量活得久。\n如果饿了，要吃东西。\n", encoding="utf-8"
    )
    (d / config.THOUGHT_FILENAME).write_text("", encoding="utf-8")
    return d


class WorldRunTickTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.data_dir = self.tmp / "data"
        self.logs_dir = self.tmp / "logs"
        self.data_dir.mkdir()
        self.logs_dir.mkdir()
        _seed_walker_dir(self.data_dir, "walker_test")

        # 重定向 logs 目录
        self._orig_logs_dir = config.LOGS_DIR
        config.LOGS_DIR = str(self.logs_dir)

        self.walker = Walker("walker_test", data_dir=str(self.data_dir))

    def tearDown(self):
        config.LOGS_DIR = self._orig_logs_dir
        shutil.rmtree(self.tmp)

    def _read_logs(self) -> list[dict]:
        log_files = list(self.logs_dir.glob("*.jsonl"))
        self.assertEqual(len(log_files), 1, "应当恰好一个日志文件")
        with open(log_files[0], encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]

    def test_single_tick_full_pipeline(self):
        llm = FixedMockLLM("好饿，吃点东西。<行动>[吃]")
        world = World([self.walker], llm)
        world.run_tick()

        # 初始 100：metabolize -1 → 99，eat +3 → 102
        self.assertEqual(self.walker.satiety, 102)
        self.assertEqual(self.walker.status, "活")

        # 思想：第 1 行应该是 LLM 输出
        tht_lines = self.walker.read_thought().splitlines()
        self.assertTrue(tht_lines[0].endswith("<行动>[吃]"))

        # 99 < 100=max*0.5 → 不该有"我吃饱了"。99 也 > 70 → 不该有饥饿感受。
        # 这一回合不该插入感受
        self.assertEqual(len(tht_lines), 1)

        # 资源被消费
        self.assertEqual(world.resources[0].abundance, config.RESOURCE_POINTS[0]["abundance"] - 1)

        # 日志
        logs = self._read_logs()
        self.assertEqual(len(logs), 1)
        e = logs[0]
        self.assertEqual(e["tick"], 1)
        self.assertEqual(e["satiety_before"], 100)
        self.assertEqual(e["satiety_after"], 102)
        self.assertEqual(e["action"], "吃")
        self.assertTrue(e["action_executed"])
        self.assertIn("llm_output", e)

    def test_feeling_inserted_when_hungry(self):
        # 让饱食度先掉到饥饿区
        self.walker.satiety = 65  # 触发"我有点饿"（< 70）
        llm = FixedMockLLM("继续走着看吧。")  # 不吃
        world = World([self.walker], self.walker.__class__ and llm)
        # 上一行有点绕，重写
        world = World([self.walker], llm)
        world.run_tick()

        # 代谢后 64，仍触发"我有点饿"
        tht_lines = self.walker.read_thought().splitlines()
        # LLM 输出在最上面，下面是感受
        self.assertEqual(tht_lines[0], "继续走着看吧。")
        self.assertEqual(tht_lines[1], "我有点饿")

        logs = self._read_logs()
        self.assertEqual(logs[0]["feeling"], "我有点饿")
        self.assertTrue(logs[0]["feeling_inserted"])

    def test_feeling_not_duplicated(self):
        self.walker.satiety = 65
        llm = FixedMockLLM("嗯。")
        world = World([self.walker], llm)
        world.run_tick()  # 插入"我有点饿"，思想顶部变成 LLM 输出，第二行是感受
        # 下一回合：64 → 63，仍触发"我有点饿"
        # 注意：感受比较的是当前思想第 1 行，此时第 1 行是上回合的 LLM 输出 "嗯。"
        # 因此本回合"我有点饿"会插入（不是与上一次的感受比较，而是与当前顶行比较）。
        # 这符合 README "若思想第 1 行已是同一句感受，跳过；否则插入到思想第 1 行" 的设计。
        world.run_tick()

        lines = self.walker.read_thought().splitlines()
        # 顶部：本回合 LLM 输出，第二行：本回合感受，第三行：上回合 LLM 输出，第四行：上回合感受
        self.assertEqual(lines[0], "嗯。")
        self.assertEqual(lines[1], "我有点饿")
        self.assertEqual(lines[2], "嗯。")
        self.assertEqual(lines[3], "我有点饿")

    def test_feeling_dedup_when_top_is_same_feeling(self):
        # 构造场景：思想顶部已经是"我有点饿"
        self.walker.prepend_thought("我有点饿")
        self.walker.satiety = 65
        llm = FixedMockLLM("（思想之流暂时中断）")  # 一个不带行动的输出
        world = World([self.walker], llm)
        world.run_tick()

        lines = self.walker.read_thought().splitlines()
        # 感受不会重复插入；但 LLM 输出还是会插入
        self.assertEqual(lines[0], "（思想之流暂时中断）")
        # 第二行还是原来的"我有点饿"，没有重复
        self.assertEqual(lines[1], "我有点饿")
        self.assertEqual(lines.count("我有点饿"), 1)

        logs = self._read_logs()
        self.assertEqual(logs[0]["feeling"], "我有点饿")
        self.assertFalse(logs[0]["feeling_inserted"])

    def test_starvation_death_in_metabolism_skips_phases(self):
        self.walker.satiety = 1  # 代谢后 → 0 → 饿死
        llm = FixedMockLLM("<行动>[吃]")
        world = World([self.walker], llm)
        world.run_tick()

        self.assertEqual(self.walker.status, "死")
        self.assertEqual(self.walker.death_cause, "饿死")
        # 死了就不应该有 LLM 调用，也没有思想新增
        self.assertEqual(llm.calls, 0)
        self.assertEqual(self.walker.read_thought(), "")

        logs = self._read_logs()
        self.assertEqual(logs[0]["died_at_phase"], "metabolism")

    def test_overeat_death_in_eating_phase(self):
        self.walker.satiety = 198  # 代谢 → 197，进食 +3 → 200，撑死
        llm = FixedMockLLM("再吃一口吧。<行动>[吃]")
        world = World([self.walker], llm)
        world.run_tick()

        self.assertEqual(self.walker.status, "死")
        self.assertEqual(self.walker.death_cause, "撑死")
        logs = self._read_logs()
        self.assertEqual(logs[0]["died_at_phase"], "eating")
        self.assertTrue(logs[0]["action_executed"])

    def test_invalid_action_not_executed(self):
        llm = FixedMockLLM("我想<行动>[飞]")
        world = World([self.walker], llm)
        before = world.resources[0].abundance
        world.run_tick()

        # 资源没被消耗
        self.assertEqual(world.resources[0].abundance, before)
        logs = self._read_logs()
        self.assertIsNone(logs[0]["action"])
        self.assertFalse(logs[0]["action_executed"])

    def test_no_action_just_thought(self):
        llm = FixedMockLLM("我只是在想。")
        world = World([self.walker], llm)
        before = world.resources[0].abundance
        world.run_tick()
        self.assertEqual(world.resources[0].abundance, before)
        self.assertEqual(self.walker.satiety, 99)
        lines = self.walker.read_thought().splitlines()
        self.assertEqual(lines[0], "我只是在想。")

    def test_resource_exhausted_eat_fails(self):
        # 把资源清空
        world = World([self.walker], FixedMockLLM("<行动>[吃]"))
        world.resources[0].abundance = 0
        world.run_tick()
        # find_resource_at 在 abundance=0 时返回 None，进食不触发
        self.assertEqual(self.walker.satiety, 99)
        logs = self._read_logs()
        self.assertEqual(logs[0]["action"], "吃")
        self.assertFalse(logs[0]["action_executed"])

    def test_phase_order_metabolism_before_feeling_before_thought_before_action(self):
        # 设计一个剧本验证顺序：
        # satiety=71，代谢后 70 → 不再触发"我有点饿"（README 严格 < 70）
        # 但如果"感受"在"代谢"之前算，satiety=71 也不会触发。
        # 我们换个用例：satiety=70 → 代谢 → 69 → 触发"我有点饿"。
        self.walker.satiety = 70
        llm = FixedMockLLM("嗯。")
        world = World([self.walker], llm)
        world.run_tick()
        self.assertEqual(self.walker.satiety, 69)
        lines = self.walker.read_thought().splitlines()
        self.assertEqual(lines[1], "我有点饿")  # 感受在 LLM 输出下面


if __name__ == "__main__":
    unittest.main()
