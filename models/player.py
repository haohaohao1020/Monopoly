from typing import List, Dict, Any, Optional, Tuple
from enum import Enum

from config.constants import *
from config.board_data import BOARD_DATA, get_district_properties


class PlayerType(Enum):
    """玩家类型枚举"""
    HUMAN = "human"          # 真人玩家
    AI_EASY = "ai_easy"      # 简单AI
    AI_HARD = "ai_hard"      # 困难AI


class Player:
    """
    玩家类：管理玩家的所有数据和状态
    包含：现金、银行存款、地产、道具、位置、状态等
    """
    
    def __init__(self, player_id: int, name: str, color: Tuple[int, int, int], 
                 player_type: PlayerType = PlayerType.HUMAN):
        """
        初始化玩家
        :param player_id: 玩家ID（0-3）
        :param name: 玩家名称
        :param color: 玩家颜色（用于棋子）
        :param player_type: 玩家类型（真人或AI）
        """
        # 基本信息
        self.player_id = player_id
        self.name = name
        self.color = color
        self.player_type = player_type
        
        # 经济数据
        self.cash = STARTING_CASH        # 现金
        self.bank_deposit = STARTING_BANK  # 银行存款
        self.loan_amount = 0              # 贷款金额
        self.loan_turns_left = 0          # 剩余还款回合
        
        # 位置数据
        self.position = 0                 # 当前位置（棋盘格子索引）
        self.target_position = 0          # 目标位置（用于移动动画）
        self.visual_x = 0                 # 视觉X坐标（用于动画）
        self.visual_y = 0                 # 视觉Y坐标（用于动画）
        self.is_moving = False            # 是否正在移动
        
        # 状态数据
        self.is_bankrupt = False          # 是否破产
        self.is_in_jail = False           # 是否在监狱
        self.jail_turns_left = 0          # 剩余入狱回合
        self.has_shield = False           # 是否有护盾
        
        # 回合数据
        self.is_current_turn = False      # 是否当前回合
        self.double_dice_count = 0        # 连续双倍骰子次数
        self.has_rolled = False           # 本回合是否已掷骰子
        self.extra_turn = False           # 是否有额外回合
        
        # 道具背包
        self.items = {
            ItemType.GET_OUT_OF_JAIL: 0,
            ItemType.REMOTE_DICE: 0,
            ItemType.ROADBLOCK: 0,
            ItemType.SHIELD: 0,
            ItemType.DOUBLE_RENT: 0,
        }
        
        # 持有的地产（key: 地块id, value: 建筑等级）
        self.properties: Dict[int, int] = {}
        
        # 抵押的地产（key: 地块id, value: 抵押金额）
        self.mortgaged_properties: Dict[int, int] = {}
        
        # 股票持仓
        self.stocks: Dict[str, Dict[str, Any]] = {}  # {stock_id: {"quantity": int, "avg_cost_price": int}}
        
        # 利息计数器（用于固定间隔发放存款利息）
        self.deposit_interest_counter: int = 0
        
        # 统计数据
        self.total_rent_collected = 0    # 累计收取的过路费
        self.total_rent_paid = 0          # 累计支付的过路费
        self.total_properties_bought = 0  # 购买的地产数量
        self.turns_played = 0             # 已玩回合数
    
    # ==================== 经济操作 ====================
    
    def add_cash(self, amount: int) -> None:
        """
        增加现金
        :param amount: 金额
        """
        if amount > 0:
            self.cash += amount
    
    def subtract_cash(self, amount: int) -> bool:
        """
        减少现金
        :param amount: 金额
        :return: 是否成功（现金是否足够）
        """
        if amount <= 0:
            return True
        
        if self.cash >= amount:
            self.cash -= amount
            return True
        return False
    
    def deposit_to_bank(self, amount: int) -> bool:
        """
        存款到银行
        :param amount: 存款金额
        :return: 是否成功
        """
        if amount <= 0 or self.cash < amount:
            return False
        
        self.cash -= amount
        self.bank_deposit += amount
        return True
    
    def withdraw_from_bank(self, amount: int) -> bool:
        """
        从银行取款
        :param amount: 取款金额
        :return: 是否成功
        """
        if amount <= 0 or self.bank_deposit < amount:
            return False
        
        self.bank_deposit -= amount
        self.cash += amount
        return True
    
    def get_total_assets(self) -> int:
        """
        计算总资产
        :return: 总资产（现金 + 存款 + 地产价值 + 道具价值）
        """
        total = self.cash + self.bank_deposit - self.loan_amount
        
        # 计算地产价值
        for prop_id, building_level in self.properties.items():
            property_data = BOARD_DATA[prop_id]
            base_price = property_data.get("price", 0)
            
            # 计算建筑价值
            building_value = 0
            for level in range(1, building_level + 1):
                building_value += int(base_price * BUILDING_COST_MULTIPLIER[level])
            
            total += base_price + building_value
        
        # 计算抵押地产价值（减半）
        for prop_id, mortgage_amount in self.mortgaged_properties.items():
            property_data = BOARD_DATA[prop_id]
            base_price = property_data.get("price", 0)
            total += int(base_price * 0.5)
        
        # 计算道具价值
        for item_type, count in self.items.items():
            total += ITEM_PRICES[item_type] * count
        
        return max(0, total)
    
    def can_afford(self, amount: int) -> bool:
        """
        检查是否能负担指定金额（包含现金和银行存款）
        :param amount: 金额
        :return: 是否能负担
        """
        return (self.cash + self.bank_deposit) >= amount
    
    # ==================== 位置操作 ====================
    
    def move_to(self, position: int, pass_start: bool = True) -> Tuple[bool, bool]:
        """
        移动到指定位置
        :param position: 目标位置（0-39）
        :param pass_start: 是否计算路过起点
        :return: (是否路过起点, 是否越过起点但反向移动)
        """
        old_position = self.position
        new_position = position % 40
        
        # 检查是否路过起点（正向移动）
        passed_start = False
        if pass_start and new_position < old_position:
            passed_start = True
        
        self.position = new_position
        self.target_position = new_position
        
        return (passed_start, False)
    
    def move_forward(self, steps: int) -> Tuple[bool, int]:
        """
        向前移动指定步数
        :param steps: 步数
        :return: (是否路过起点, 新位置)
        """
        old_position = self.position
        new_position = (old_position + steps) % 40
        
        passed_start = new_position < old_position
        
        self.position = new_position
        self.target_position = new_position
        
        return (passed_start, new_position)
    
    def move_backward(self, steps: int) -> int:
        """
        向后移动指定步数
        :param steps: 步数
        :return: 新位置
        """
        self.position = (self.position - steps) % 40
        self.target_position = self.position
        return self.position
    
    # ==================== 地产操作 ====================
    
    def buy_property(self, property_id: int, price: Optional[int] = None) -> bool:
        """
        购买地产
        :param property_id: 地块ID
        :param price: 购买价格（可选，如果未提供则使用默认价格）
        :return: 是否购买成功
        """
        property_data = BOARD_DATA[property_id]
        
        # 如果没有传入价格，使用默认价格
        if price is None:
            price = property_data.get("price", 0)
        
        if price <= 0:
            return False
        
        if not self.subtract_cash(price):
            # 现金不足，尝试从银行取款
            needed = price - self.cash
            if self.bank_deposit >= needed:
                self.withdraw_from_bank(needed)
                if self.subtract_cash(price):
                    self.properties[property_id] = 0
                    self.total_properties_bought += 1
                    return True
            return False
        
        self.properties[property_id] = 0
        self.total_properties_bought += 1
        return True
    
    def upgrade_property(self, property_id: int, upgrade_cost: Optional[int] = None) -> bool:
        """
        升级地产建筑
        :param property_id: 地块ID
        :param upgrade_cost: 升级费用（可选，如果未提供则使用默认计算）
        :return: 是否升级成功
        """
        if property_id not in self.properties:
            return False
        
        current_level = self.properties[property_id]
        if current_level >= 4:
            return False  # 已达最高等级
        
        property_data = BOARD_DATA[property_id]
        
        # 如果没有传入升级费用，使用默认计算
        if upgrade_cost is None:
            base_price = property_data.get("price", 0)
            upgrade_cost = int(base_price * BUILDING_COST_MULTIPLIER[current_level + 1])
        
        if not self.subtract_cash(upgrade_cost):
            # 尝试从银行取款
            needed = upgrade_cost - self.cash
            if self.bank_deposit >= needed:
                self.withdraw_from_bank(needed)
                if self.subtract_cash(upgrade_cost):
                    self.properties[property_id] = current_level + 1
                    return True
            return False
        
        self.properties[property_id] = current_level + 1
        return True
    
    def mortgage_property(self, property_id: int) -> bool:
        """
        抵押地产
        :param property_id: 地块ID
        :return: 是否抵押成功
        """
        if property_id not in self.properties:
            return False
        
        property_data = BOARD_DATA[property_id]
        base_price = property_data.get("price", 0)
        mortgage_amount = int(base_price * 0.5)
        
        # 必须先出售建筑
        current_level = self.properties[property_id]
        if current_level > 0:
            # 退还一半建筑费用
            refund = 0
            for level in range(1, current_level + 1):
                refund += int(base_price * BUILDING_COST_MULTIPLIER[level] * 0.5)
            self.add_cash(refund)
            self.properties[property_id] = 0
        
        # 移除自有地产，加入抵押列表
        del self.properties[property_id]
        self.mortgaged_properties[property_id] = mortgage_amount
        self.add_cash(mortgage_amount)
        
        return True
    
    def redeem_property(self, property_id: int) -> bool:
        """
        赎回抵押的地产
        :param property_id: 地块ID
        :return: 是否赎回成功
        """
        if property_id not in self.mortgaged_properties:
            return False
        
        mortgage_amount = self.mortgaged_properties[property_id]
        # 赎回需要支付抵押金额 + 10% 利息
        redeem_cost = int(mortgage_amount * 1.1)
        
        if not self.subtract_cash(redeem_cost):
            # 尝试从银行取款
            needed = redeem_cost - self.cash
            if self.bank_deposit >= needed:
                self.withdraw_from_bank(needed)
                if not self.subtract_cash(redeem_cost):
                    return False
            else:
                return False
        
        del self.mortgaged_properties[property_id]
        self.properties[property_id] = 0
        
        return True
    
    def sell_property(self, property_id: int) -> bool:
        """
        出售地产（变卖）
        :param property_id: 地块ID
        :return: 是否出售成功
        """
        if property_id not in self.properties:
            return False
        
        property_data = BOARD_DATA[property_id]
        base_price = property_data.get("price", 0)
        current_level = self.properties[property_id]
        
        # 计算出售价格（半价）
        sell_price = int(base_price * 0.5)
        
        # 退还建筑费用（半价）
        if current_level > 0:
            for level in range(1, current_level + 1):
                sell_price += int(base_price * BUILDING_COST_MULTIPLIER[level] * 0.5)
        
        self.add_cash(sell_price)
        del self.properties[property_id]
        
        return True
    
    def owns_entire_district(self, district: str) -> bool:
        """
        检查是否拥有整个街区的所有地产
        :param district: 街区名称
        :return: 是否垄断
        """
        district_properties = get_district_properties(district)
        
        for prop in district_properties:
            prop_id = prop["id"]
            if prop_id not in self.properties and prop_id not in self.mortgaged_properties:
                return False
        
        return True
    
    def get_district_properties(self, district: str) -> List[int]:
        """
        获取玩家在指定街区拥有的所有地产
        :param district: 街区名称
        :return: 地产ID列表
        """
        result = []
        district_properties = get_district_properties(district)
        
        for prop in district_properties:
            prop_id = prop["id"]
            if prop_id in self.properties:
                result.append(prop_id)
        
        return result
    
    # ==================== 道具操作 ====================
    
    def add_item(self, item_type: str, count: int = 1) -> None:
        """
        添加道具
        :param item_type: 道具类型
        :param count: 数量
        """
        if item_type in self.items:
            self.items[item_type] += count
    
    def remove_item(self, item_type: str) -> bool:
        """
        使用道具（减少1个）
        :param item_type: 道具类型
        :return: 是否成功
        """
        if item_type in self.items and self.items[item_type] > 0:
            self.items[item_type] -= 1
            return True
        return False
    
    def has_item(self, item_type: str) -> bool:
        """
        检查是否拥有某种道具
        :param item_type: 道具类型
        :return: 是否拥有
        """
        return self.items.get(item_type, 0) > 0
    
    def get_item_count(self, item_type: str) -> int:
        """
        获取道具数量
        :param item_type: 道具类型
        :return: 数量
        """
        return self.items.get(item_type, 0)
    
    # ==================== 监狱操作 ====================
    
    def go_to_jail(self) -> None:
        """进入监狱"""
        self.is_in_jail = True
        self.jail_turns_left = JAIL_MAX_TURNS
        self.position = 9  # 监狱位置
        self.double_dice_count = 0  # 重置双倍骰子计数
    
    def try_leave_jail(self, use_bail: bool = False, use_card: bool = False, 
                        rolled_double: bool = False) -> bool:
        """
        尝试出狱
        :param use_bail: 是否使用保释金
        :param use_card: 是否使用免罪卡
        :param rolled_double: 是否摇出双倍
        :return: 是否成功出狱
        """
        if not self.is_in_jail:
            return True
        
        # 使用免罪卡
        if use_card and self.has_item(ItemType.GET_OUT_OF_JAIL):
            self.remove_item(ItemType.GET_OUT_OF_JAIL)
            self.is_in_jail = False
            self.jail_turns_left = 0
            return True
        
        # 缴纳保释金
        if use_bail and self.cash >= JAIL_BAIL_COST:
            self.subtract_cash(JAIL_BAIL_COST)
            self.is_in_jail = False
            self.jail_turns_left = 0
            return True
        
        # 摇出双倍
        if rolled_double:
            self.is_in_jail = False
            self.jail_turns_left = 0
            return True
        
        # 回合数到了自动出狱
        self.jail_turns_left -= 1
        if self.jail_turns_left <= 0:
            self.is_in_jail = False
            if self.cash >= JAIL_BAIL_COST:
                self.subtract_cash(JAIL_BAIL_COST)
            else:
                # 强制变卖资产
                pass
            return True
        
        return False
    
    # ==================== 破产操作 ====================
    
    def declare_bankruptcy(self) -> None:
        """宣告破产"""
        self.is_bankrupt = True
        self.is_current_turn = False
        
        # 清空所有资产（在游戏逻辑中处理分配）
    
    # ==================== 回合操作 ====================
    
    def start_turn(self) -> None:
        """开始新回合"""
        self.is_current_turn = True
        self.has_rolled = False
        self.turns_played += 1
    
    def end_turn(self) -> None:
        """结束回合"""
        self.is_current_turn = False
        self.double_dice_count = 0
        self.extra_turn = False
        self.has_shield = False
    
    # ==================== 辅助方法 ====================
    
    def is_ai(self) -> bool:
        """
        检查是否是AI玩家
        :return: 是否为AI
        """
        return self.player_type != PlayerType.HUMAN
    
    def get_status_summary(self) -> Dict[str, Any]:
        """
        获取玩家状态摘要（用于UI显示）
        :return: 状态字典
        """
        return {
            "id": self.player_id,
            "name": self.name,
            "color": self.color,
            "cash": self.cash,
            "bank": self.bank_deposit,
            "loan": self.loan_amount,
            "position": self.position,
            "is_bankrupt": self.is_bankrupt,
            "is_in_jail": self.is_in_jail,
            "jail_turns": self.jail_turns_left,
            "properties_count": len(self.properties),
            "mortgaged_count": len(self.mortgaged_properties),
            "stocks_count": len(self.stocks),
            "total_assets": self.get_total_assets(),
            "is_current_turn": self.is_current_turn,
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """
        序列化为字典（用于存档）
        :return: 字典表示
        """
        return {
            "player_id": self.player_id,
            "name": self.name,
            "color": list(self.color),
            "player_type": self.player_type.value,
            "cash": self.cash,
            "bank_deposit": self.bank_deposit,
            "loan_amount": self.loan_amount,
            "loan_turns_left": self.loan_turns_left,
            "position": self.position,
            "is_bankrupt": self.is_bankrupt,
            "is_in_jail": self.is_in_jail,
            "jail_turns_left": self.jail_turns_left,
            "has_shield": self.has_shield,
            "is_current_turn": self.is_current_turn,
            "double_dice_count": self.double_dice_count,
            "has_rolled": self.has_rolled,
            "extra_turn": self.extra_turn,
            "items": self.items.copy(),
            "properties": self.properties.copy(),
            "mortgaged_properties": self.mortgaged_properties.copy(),
            "stocks": self.stocks.copy(),
            "deposit_interest_counter": self.deposit_interest_counter,
            "total_rent_collected": self.total_rent_collected,
            "total_rent_paid": self.total_rent_paid,
            "total_properties_bought": self.total_properties_bought,
            "turns_played": self.turns_played,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Player':
        """
        从字典反序列化（用于读档）
        :param data: 字典数据
        :return: Player实例
        """
        player = cls(
            player_id=data["player_id"],
            name=data["name"],
            color=tuple(data["color"]),
            player_type=PlayerType(data["player_type"])
        )
        
        # 恢复所有数据
        player.cash = data["cash"]
        player.bank_deposit = data["bank_deposit"]
        player.loan_amount = data["loan_amount"]
        player.loan_turns_left = data["loan_turns_left"]
        player.position = data["position"]
        player.is_bankrupt = data["is_bankrupt"]
        player.is_in_jail = data["is_in_jail"]
        player.jail_turns_left = data["jail_turns_left"]
        player.has_shield = data["has_shield"]
        player.is_current_turn = data["is_current_turn"]
        player.double_dice_count = data["double_dice_count"]
        player.has_rolled = data["has_rolled"]
        player.extra_turn = data["extra_turn"]
        player.items = data["items"]
        
        # JSON会把整数键转换为字符串，需要转换回来
        player.properties = {}
        for key, value in data.get("properties", {}).items():
            try:
                int_key = int(key)
                player.properties[int_key] = value
            except (ValueError, TypeError):
                if isinstance(key, int):
                    player.properties[key] = value
        
        player.mortgaged_properties = {}
        for key, value in data.get("mortgaged_properties", {}).items():
            try:
                int_key = int(key)
                player.mortgaged_properties[int_key] = value
            except (ValueError, TypeError):
                if isinstance(key, int):
                    player.mortgaged_properties[key] = value
        
        player.total_rent_collected = data["total_rent_collected"]
        player.total_rent_paid = data["total_rent_paid"]
        player.total_properties_bought = data["total_properties_bought"]
        player.turns_played = data["turns_played"]
        
        if "stocks" in data:
            player.stocks = data["stocks"].copy()
        else:
            player.stocks = {}
        
        if "deposit_interest_counter" in data:
            player.deposit_interest_counter = data["deposit_interest_counter"]
        else:
            player.deposit_interest_counter = 0
        
        return player
