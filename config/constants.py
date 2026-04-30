import pygame

# ==================== 游戏基础配置 ====================
SCREEN_WIDTH = 1400
SCREEN_HEIGHT = 900
FPS = 60
GAME_TITLE = "大富翁 - 中国城市版"

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
DARK_GRAY = (64, 64, 64)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)
CYAN = (0, 255, 255)
ORANGE = (255, 165, 0)
PINK = (255, 192, 203)
BROWN = (139, 69, 19)
GOLD = (255, 215, 0)

# 玩家颜色配置
PLAYER_COLORS = [
    (255, 100, 100),    # 红色玩家
    (100, 255, 100),    # 绿色玩家
    (100, 100, 255),    # 蓝色玩家
    (255, 255, 100),    # 黄色玩家
]

PLAYER_NAMES = ["玩家1", "玩家2", "玩家3", "玩家4"]

# ==================== 棋盘配置 ====================
# 棋盘尺寸（增大版）
BOARD_OUTER_WIDTH = 850
BOARD_OUTER_HEIGHT = 850
BOARD_CORNER_SIZE = 100
BOARD_SIDE_WIDTH = (BOARD_OUTER_WIDTH - 2 * BOARD_CORNER_SIZE) // 9
BOARD_SIDE_HEIGHT = (BOARD_OUTER_HEIGHT - 2 * BOARD_CORNER_SIZE) // 9

# 棋盘位置
BOARD_X = 30
BOARD_Y = 30

# 建筑等级对应的显示图标
BUILDING_LEVELS = {
    0: "空地",
    1: "小屋",
    2: "楼房",
    3: "大厦",
    4: "豪华酒店"
}

BUILDING_SYMBOLS = {
    0: "",
    1: "▲",
    2: "▲▲",
    3: "▲▲▲",
    4: "★"
}

# ==================== 地块类型定义 ====================
class PropertyType:
    START = "start"          # 起点
    PROPERTY = "property"    # 普通地产
    CHANCE = "chance"        # 机会卡
    FATE = "fate"            # 命运卡
    TAX = "tax"              # 税务
    JAIL = "jail"            # 监狱
    FREE_PARKING = "free_parking"  # 免费休息
    GO_TO_JAIL = "go_to_jail"      # 去监狱
    WELFARE = "welfare"      # 福利广场
    RANDOM_EVENT = "random"  # 随机事件

# ==================== 经济系统配置 ====================
# 初始资金
STARTING_CASH = 15000
STARTING_BANK = 0

# 起点奖励
PASS_START_REWARD = 2000    # 路过起点
STAY_START_REWARD = 5000    # 停留起点

# 银行利率
BANK_INTEREST_RATE = 0.01    # 1% 每回合
MAX_LOAN_AMOUNT = 50000      # 最高贷款额度
LOAN_INTEREST_RATE = 0.15    # 贷款利息 15%

# 税收配置
BASE_TAX_RATE = 0.05         # 基础税率 5%
LUXURY_TAX_THRESHOLD = 100000  # 豪宅税起征点
LUXURY_TAX_RATE = 0.10       # 豪宅税率 10%
ASSET_TAX_THRESHOLD = 500000  # 资产税起征点
ASSET_TAX_RATE = 0.03        # 资产税率 3%

# 地产升级费用系数
BUILDING_COST_MULTIPLIER = {
    1: 1.0,    # 小屋 = 地价
    2: 1.5,    # 楼房 = 1.5倍地价
    3: 2.0,    # 大厦 = 2倍地价
    4: 3.0     # 豪华酒店 = 3倍地价
}

# 过路费倍数
RENT_MULTIPLIER = {
    0: 0.1,    # 空地 10% 地价
    1: 0.2,    # 小屋 20%
    2: 0.4,    # 楼房 40%
    3: 0.8,    # 大厦 80%
    4: 1.5     # 豪华酒店 150%
}

# 同街区垄断加成
MONOPOLY_RENT_MULTIPLIER = 2.0  # 垄断后过路费翻倍

# ==================== 监狱系统配置 ====================
JAIL_BAIL_COST = 5000         # 保释金
JAIL_MAX_TURNS = 3             # 最多入狱3回合

# ==================== 道具系统配置 ====================
class ItemType:
    GET_OUT_OF_JAIL = "get_out_of_jail"      # 免罪卡
    REMOTE_DICE = "remote_dice"               # 遥控骰子
    ROADBLOCK = "roadblock"                   # 路障
    SHIELD = "shield"                         # 护盾卡
    DOUBLE_RENT = "double_rent"               # 双倍收费卡

# 道具价格
ITEM_PRICES = {
    ItemType.GET_OUT_OF_JAIL: 3000,
    ItemType.REMOTE_DICE: 2000,
    ItemType.ROADBLOCK: 2500,
    ItemType.SHIELD: 4000,
    ItemType.DOUBLE_RENT: 3500
}

# 道具名称
ITEM_NAMES = {
    ItemType.GET_OUT_OF_JAIL: "免罪卡",
    ItemType.REMOTE_DICE: "遥控骰子",
    ItemType.ROADBLOCK: "路障",
    ItemType.SHIELD: "护盾卡",
    ItemType.DOUBLE_RENT: "双倍收费卡"
}

# 道具描述
ITEM_DESCRIPTIONS = {
    ItemType.GET_OUT_OF_JAIL: "使用后可立即出狱",
    ItemType.REMOTE_DICE: "可指定下次掷骰子的点数",
    ItemType.ROADBLOCK: "可阻止一名玩家移动",
    ItemType.SHIELD: "可抵挡一次罚款或收费",
    ItemType.DOUBLE_RENT: "下次收取过路费翻倍"
}

# ==================== AI难度配置 ====================
class AIDifficulty:
    EASY = "easy"      # 简单难度
    HARD = "hard"      # 困难难度

# AI决策参数
AI_EASY_BUY_CHANCE = 0.5      # 简单AI买地概率
AI_HARD_BUY_CHANCE = 0.9      # 困难AI买地概率
AI_EASY_UPGRADE_CHANCE = 0.3  # 简单AI升级概率
AI_HARD_UPGRADE_CHANCE = 0.7  # 困难AI升级概率

# ==================== 动画配置 ====================
PLAYER_MOVE_SPEED = 5          # 玩家移动速度（像素/帧）
ANIMATION_DURATION = 30        # 动画持续帧数
FLOAT_TEXT_SPEED = 2           # 浮动文字速度

# ==================== 存档配置 ====================
SAVE_FILE_NAME = "monopoly_save.json"
SAVE_DIR = "saves"

# ==================== 字体配置 ====================
FONT_SMALL = 16
FONT_MEDIUM = 20
FONT_LARGE = 28
FONT_TITLE = 36
