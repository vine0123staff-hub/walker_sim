"""
walker_sim 配置文件
所有可调常量集中在此，方便实验时改参数
"""

# ============ LLM 配置 ============
LLM_MODEL = "claude-haiku-4-5-20251001"
LLM_MAX_TOKENS = 80
LLM_TEMPERATURE = 0.9

# ============ 世界配置 ============
WORLD_X_RANGE = (0, 0)
WORLD_Y_RANGE = (0, 0)

# 资源点初始配置
RESOURCE_POINTS = [
    {
        "id": 1,
        "coord": (0, 0),
        "abundance": 10000,
        "type": "food1",
    }
]

# ============ Walker 身体配置 ============
INITIAL_SATIETY = 100        # 初始饱食度
MAX_SATIETY = 200            # 最大饱食度（达到即撑死）
METABOLISM_RATE = 1          # 每回合被动消耗
EAT_GAIN = 3                 # 一次进食增加的饱食度
EAT_COST = 1                 # 一次进食消耗的资源点丰度

# ============ 感受阈值 ============
# 饥饿三档（饱食度低于阈值则触发）
HUNGER_THRESHOLDS = [
    (15, "我快要饿死了"),
    (40, "我很饿"),
    (70, "我有点饿"),
]

# 撑饱三档（饱食度高于 MAX_SATIETY × 比例则触发）
FULLNESS_THRESHOLDS = [
    (0.9, "我快要撑死了"),
    (0.75, "我难受了"),
    (0.5, "我吃饱了"),
]

# ============ 文档上限 ============
COLLECTIVE_UNCONSCIOUS_MAX_LINES = 20
MEMORY_MAX_LINES = 40
THOUGHT_MAX_LINES = 40
LINE_MAX_CHARS = 100

# 记忆中前 N 行为核心锁定，不可删除
MEMORY_CORE_LOCKED_LINES = 2

# 思想中保留给行动标签的字符预算
THOUGHT_TEXT_BUDGET_CHARS = 90  # 100 - 行动标签预留

# ============ 行动配置 ============
# 严格匹配的行动标签正则
ACTION_PATTERN = r"<行动>\[([^\]]+)\]"

# 支持的行动列表
VALID_ACTIONS = ["吃"]

# ============ 文件路径 ============
DATA_DIR = "data"
LOGS_DIR = "logs"
DEFAULT_WALKER_ID = "walker0.0.0.1"

COLLECTIVE_UNCONSCIOUS_FILENAME = "collective_unconscious.txt"
MEMORY_FILENAME = "memory.txt"
THOUGHT_FILENAME = "thought.txt"

# ============ 运行配置 ============
DEFAULT_TICKS = 200
DEFAULT_SLEEP_SECONDS = 1.0
