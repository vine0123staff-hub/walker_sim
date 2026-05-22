"""
walker_sim 主入口
"""

import argparse
import json
import time
import sys

import config
from walker import Walker
from world import World
from llm_client import LLMClient
from mock_llm import FixedMockLLM, ScriptedMockLLM


# ============ ANSI 颜色 ============
class C:
    RESET = "\033[0m"
    DIM = "\033[2m"
    RED = "\033[31m"
    YELLOW = "\033[33m"
    GREEN = "\033[32m"
    CYAN = "\033[36m"
    MAGENTA = "\033[35m"
    BOLD = "\033[1m"


def _color_satiety(satiety: int, max_satiety: int) -> str:
    if satiety < 15 or satiety > max_satiety * 0.9:
        return C.RED
    if satiety < 40 or satiety > max_satiety * 0.75:
        return C.YELLOW
    return C.GREEN


def _read_last_log(world: World) -> dict | None:
    """读取本世界日志文件的最后一条记录"""
    try:
        with open(world.log_path, "r", encoding="utf-8") as f:
            lines = [ln for ln in f if ln.strip()]
        if not lines:
            return None
        return json.loads(lines[-1])
    except (FileNotFoundError, json.JSONDecodeError):
        return None


def _print_tick_line(walker: Walker, world: World) -> None:
    entry = _read_last_log(world) or {}
    tick = entry.get("tick", world.tick_count)
    satiety = walker.satiety
    feeling = entry.get("feeling") or ""
    llm_out = entry.get("llm_output") or ""
    action = entry.get("action")
    executed = entry.get("action_executed", False)

    sat_color = _color_satiety(satiety, walker.max_satiety)
    parts = [
        f"{C.DIM}[T {tick:>4}]{C.RESET}",
        f"饱食度={sat_color}{satiety:>3}{C.RESET}",
    ]
    if feeling:
        parts.append(f"感受={C.MAGENTA}\"{feeling}\"{C.RESET}")
    if llm_out:
        display = llm_out if len(llm_out) <= 60 else llm_out[:57] + "..."
        parts.append(f"思想={C.CYAN}\"{display}\"{C.RESET}")
    if action:
        tag = f"{C.GREEN}{action}{C.RESET}" if executed else f"{C.DIM}{action}(无效){C.RESET}"
        parts.append(f"行动={tag}")
    if walker.status == "死":
        parts.append(f"{C.RED}{C.BOLD}[{walker.death_cause}]{C.RESET}")
    print(" | ".join(parts))


def _build_llm(mode: str):
    if mode == "real":
        return LLMClient()
    if mode == "mock-eat":
        return FixedMockLLM("<行动>[吃]")
    if mode == "mock-pass":
        return FixedMockLLM("我先不吃。")
    if mode == "mock-alternate":
        return ScriptedMockLLM(["<行动>[吃]", "我休息一下。"])
    raise ValueError(f"未知 llm 模式: {mode}")


def main():
    parser = argparse.ArgumentParser(description="walker_sim — 数字生物模拟")
    parser.add_argument("--ticks", type=int, default=config.DEFAULT_TICKS,
                        help="跑多少回合")
    parser.add_argument("--sleep", type=float, default=config.DEFAULT_SLEEP_SECONDS,
                        help="每回合间隔秒数（0 = 最快）")
    parser.add_argument("--walker", type=str, default=config.DEFAULT_WALKER_ID,
                        help="walker 文件夹名")
    parser.add_argument("--llm", type=str, default="real",
                        choices=["real", "mock-eat", "mock-pass", "mock-alternate"],
                        help="LLM 模式：real=Anthropic API；mock-* 用于无 key 验证")
    args = parser.parse_args()

    walker = Walker(args.walker)
    llm = _build_llm(args.llm)
    world = World([walker], llm)

    print(f"{C.BOLD}=== walker_sim 启动 ==={C.RESET}")
    print(f"Walker: {walker.walker_id}")
    print(f"初始饱食度: {walker.satiety} / 最大: {walker.max_satiety}")
    print(f"计划运行: {args.ticks} 回合（LLM={args.llm}）")
    print(f"日志文件: {world.log_path}")
    print()

    for _ in range(args.ticks):
        world.run_tick()
        _print_tick_line(walker, world)

        if world.all_dead():
            print(f"\n所有 walker 已死亡，模拟结束（共 {world.tick_count} 回合）")
            break

        if args.sleep > 0:
            time.sleep(args.sleep)

    print(f"\n{C.BOLD}=== 模拟结束 ==={C.RESET}")
    for w in world.walkers:
        print(f"{w.walker_id}: 状态={w.status}, 最终饱食度={w.satiety}, 死因={w.death_cause or 'N/A'}")


if __name__ == "__main__":
    main()
