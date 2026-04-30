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

# 天气和事件状态栏高度
STATUS_BAR_HEIGHT = 50

# 棋盘位置
BOARD_X = 30
BOARD_Y = 30 + STATUS_BAR_HEIGHT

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

# ==================== 天气系统配置 ====================
class WeatherType:
    """天气类型"""
    SUNNY = "sunny"        # 晴天
    RAINY = "rainy"        # 雨天
    FOGGY = "foggy"        # 大雾
    BLIZZARD = "blizzard"  # 暴风雪

# 天气配置
WEATHER_CONFIG = {
    WeatherType.SUNNY: {
        "name": "晴天",
        "description": "风和日丽，万物复苏",
        "bg_color": (255, 248, 220),        # 暖黄色调
        "text_color": (139, 69, 19),          # 棕色
        "icon": "☀️",
        "min_duration": 2,
        "max_duration": 5,
        "effects": {
            "dice_bias": 0,        # 无骰子偏差
            "rent_multiplier": 1.0,  # 过路费无变化
            "property_cost_multiplier": 1.0,  # 购买费用无变化
            "item_fail_chance": 0,  # 道具不会失效
            "skip_turn": False,     # 不跳过回合
        }
    },
    WeatherType.RAINY: {
        "name": "雨天",
        "description": "阴雨绵绵，行动迟缓",
        "bg_color": (173, 216, 230),        # 浅蓝色
        "text_color": (0, 0, 139),            # 深蓝色
        "icon": "🌧️",
        "min_duration": 2,
        "max_duration": 4,
        "effects": {
            "dice_bias": "low",                # 骰子点数偏小
            "rent_multiplier": 1.2,            # 过路费上涨20%
            "property_cost_multiplier": 1.15,  # 购买/升级费用上涨15%
            "item_fail_chance": 0,             # 道具不会失效
            "skip_turn": False,                 # 不跳过回合
        }
    },
    WeatherType.FOGGY: {
        "name": "大雾",
        "description": "迷雾重重，视野受限",
        "bg_color": (211, 211, 211),        # 浅灰色
        "text_color": (47, 79, 79),            # 深灰色
        "icon": "🌫️",
        "min_duration": 2,
        "max_duration": 4,
        "effects": {
            "dice_bias": "random_offset",      # 随机±1格
            "rent_multiplier": 0.8,             # 过路费降低20%
            "property_cost_multiplier": 1.0,    # 购买费用无变化
            "item_fail_chance": 0.25,           # 25%道具失效概率
            "skip_turn": False,                  # 不跳过回合
        }
    },
    WeatherType.BLIZZARD: {
        "name": "暴风雪",
        "description": "风雪交加，寸步难行",
        "bg_color": (240, 248, 255),        # 灰白色
        "text_color": (25, 25, 112),           # 深蓝色
        "icon": "❄️",
        "min_duration": 1,
        "max_duration": 2,
        "effects": {
            "dice_bias": 0,
            "rent_multiplier": 1.0,
            "property_cost_multiplier": 1.0,
            "item_fail_chance": 0,
            "skip_turn": True,                   # 全员跳过一回合
        }
    }
}

# 天气触发概率（每回合结束时检查）
WEATHER_CHANGE_PROBABILITY = 0.3  # 30%概率更换天气

# 各天气初始权重（用于首次随机）
WEATHER_INITIAL_WEIGHTS = {
    WeatherType.SUNNY: 40,    # 晴天概率最高
    WeatherType.RAINY: 25,
    WeatherType.FOGGY: 25,
    WeatherType.BLIZZARD: 10,  # 暴风雪概率最低
}

# ==================== 全局事件系统配置 ====================
class EventType:
    """全局事件类型"""
    FESTIVAL = "festival"  # 节日Buff

# 节日配置
FESTIVAL_CONFIG = {
    "name": "狂欢节",
    "description": "全民狂欢，好运连连！",
    "bg_color": (255, 215, 0),      # 金色
    "text_color": (178, 34, 34),     # 火砖红
    "icon": "🎉",
    "duration": 3,                    # 持续3回合
    "effects": {
        "rent_multiplier": 2.0,       # 过路费翻倍
        "item_discount": 0.7,         # 道具7折
        "fate_card_good_chance": 0.8, # 命运卡80%是好事件
    }
}

# 事件触发概率
EVENT_TRIGGER_PROBABILITY = 0.1   # 每回合10%概率触发事件

# 不能与其他事件叠加的天气
NON_STACKABLE_WEATHERS = [WeatherType.BLIZZARD]

# ==================== 股市系统配置 ====================
class StockSector:
    """股票板块类型"""
    TECH = "tech"           # 科技板块
    FINANCE = "finance"     # 金融板块
    REAL_ESTATE = "real_estate"  # 地产板块
    CONSUMER = "consumer"    # 消费板块
    ENERGY = "energy"       # 能源板块
    HEALTH = "health"       # 医疗板块

