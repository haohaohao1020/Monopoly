import random
from typing import List, Dict, Any, Optional, Tuple
from enum import Enum

from config.constants import *
from config.board_data import BOARD_DATA
from models.player import Player, PlayerType


class TradeStatus(Enum):
    """交易状态枚举"""
    PENDING = "pending"          # 等待对方回应
    ACCEPTED = "accepted"        # 已接受
    REJECTED = "rejected"        # 已拒绝
    COUNTER = "counter"          # 有还价
    CANCELLED = "cancelled"      # 已取消


class TradeType(Enum):
    """交易类型枚举"""
    PROPERTY = "property"        # 地产交易
    GOLD = "gold"                # 金币转账
    ITEM = "item"                # 道具交易
    MIXED = "mixed"              # 混合交易


class TradeOffer:
    """
    交易报价类：表示一个完整的交易提议
    """
    
    def __init__(self, initiator_id: int, target_id: int):
        """
        初始化交易报价
        :param initiator_id: 发起者玩家ID
        :param target_id: 目标玩家ID
        """
        self.initiator_id = initiator_id
        self.target_id = target_id
        
        # 发起者给出的物品
        self.offer_properties: List[int] = []      # 地产ID列表
        self.offer_gold: int = 0                    # 金币数量
        self.offer_items: Dict[str, int] = {}      # 道具类型->数量
        
        # 发起者想要的物品
        self.request_properties: List[int] = []    # 地产ID列表
        self.request_gold: int = 0                  # 金币数量
        self.request_items: Dict[str, int] = {}    # 道具类型->数量
        
        # 交易状态
        self.status = TradeStatus.PENDING
        self.counter_offer: Optional['TradeOffer'] = None
        
        # 交易消息
        self.message: str = ""
    
    def get_trade_type(self) -> TradeType:
        """
        获取交易类型
        :return: 交易类型
        """
        has_property = len(self.offer_properties) > 0 or len(self.request_properties) > 0
        has_gold = self.offer_gold > 0 or self.request_gold > 0
        has_item = len(self.offer_items) > 0 or len(self.request_items) > 0
        
        count = sum([has_property, has_gold, has_item])
        
        if count > 1:
            return TradeType.MIXED
        elif has_property:
            return TradeType.PROPERTY
        elif has_gold:
            return TradeType.GOLD
        else:
            return TradeType.ITEM
    
    def is_valid(self, initiator: Player, target: Player) -> Tuple[bool, str]:
        """
        验证交易是否有效
        :param initiator: 发起者玩家
        :param target: 目标玩家
        :return: (是否有效, 错误消息)
        """
        # 检查发起者是否拥有提供的地产
        for prop_id in self.offer_properties:
            if prop_id not in initiator.properties and prop_id not in initiator.mortgaged_properties:
                return False, f"发起者不拥有地产 {BOARD_DATA[prop_id]['name']}"
        
        # 检查发起者是否有足够的金币
        if self.offer_gold > initiator.cash + initiator.bank_deposit:
            return False, "发起者金币不足"
        
        # 检查发起者是否拥有提供的道具
        for item_type, count in self.offer_items.items():
            if initiator.get_item_count(item_type) < count:
                return False, f"发起者道具不足: {ITEM_NAMES.get(item_type, item_type)}"
        
        # 检查目标是否拥有请求的地产
        for prop_id in self.request_properties:
            if prop_id not in target.properties and prop_id not in target.mortgaged_properties:
                return False, f"目标不拥有地产 {BOARD_DATA[prop_id]['name']}"
        
        # 检查目标是否有足够的金币
        if self.request_gold > target.cash + target.bank_deposit:
            return False, "目标金币不足"
        
        # 检查目标是否拥有请求的道具
        for item_type, count in self.request_items.items():
            if target.get_item_count(item_type) < count:
                return False, f"目标道具不足: {ITEM_NAMES.get(item_type, item_type)}"
        
        # 检查是否有实际交易内容
        has_offer = (len(self.offer_properties) > 0 or 
                     self.offer_gold > 0 or 
                     len(self.offer_items) > 0)
        has_request = (len(self.request_properties) > 0 or 
                       self.request_gold > 0 or 
                       len(self.request_items) > 0)
        
        if not has_offer and not has_request:
            return False, "交易内容为空"
        
        # 如果是单向赠送，允许
        if (has_offer and not has_request) or (has_request and not has_offer):
            return True, ""
        
        return True, ""
    
    def execute(self, initiator: Player, target: Player) -> Tuple[bool, str]:
        """
        执行交易
        :param initiator: 发起者玩家
        :param target: 目标玩家
        :return: (是否成功, 消息)
        """
        # 验证交易
        valid, message = self.is_valid(initiator, target)
        if not valid:
            return False, message
        
        # 执行交易
        try:
            # 1. 转移地产：发起者 -> 目标
            for prop_id in self.offer_properties:
                # 从发起者移除
                if prop_id in initiator.properties:
                    building_level = initiator.properties[prop_id]
                    del initiator.properties[prop_id]
                    # 给目标
                    target.properties[prop_id] = building_level
                elif prop_id in initiator.mortgaged_properties:
                    mortgage_amount = initiator.mortgaged_properties[prop_id]
                    del initiator.mortgaged_properties[prop_id]
                    target.mortgaged_properties[prop_id] = mortgage_amount
            
            # 2. 转移金币：发起者 -> 目标
            if self.offer_gold > 0:
                # 先尝试从现金支付
                if initiator.cash >= self.offer_gold:
                    initiator.subtract_cash(self.offer_gold)
                else:
                    # 从银行取款
                    needed = self.offer_gold - initiator.cash
                    if initiator.bank_deposit >= needed:
                        initiator.withdraw_from_bank(needed)
                        initiator.subtract_cash(self.offer_gold)
                target.add_cash(self.offer_gold)
            
            # 3. 转移道具：发起者 -> 目标
            for item_type, count in self.offer_items.items():
                for _ in range(count):
                    initiator.remove_item(item_type)
                    target.add_item(item_type)
            
            # 4. 转移地产：目标 -> 发起者
            for prop_id in self.request_properties:
                if prop_id in target.properties:
                    building_level = target.properties[prop_id]
                    del target.properties[prop_id]
                    initiator.properties[prop_id] = building_level
                elif prop_id in target.mortgaged_properties:
                    mortgage_amount = target.mortgaged_properties[prop_id]
                    del target.mortgaged_properties[prop_id]
                    initiator.mortgaged_properties[prop_id] = mortgage_amount
            
            # 5. 转移金币：目标 -> 发起者
            if self.request_gold > 0:
                if target.cash >= self.request_gold:
                    target.subtract_cash(self.request_gold)
                else:
                    needed = self.request_gold - target.cash
                    if target.bank_deposit >= needed:
                        target.withdraw_from_bank(needed)
                        target.subtract_cash(self.request_gold)
                initiator.add_cash(self.request_gold)
            
            # 6. 转移道具：目标 -> 发起者
            for item_type, count in self.request_items.items():
                for _ in range(count):
                    target.remove_item(item_type)
                    initiator.add_item(item_type)
            
            self.status = TradeStatus.ACCEPTED
            return True, "交易成功！"
            
        except Exception as e:
            return False, f"交易执行失败: {str(e)}"
    
    def get_description(self) -> str:
        """
        获取交易描述
        :return: 描述文本
        """
        parts = []
        
        # 发起者给出的
        offer_parts = []
        if self.offer_properties:
            prop_names = [BOARD_DATA[p]['name'] for p in self.offer_properties]
            offer_parts.append(f"地产: {', '.join(prop_names)}")
        if self.offer_gold > 0:
            offer_parts.append(f"金币: ¥{self.offer_gold:,}")
        if self.offer_items:
            item_names = [f"{ITEM_NAMES.get(k, k)} x{v}" for k, v in self.offer_items.items()]
            offer_parts.append(f"道具: {', '.join(item_names)}")
        
        # 发起者想要的
        request_parts = []
        if self.request_properties:
            prop_names = [BOARD_DATA[p]['name'] for p in self.request_properties]
            request_parts.append(f"地产: {', '.join(prop_names)}")
        if self.request_gold > 0:
            request_parts.append(f"金币: ¥{self.request_gold:,}")
        if self.request_items:
            item_names = [f"{ITEM_NAMES.get(k, k)} x{v}" for k, v in self.request_items.items()]
            request_parts.append(f"道具: {', '.join(item_names)}")
        
        if offer_parts:
            parts.append(f"给出: {'; '.join(offer_parts)}")
        if request_parts:
            parts.append(f"换取: {'; '.join(request_parts)}")
        
        return " | ".join(parts)


