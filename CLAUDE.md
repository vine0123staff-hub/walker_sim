# Claude Code 工作指令

## 当前项目状态

这是 `walker_sim` 项目的 Phase 0 骨架。完整设计请先读 `README.md`。

骨架已就绪，但**核心方法都标记了 TODO，等待实现**。

## 你的任务

按以下顺序填充实现，每完成一步**先跑一下测试**再进入下一步：

### Step 1: 填充 `walker.py` 的核心方法

需要实现的方法（按依赖顺序）：

1. **`_process_thought_line(line)`** —— 字符限制处理
   - 用 `config.ACTION_PATTERN` 提取第一个行动标签
   - 移除所有行动标签后，剩余文字截断到 `config.THOUGHT_TEXT_BUDGET_CHARS`（90）
   - 把行动标签拼回到截断文字末尾
   - 处理 None 输入（应返回空字符串或抛错，自行选择）
   - 写单元测试覆盖：纯思想 / 思想+行动 / 超长思想+行动 / 多个行动标签（只保留第一个）

2. **`prepend_thought(line)`** —— 思想 FIFO 写入
   - 处理输入（先 strip，处理换行符——line 中若含 `\n` 只取第一行非空内容）
   - 调用 `_process_thought_line`
   - 读取现有思想 → splitlines → 新行 insert(0, ...) → 截断到 `THOUGHT_MAX_LINES` → 写回
   - 注意：空文件场景 + 文件末尾换行符处理

3. **`prepend_thought_if_not_duplicate(line)`** —— 感受去重写入
   - 比较思想第 1 行是否与 line 完全相同
   - 完全相同则跳过，返回 False
   - 否则调用 `prepend_thought(line)`，返回 True

4. **`parse_action(llm_output)`** —— 行动解析
   - 用 `config.ACTION_PATTERN` findall
   - 取第一个匹配
   - 如果匹配值不在 `config.VALID_ACTIONS`，返回 None
   - 否则返回行动名

5. **`compute_feeling()`** —— 感受计算
   - 先按 `HUNGER_THRESHOLDS` 顺序判断（已经是从最危险到最轻）
   - 再按 `FULLNESS_THRESHOLDS` 顺序判断
   - 注意：`FULLNESS_THRESHOLDS` 的阈值是比例，需要乘以 `max_satiety`
   - 命中即返回，未命中返回 None

### Step 2: 填充 `llm_client.py`

实现 `call(system, user)`：
- 安装 `anthropic` 包（`pip install anthropic --break-system-packages`）
- 用 `config` 中的模型、temperature、max_tokens
- 返回 `response.content[0].text.strip()`
- 加 try/except 处理 API 错误，失败时返回某个占位字符串如 `"（思想之流暂时中断）"`，避免 walker 直接挂掉

### Step 3: 填充 `world.py` 的 `run_tick` 中的 TODO 段

按 README 的 5 阶段流程实现：
- 感受阶段
- 思考阶段
- 行动阶段
- 完善日志记录

### Step 4: 填充 `main.py` 的实时显示

每个 tick 结束后打印一行简洁状态：
```
[T 042] 饱食度=65 感受="我有点饿" | 思想="好饿啊，得吃点东西<行动>[吃]" | 行动=吃
```

可以考虑用颜色（colorama 或 ANSI 转义）区分饥饿/进食/死亡。

### Step 5: 写测试

至少覆盖：
- `_process_thought_line` 的各种边界
- `parse_action` 的各种边界
- `compute_feeling` 在各饱食度区间的输出
- `prepend_thought` 不会越界
- 记忆的核心锁定逻辑（如果你实现了 memory 写入接口）

### Step 6: 先无 LLM 跑一次

写一个 `mock_llm.py`，返回简单的固定输出（比如永远返回 `"<行动>[吃]"`），先验证整个回合流程能跑通、日志能正确生成、文档能正确更新。

确认无误后再接真 LLM。

### Step 7: 真 LLM 跑短测

跑 10 个 tick，确认：
- 思想.md 在正确增长
- 行动标签能被正确解析
- 日志完整

再跑 100 个 tick 看长期行为。

## 重要原则

1. **严格遵守 README 的规则**，特别是回合的固定顺序
2. **不要扩大范围**——这是 Phase 0，不要加任何 README 里没写的功能
3. **日志要尽可能完整**——后续分析全靠它
4. **失败要优雅**——LLM 调用失败不能让 walker 直接崩溃
5. **保留所有设计决策的痕迹**——比如为什么吃 +3 不是 +1，README 里说明了，不要改

## 已知坑

- 思想文件末尾换行符：写入时要保证文件以 `\n` 结尾，避免读取时最后一行格式异常
- 文件 I/O：每个 tick 都读写 3 个文件，性能不是问题但要注意原子性（先写临时文件再 rename 更安全，但 Phase 0 可不做）
- Anthropic API 限流：跑长实验时可能遇到，加指数退避重试
- 思想第 1 行的"相同感受去重"：要确保比较时去除空白字符

## 跑通后的下一步

写一个 `analyze.py`，从 `logs/*.jsonl` 读取数据，输出：
- 存活回合数
- 死因分布
- 每 10 tick 的饱食度均值曲线
- LLM 输出中带行动标签的比例
- 饥饿感受出现后多少 tick 内出现进食行动（响应延迟）

这些是 Phase 1 之前需要的基础观察工具。
