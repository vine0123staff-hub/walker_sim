"""
walker.py 单元测试
覆盖 Step 1 的所有核心方法。
"""

import shutil
import tempfile
import unittest
from pathlib import Path

import config
from walker import Walker


def _make_walker_dir(tmp_root: Path, walker_id: str = "walker_test") -> Path:
    d = tmp_root / walker_id
    d.mkdir(parents=True, exist_ok=True)
    (d / config.COLLECTIVE_UNCONSCIOUS_FILENAME).write_text("原型一\n原型二\n", encoding="utf-8")
    (d / config.MEMORY_FILENAME).write_text("我要活下去，尽量活得久。\n如果饿了，要吃东西。\n", encoding="utf-8")
    (d / config.THOUGHT_FILENAME).write_text("", encoding="utf-8")
    return d


class ProcessThoughtLineTest(unittest.TestCase):
    def test_pure_thought_short(self):
        out = Walker._process_thought_line("纯思想，没有行动")
        self.assertEqual(out, "纯思想，没有行动")

    def test_thought_with_action(self):
        out = Walker._process_thought_line("我好饿啊，得吃点东西。<行动>[吃]")
        self.assertEqual(out, "我好饿啊，得吃点东西。<行动>[吃]")

    def test_long_thought_truncated_action_preserved(self):
        long_text = "啊" * 200
        out = Walker._process_thought_line(f"{long_text}<行动>[吃]")
        self.assertTrue(out.endswith("<行动>[吃]"))
        # 截断到 90 + action tag
        body = out[: -len("<行动>[吃]")]
        self.assertEqual(len(body), config.THOUGHT_TEXT_BUDGET_CHARS)
        self.assertEqual(body, "啊" * config.THOUGHT_TEXT_BUDGET_CHARS)

    def test_multiple_action_tags_only_first_kept(self):
        out = Walker._process_thought_line("先吃<行动>[吃]再吃<行动>[吃]")
        # 应该只保留一个 <行动>[吃]
        self.assertEqual(out.count("<行动>[吃]"), 1)
        self.assertTrue(out.endswith("<行动>[吃]"))
        # 剩余文字应该是 "先吃再吃"（移除全部标签后）
        body = out[: -len("<行动>[吃]")]
        self.assertEqual(body, "先吃再吃")

    def test_none_input_returns_empty(self):
        self.assertEqual(Walker._process_thought_line(None), "")

    def test_action_only_no_text(self):
        out = Walker._process_thought_line("<行动>[吃]")
        self.assertEqual(out, "<行动>[吃]")

    def test_invalid_action_value_still_kept_as_first(self):
        # _process_thought_line 不校验合法性，那是 parse_action 的事
        out = Walker._process_thought_line("做点啥<行动>[飞]")
        self.assertEqual(out, "做点啥<行动>[飞]")


class ParseActionTest(unittest.TestCase):
    def test_valid_action(self):
        self.assertEqual(Walker.parse_action("好饿<行动>[吃]"), "吃")

    def test_action_only(self):
        self.assertEqual(Walker.parse_action("<行动>[吃]"), "吃")

    def test_no_action(self):
        self.assertIsNone(Walker.parse_action("我只是想想"))

    def test_invalid_action(self):
        self.assertIsNone(Walker.parse_action("跑路<行动>[飞]"))

    def test_multiple_only_first_returned(self):
        self.assertEqual(Walker.parse_action("<行动>[吃]<行动>[吃]"), "吃")

    def test_empty_input(self):
        self.assertIsNone(Walker.parse_action(""))
        self.assertIsNone(Walker.parse_action(None))

    def test_case_sensitive_wrong_brackets(self):
        # 半角中文括号都不能匹配
        self.assertIsNone(Walker.parse_action("<行动>（吃）"))
        self.assertIsNone(Walker.parse_action("[行动][吃]"))


class ComputeFeelingTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        _make_walker_dir(self.tmp, "walker_test")
        self.w = Walker("walker_test", data_dir=str(self.tmp))

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_critical_hunger(self):
        self.w.satiety = 10
        self.assertEqual(self.w.compute_feeling(), "我快要饿死了")

    def test_very_hungry(self):
        self.w.satiety = 30
        self.assertEqual(self.w.compute_feeling(), "我很饿")

    def test_slight_hunger(self):
        self.w.satiety = 65
        self.assertEqual(self.w.compute_feeling(), "我有点饿")

    def test_hunger_boundary_70_no_feeling(self):
        # satiety < 70 才触发，70 本身不触发
        self.w.satiety = 70
        self.assertIsNone(self.w.compute_feeling())

    def test_neutral_satiety(self):
        self.w.satiety = 100
        self.assertIsNone(self.w.compute_feeling())

    def test_full(self):
        self.w.satiety = 101  # > 200 * 0.5
        self.assertEqual(self.w.compute_feeling(), "我吃饱了")

    def test_uncomfortable(self):
        self.w.satiety = 160  # > 200 * 0.75 = 150
        self.assertEqual(self.w.compute_feeling(), "我难受了")

    def test_about_to_burst(self):
        self.w.satiety = 185  # > 200 * 0.9 = 180
        self.assertEqual(self.w.compute_feeling(), "我快要撑死了")

    def test_dead_walker_no_feeling(self):
        self.w.satiety = 10
        self.w.status = "死"
        self.assertIsNone(self.w.compute_feeling())


class PrependThoughtTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        _make_walker_dir(self.tmp, "walker_test")
        self.w = Walker("walker_test", data_dir=str(self.tmp))

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_first_thought_to_empty(self):
        self.w.prepend_thought("第一条思想")
        content = self.w.read_thought()
        self.assertEqual(content.splitlines()[0], "第一条思想")
        self.assertTrue(content.endswith("\n"))

    def test_fifo_order(self):
        self.w.prepend_thought("旧思想")
        self.w.prepend_thought("新思想")
        lines = self.w.read_thought().splitlines()
        self.assertEqual(lines[0], "新思想")
        self.assertEqual(lines[1], "旧思想")

    def test_multiline_input_only_first_kept(self):
        self.w.prepend_thought("第一行\n第二行\n第三行")
        lines = self.w.read_thought().splitlines()
        self.assertEqual(lines[0], "第一行")
        self.assertEqual(len(lines), 1)

    def test_max_lines_truncated(self):
        for i in range(config.THOUGHT_MAX_LINES + 10):
            self.w.prepend_thought(f"思想{i}")
        lines = self.w.read_thought().splitlines()
        self.assertEqual(len(lines), config.THOUGHT_MAX_LINES)
        # 最新的应该在第 0 位
        self.assertEqual(lines[0], f"思想{config.THOUGHT_MAX_LINES + 9}")
        # 最早的 10 条应该被丢弃
        self.assertEqual(lines[-1], f"思想10")

    def test_empty_line_skipped(self):
        self.w.prepend_thought("")
        self.w.prepend_thought("   ")
        self.assertEqual(self.w.read_thought(), "")

    def test_none_input_no_crash(self):
        self.w.prepend_thought(None)
        self.assertEqual(self.w.read_thought(), "")

    def test_long_thought_truncated_inside(self):
        long = "啊" * 200 + "<行动>[吃]"
        self.w.prepend_thought(long)
        first = self.w.read_thought().splitlines()[0]
        self.assertTrue(first.endswith("<行动>[吃]"))
        body = first[: -len("<行动>[吃]")]
        self.assertEqual(len(body), config.THOUGHT_TEXT_BUDGET_CHARS)


class PrependThoughtIfNotDuplicateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        _make_walker_dir(self.tmp, "walker_test")
        self.w = Walker("walker_test", data_dir=str(self.tmp))

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_first_write_succeeds(self):
        self.assertTrue(self.w.prepend_thought_if_not_duplicate("我有点饿"))
        self.assertEqual(self.w.read_thought().splitlines()[0], "我有点饿")

    def test_duplicate_skipped(self):
        self.w.prepend_thought_if_not_duplicate("我有点饿")
        result = self.w.prepend_thought_if_not_duplicate("我有点饿")
        self.assertFalse(result)
        self.assertEqual(len(self.w.read_thought().splitlines()), 1)

    def test_different_line_inserts(self):
        self.w.prepend_thought_if_not_duplicate("我有点饿")
        result = self.w.prepend_thought_if_not_duplicate("我很饿")
        self.assertTrue(result)
        lines = self.w.read_thought().splitlines()
        self.assertEqual(lines[0], "我很饿")
        self.assertEqual(lines[1], "我有点饿")

    def test_whitespace_diff_treated_as_duplicate(self):
        self.w.prepend_thought_if_not_duplicate("我有点饿")
        # 加了首尾空白也算重复
        result = self.w.prepend_thought_if_not_duplicate("  我有点饿  ")
        self.assertFalse(result)


if __name__ == "__main__":
    unittest.main()