class TradeManager:
    """
    交易管理器：管理玩家之间的交易
    支持：地产买卖、金币转账、道具互换
    """
    
    def __init__(self):
        """初始化交易管理器"""
        # 当前活跃的交易（正在创建或协商中）
        self.active_trade: Optional[TradeOffer] = None
        
        # 待处理交易队列（等待目标玩家回应）
        # key: target_player_id, value: list of TradeOffer
        self.pending_trades: Dict[int, List[TradeOffer]] = {}
        
        # 交易历史
        self.trade_history: List[Dict[str, Any]] = []
        
        # AI交易冷却（每N回合才能发起一次交易）
        self.ai_trade_cooldowns: Dict[int, int] = {}  # player_id -> 剩余冷却回合
    
    def add_pending_trade(self, trade: TradeOffer) -> None:
        """
        添加待处理交易
        :param trade: 交易报价
        """
        target_id = trade.target_id
        if target_id not in self.pending_trades:
            self.pending_trades[target_id] = []
        self.pending_trades[target_id].append(trade)
    
    def get_pending_trades(self, player_id: int) -> List[TradeOffer]:
        """
        获取玩家的待处理交易
        :param player_id: 玩家ID
        :return: 待处理交易列表
        """
        return self.pending_trades.get(player_id, [])
    
    def has_pending_trades(self, player_id: int) -> bool:
        """
        检查玩家是否有待处理交易
        :param player_id: 玩家ID
        :return: 是否有待处理交易
        """
        return len(self.pending_trades.get(player_id, [])) > 0
    
    def remove_pending_trade(self, player_id: int, trade: TradeOffer) -> None:
        """
        移除待处理交易
        :param player_id: 玩家ID
        :param trade: 交易报价
        """
        if player_id in self.pending_trades:
            if trade in self.pending_trades[player_id]:
                self.pending_trades[player_id].remove(trade)
            if not self.pending_trades[player_id]:
                del self.pending_trades[player_id]
    
    def start_trade(self, initiator_id: int, target_id: int) -> TradeOffer:
        """
        开始一个新交易
        :param initiator_id: 发起者ID
        :param target_id: 目标ID
        :return: 交易报价对象
        """
        self.active_trade = TradeOffer(initiator_id, target_id)
        return self.active_trade
    
    def cancel_trade(self) -> None:
        """取消当前交易"""
        if self.active_trade:
            self.active_trade.status = TradeStatus.CANCELLED
            self.active_trade = None
    
    def accept_trade(self, initiator: Player, target: Player) -> Tuple[bool, str]:
        """
        接受交易
        :param initiator: 发起者玩家
        :param target: 目标玩家
        :return: (是否成功, 消息)
        """
        if not self.active_trade:
            return False, "没有活跃的交易"
        
        success, message = self.active_trade.execute(initiator, target)
        
        if success:
            # 记录交易历史
            self._record_trade(self.active_trade, "accepted")
        
        # 清除活跃交易
        self.active_trade = None
        
        return success, message
    
    def reject_trade(self, reason: str = "") -> None:
        """
        拒绝交易
        :param reason: 拒绝原因
        """
        if self.active_trade:
            self.active_trade.status = TradeStatus.REJECTED
            self.active_trade.message = reason
            self._record_trade(self.active_trade, "rejected")
            self.active_trade = None
    
    def make_counter_offer(self, counter_offer: TradeOffer) -> None:
        """
        提出还价
        :param counter_offer: 还价交易
        """
        if self.active_trade:
            self.active_trade.status = TradeStatus.COUNTER
            self.active_trade.counter_offer = counter_offer
            self.active_trade = counter_offer
    
    def _record_trade(self, trade: TradeOffer, result: str) -> None:
        """
        记录交易历史
        :param trade: 交易对象
        :param result: 交易结果
        """
        self.trade_history.append({
            "initiator_id": trade.initiator_id,
            "target_id": trade.target_id,
            "offer_properties": trade.offer_properties.copy(),
            "offer_gold": trade.offer_gold,
            "offer_items": trade.offer_items.copy(),
            "request_properties": trade.request_properties.copy(),
            "request_gold": trade.request_gold,
            "request_items": trade.request_items.copy(),
            "result": result,
            "timestamp": len(self.trade_history),
        })
    
    # ==================== AI交易逻辑 ====================
    
    def ai_wants_to_trade(self, player: Player, all_players: List[Player], 
                           turn_number: int) -> Tuple[bool, int]:
        """
        判断AI是否想要发起交易
        :param player: AI玩家
        :param all_players: 所有玩家
        :param turn_number: 当前回合数
        :return: (是否想要交易, 目标玩家ID)
        """
        # 检查冷却
        cooldown = self.ai_trade_cooldowns.get(player.player_id, 0)
        if cooldown > 0:
            self.ai_trade_cooldowns[player.player_id] -= 1
            return False, -1
        
        # 简单AI交易概率
        if player.player_type == PlayerType.AI_HARD:
            trade_chance = 0.3
        else:
            trade_chance = 0.15
        
        if random.random() > trade_chance:
            return False, -1
        
        # 找到交易目标
        # 优先找资产比自己多的玩家，或者有自己想要的地产的玩家
        target_candidates = []
        for p in all_players:
            if p.player_id != player.player_id and not p.is_bankrupt:
                target_candidates.append(p)
        
        if not target_candidates:
            return False, -1
        
        # 随机选择一个目标
        target = random.choice(target_candidates)
        
        # 设置冷却（3回合后才能再次交易）
        self.ai_trade_cooldowns[player.player_id] = 3
        
        return True, target.player_id
    
    def generate_ai_trade_offer(self, ai_player: Player, target_player: Player) -> Optional[TradeOffer]:
        """
        生成AI的交易报价
        :param ai_player: AI玩家
        :param target_player: 目标玩家
        :return: 交易报价或None
        """
        offer = TradeOffer(ai_player.player_id, target_player.player_id)
        
        # 策略1: AI想要获得某个街区的垄断
        district_gaps = self._find_district_gaps(ai_player, target_player)
        
        if district_gaps:
            # AI想要目标的某个地产来完成垄断
            target_prop_id = random.choice(district_gaps)
            
            # 计算这个地产的价值
            target_prop_data = BOARD_DATA[target_prop_id]
            target_price = target_prop_data.get("price", 1000)
            
            # AI用金币或其他地产交换
            # 优先用金币，如果不够就用地产
            if ai_player.cash >= target_price * 1.5:
                offer.request_properties = [target_prop_id]
                offer.offer_gold = int(target_price * 1.5)
                return offer
            else:
                # 尝试用自己的地产交换
                ai_properties = list(ai_player.properties.keys())
                if ai_properties:
                    # 选择价值相近的地产
                    for prop_id in ai_properties:
                        prop_data = BOARD_DATA[prop_id]
                        prop_price = prop_data.get("price", 1000)
                        if abs(prop_price - target_price) < target_price * 0.5:
                            offer.request_properties = [target_prop_id]
                            offer.offer_properties = [prop_id]
                            return offer
        
        # 策略2: AI有多余的现金，想买地产
        if ai_player.cash > 10000 and len(ai_player.properties) < 5:
            target_properties = list(target_player.properties.keys())
            if target_properties:
                target_prop_id = random.choice(target_properties)
                target_prop_data = BOARD_DATA[target_prop_id]
                target_price = target_prop_data.get("price", 1000)
                
                offer.request_properties = [target_prop_id]
                offer.offer_gold = int(target_price * 1.2)
                return offer
        
        # 策略3: AI有道具想交换
        ai_items = [k for k, v in ai_player.items.items() if v > 0]
        target_items = [k for k, v in target_player.items.items() if v > 0]
        
        if ai_items and target_items:
            ai_item = random.choice(ai_items)
            target_item = random.choice(target_items)
            
            offer.offer_items = {ai_item: 1}
            offer.request_items = {target_item: 1}
            return offer
        
        # 无法生成有意义的交易
        return None
    
    def _find_district_gaps(self, ai_player: Player, target_player: Player) -> List[int]:
        """
        查找AI想要获得的地产（用来完成街区垄断）
        :param ai_player: AI玩家
        :param target_player: 目标玩家
        :return: 目标玩家拥有的、AI需要的地产ID列表
        """
        gaps = []
        
        # 检查每个街区
        from config.board_data import get_district_properties, get_all_districts
        districts = get_all_districts()
        
        for district in districts:
            district_props = get_district_properties(district)
            ai_owned = 0
            target_owned_in_district = []
            
            for prop in district_props:
                prop_id = prop["id"]
                
                # 检查AI是否拥有
                if prop_id in ai_player.properties or prop_id in ai_player.mortgaged_properties:
                    ai_owned += 1
                
                # 检查目标是否拥有
                if prop_id in target_player.properties or prop_id in target_player.mortgaged_properties:
                    target_owned_in_district.append(prop_id)
            
            # 如果AI已经拥有这个街区的大部分，只差1-2个，且目标拥有那些
            if ai_owned > 0 and ai_owned < len(district_props):
                needed = len(district_props) - ai_owned
                if needed <= len(target_owned_in_district):
                    # 目标拥有AI需要的地产
                    for prop_id in target_owned_in_district:
                        # 确认这个地产不在AI手中
                        if prop_id not in ai_player.properties and prop_id not in ai_player.mortgaged_properties:
                            gaps.append(prop_id)
        
        return gaps
    
    def ai_evaluate_trade(self, ai_player: Player, trade: TradeOffer, 
                          all_players: List[Player]) -> Tuple[bool, str]:
        """
        AI评估是否接受交易
        :param ai_player: AI玩家（作为接收方）
        :param trade: 交易报价
        :param all_players: 所有玩家
        :return: (是否接受, 原因)
        """
        # 作为接收方，AI需要检查：
        # 1. 交易是否有效
        # 2. 对自己是否有利
        
        # 找到发起者
        initiator = None
        for p in all_players:
            if p.player_id == trade.initiator_id:
                initiator = p
                break
        
        if not initiator:
            return False, "找不到发起者"
        
        # 验证交易有效性
        valid, message = trade.is_valid(initiator, ai_player)
        if not valid:
            return False, message
        
        # 计算交易价值
        offer_value = self._calculate_trade_value(trade, "offer", initiator)
        request_value = self._calculate_trade_value(trade, "request", ai_player)
        
        # 困难AI更精明
        if ai_player.player_type == PlayerType.AI_HARD:
            # 困难AI需要至少10%的收益
            if offer_value >= request_value * 1.1:
                return True, "交易有利"
            elif offer_value >= request_value * 0.9:
                # 差不多，可以考虑
                # 检查是否有助于完成垄断
                if self._helps_monopoly(trade, ai_player):
                    return True, "有助于完成垄断"
                return False, "收益不足"
            else:
                return False, "交易不利"
        else:
            # 简单AI更宽松
            if offer_value >= request_value * 0.8:
                return True, "可以接受"
            return False, "不太划算"
    
    def _calculate_trade_value(self, trade: TradeOffer, side: str, player: Player) -> float:
        """
        计算交易一方的价值
        :param trade: 交易报价
        :param side: "offer" 或 "request"
        :param player: 该方玩家
        :return: 价值分数
        """
        value = 0.0
        
        if side == "offer":
            properties = trade.offer_properties
            gold = trade.offer_gold
            items = trade.offer_items
        else:
            properties = trade.request_properties
            gold = trade.request_gold
            items = trade.request_items
        
        # 地产价值
        for prop_id in properties:
            prop_data = BOARD_DATA[prop_id]
            base_price = prop_data.get("price", 1000)
            
            # 基础价格
            value += base_price
            
            # 建筑价值
            building_level = player.properties.get(prop_id, 0)
            for level in range(1, building_level + 1):
                value += int(base_price * BUILDING_COST_MULTIPLIER[level])
            
            # 战略价值：如果有助于完成垄断，额外加分
            # 这部分在 _helps_monopoly 中单独评估
        
        # 金币价值（1:1）
        value += gold
        
        # 道具价值
        for item_type, count in items.items():
            value += ITEM_PRICES.get(item_type, 1000) * count
        
        return value
    
    def _helps_monopoly(self, trade: TradeOffer, player: Player) -> bool:
        """
        检查交易是否有助于玩家完成垄断
        :param trade: 交易报价
        :param player: 玩家
        :return: 是否有助于垄断
        """
        # 检查玩家获得的地产
        from config.board_data import get_district_properties
        
        for prop_id in trade.request_properties:
            prop_data = BOARD_DATA[prop_id]
            district = prop_data.get("district")
            
            if district:
                district_props = get_district_properties(district)
                
                # 计算交易后玩家在该街区的地产数量
                owned_after = 0
                for p in district_props:
                    pid = p["id"]
                    if pid == prop_id:
                        owned_after += 1
                    elif pid in player.properties or pid in player.mortgaged_properties:
                        owned_after += 1
                
                # 如果交易后能完成垄断
                if owned_after == len(district_props):
                    return True
        
        return False
    
    # ==================== 辅助方法 ====================
    
    def get_active_trade(self) -> Optional[TradeOffer]:
        """获取当前活跃交易"""
        return self.active_trade
    
    def has_active_trade(self) -> bool:
        """是否有活跃交易"""
        return self.active_trade is not None
    
    def to_dict(self) -> Dict[str, Any]:
        """序列化为字典"""
        return {
            "trade_history": self.trade_history.copy(),
            "ai_trade_cooldowns": self.ai_trade_cooldowns.copy(),
        }
    
    def from_dict(self, data: Dict[str, Any]) -> None:
        """从字典反序列化"""
        self.trade_history = data.get("trade_history", [])
        self.ai_trade_cooldowns = data.get("ai_trade_cooldowns", {})