# 股票配置
STOCKS_CONFIG = [
    {
        "id": "tech_1",
        "name": "龙腾科技",
        "sector": StockSector.TECH,
        "base_price": 1000,
        "volatility": 0.15,
        "risk_level": "high",
        "description": "高科技公司，波动大但潜力高",
        "icon": "💻",
    },
    {
        "id": "tech_2",
        "name": "云端软件",
        "sector": StockSector.TECH,
        "base_price": 1500,
        "volatility": 0.12,
        "risk_level": "high",
        "description": "云计算服务商，高成长预期",
        "icon": "☁️",
    },
    {
        "id": "finance_1",
        "name": "金龙银行",
        "sector": StockSector.FINANCE,
        "base_price": 800,
        "volatility": 0.06,
        "risk_level": "low",
        "description": "大型商业银行，稳定分红",
        "icon": "🏦",
    },
    {
        "id": "finance_2",
        "name": "平安保险",
        "sector": StockSector.FINANCE,
        "base_price": 1200,
        "volatility": 0.08,
        "risk_level": "medium",
        "description": "综合金融保险集团",
        "icon": "🛡️",
    },
    {
        "id": "real_estate_1",
        "name": "万达地产",
        "sector": StockSector.REAL_ESTATE,
        "base_price": 900,
        "volatility": 0.10,
        "risk_level": "medium",
        "description": "商业地产开发商",
        "icon": "🏢",
    },
    {
        "id": "real_estate_2",
        "name": "碧桂园",
        "sector": StockSector.REAL_ESTATE,
        "base_price": 600,
        "volatility": 0.13,
        "risk_level": "high",
        "description": "住宅地产龙头，政策敏感",
        "icon": "🏠",
    },
    {
        "id": "consumer_1",
        "name": "茅台酒业",
        "sector": StockSector.CONSUMER,
        "base_price": 2500,
        "volatility": 0.07,
        "risk_level": "low",
        "description": "高端白酒龙头，价值投资首选",
        "icon": "🍶",
    },
    {
        "id": "consumer_2",
        "name": "淘宝电商",
        "sector": StockSector.CONSUMER,
        "base_price": 1800,
        "volatility": 0.11,
        "risk_level": "medium",
        "description": "电子商务平台，促销季波动大",
        "icon": "🛒",
    },
    {
        "id": "energy_1",
        "name": "中石油",
        "sector": StockSector.ENERGY,
        "base_price": 500,
        "volatility": 0.09,
        "risk_level": "medium",
        "description": "石油天然气巨头，国际油价影响",
        "icon": "⛽",
    },
    {
        "id": "energy_2",
        "name": "宁德时代",
        "sector": StockSector.ENERGY,
        "base_price": 2000,
        "volatility": 0.14,
        "risk_level": "high",
        "description": "新能源电池龙头，技术革新快",
        "icon": "🔋",
    },
    {
        "id": "health_1",
        "name": "恒瑞医药",
        "sector": StockSector.HEALTH,
        "base_price": 1600,
        "volatility": 0.10,
        "risk_level": "medium",
        "description": "创新药研发企业",
        "icon": "💊",
    },
    {
        "id": "health_2",
        "name": "迈瑞医疗",
        "sector": StockSector.HEALTH,
        "base_price": 1400,
        "volatility": 0.08,
        "risk_level": "low",
        "description": "医疗器械龙头，需求稳定",
        "icon": "🏥",
    },
]

# 股票价格波动范围
STOCK_MIN_PRICE_RATIO = 0.1    # 最低价格为基准价的10%
STOCK_MAX_PRICE_RATIO = 5.0    # 最高价格为基准价的5倍

# 每回合涨跌概率
STOCK_UP_CHANCE = 0.45          # 上涨概率
STOCK_DOWN_CHANCE = 0.40        # 下跌概率
STOCK_FLAT_CHANCE = 0.15        # 横盘概率

# 涨跌幅度范围（基于波动率）
STOCK_CHANGE_MIN = 0.5          # 最小变化倍数（基于波动率）
STOCK_CHANGE_MAX = 1.5          # 最大变化倍数（基于波动率）

# 特殊事件影响
STOCK_CRASH_RATIO = 0.30        # 崩盘时下跌30%
STOCK_SURGE_RATIO = 0.25        # 利好时上涨25%

# 板块颜色配置
STOCK_SECTOR_COLORS = {
    StockSector.TECH: (100, 149, 237),       # 蓝色
    StockSector.FINANCE: (255, 215, 0),       # 金色
    StockSector.REAL_ESTATE: (139, 69, 19),   # 棕色
    StockSector.CONSUMER: (255, 182, 193),    # 粉色
    StockSector.ENERGY: (255, 140, 0),        # 橙色
    StockSector.HEALTH: (50, 205, 50),        # 绿色
}

# 风险等级颜色
STOCK_RISK_COLORS = {
    "low": GREEN,
    "medium": ORANGE,
    "high": RED,
}

# 存款利息发放间隔回合数
DEPOSIT_INTEREST_INTERVAL = 3    # 每3回合发放一次利息
