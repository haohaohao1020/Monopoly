import random
from typing import List, Dict, Any, Optional, Tuple
from enum import Enum

from config.constants import *
from config.board_data import BOARD_DATA, get_district_properties
from models.player import Player, PlayerType
from managers.board_manager import BoardManager
from managers.bank_system import BankSystem
from managers.item_manager import ItemManager


class AIActionType(Enum):
    """AI动作类型"""
    ROLL_DICE = "roll_dice"
    BUY_PROPERTY = "buy_property"
    UPGRADE_PROPERTY = "upgrade_property"
    USE_ITEM = "use_item"
    MORTGAGE_PROPERTY = "mortgage_property"
    SELL_PROPERTY = "sell_property"
    END_TURN = "end_turn"


class AIController:
    """
    AI控制器：管理AI玩家的决策逻辑
    支持简单难度和困难难度两种AI
    """
    
    def __init__(self, board_manager: BoardManager, 
                 bank_system: BankSystem,
                 item_manager: ItemManager):
        """
        初始化AI控制器
        :param board_manager: 棋盘管理器
        :param bank_system: 银行系统
        :param item_manager: 道具管理器
        """
        self.board_manager = board_manager
        self.bank_system = bank_system
        self.item_manager = item_manager
        
        # AI决策缓存
        self.decision_cache = {}
    
    # ==================== 主决策函数 ====================
    
    def make_decision(self, player: Player, all_players: List[Player],
                      game_state: Dict[str, Any]) -> Tuple[AIActionType, Dict[str, Any]]:
        """
        AI主决策函数
        :param player: AI玩家
        :param all_players: 所有玩家列表
        :param game_state: 当前游戏状态
        :return: (动作类型, 动作参数)
        """
        if player.is_bankrupt:
            return (AIActionType.END_TURN, {})
        
        # 检查是否在监狱中
        if player.is_in_jail:
            return self._decide_jail_action(player)
        
        # 检查是否需要处理资金不足
        if self._needs_emergency_funds(player):
            return self._decide_emergency_action(player)
        
        # 检查是否可以使用道具
        item_decision = self._decide_item_use(player, all_players)
        if item_decision:
            return item_decision
        
        # 检查是否可以升级建筑
        upgrade_decision = self._decide_upgrade(player)
        if upgrade_decision:
            return upgrade_decision
        
        # 默认结束回合
        return (AIActionType.END_TURN, {})
    
    def decide_buy_property(self, player: Player, property_id: int) -> bool:
        """
        决定是否购买地产
        :param player: AI玩家
        :param property_id: 地块ID
        :return: 是否购买
        """
        property_data = self.board_manager.get_property_data(property_id)
        price = property_data.get("price", 0)
        district = property_data.get("district")
        
        # 困难AI更倾向于购买
        if player.player_type == PlayerType.AI_HARD:
            buy_chance = AI_HARD_BUY_CHANCE
        else:
            buy_chance = AI_EASY_BUY_CHANCE
        
        # 检查资金是否足够
        if price > player.cash + player.bank_deposit:
            return False
        
        # 如果能帮助完成街区，优先购买
        if district:
            district_props = get_district_properties(district)
            owned_in_district = sum(1 for p in district_props 
                                    if self.board_manager.get_owner_id(p["id"]) == player.player_id)
            
            # 困难AI会优先购买能完成街区的地产
            if player.player_type == PlayerType.AI_HARD:
                if owned_in_district + 1 == len(district_props):
                    # 能完成垄断，优先购买
                    if player.cash >= price or player.bank_deposit >= (price - player.cash):
                        return True
                
                if owned_in_district > 0:
                    # 已有同街区地产，增加购买欲望
                    buy_chance = min(0.95, buy_chance + 0.2)
        
        # 保留一定的应急资金
        emergency_buffer = 3000
        if player.cash < price + emergency_buffer:
            # 现金不足，考虑是否使用银行存款
            total_available = player.cash + player.bank_deposit
            if total_available < price + emergency_buffer:
                return False
        
        # 随机决策
        return random.random() < buy_chance
    
    def decide_upgrade_property(self, player: Player, property_id: int) -> bool:
        """
        决定是否升级特定位置的建筑（当玩家停在自己的地产上时）
        :param player: AI玩家
        :param property_id: 地块ID
        :return: 是否升级
        """
        # 检查是否已达最高等级
        current_level = player.properties.get(property_id, 0)
        if current_level >= 4:
            return False
        
        # 检查是否垄断了街区（必须垄断才能升级）
        property_data = self.board_manager.get_property_data(property_id)
        district = property_data.get("district")
        if district:
            if not self.board_manager.is_district_monopolized(district, player.player_id):
                return False
        
        # 计算升级费用
        upgrade_cost = self.board_manager.calculate_upgrade_cost(property_id)
        
        # 检查资金是否足够
        total_available = player.cash + player.bank_deposit
        if upgrade_cost > total_available:
            return False
        
        # 保留一定的应急资金
        emergency_buffer = 5000
        if total_available - upgrade_cost < emergency_buffer:
            return False
        
        # 升级概率
        if player.player_type == PlayerType.AI_HARD:
            upgrade_chance = AI_HARD_UPGRADE_CHANCE
        else:
            upgrade_chance = AI_EASY_UPGRADE_CHANCE
        
        # 困难AI更倾向于升级高价值地产
        if player.player_type == PlayerType.AI_HARD:
            price = property_data.get("price", 0)
            # 高价地产优先升级
            if price > 2000:
                upgrade_chance = min(0.95, upgrade_chance + 0.2)
        
        # 随机决策
        return random.random() < upgrade_chance
    
    # ==================== 监狱决策 ====================
    
    def _decide_jail_action(self, player: Player) -> Tuple[AIActionType, Dict[str, Any]]:
        """
        决定监狱中的行动
        :param player: AI玩家
        :return: 动作
        """
        # 如果有免罪卡，优先使用
        if player.has_item(ItemType.GET_OUT_OF_JAIL):
            return (AIActionType.USE_ITEM, {
                "item_type": ItemType.GET_OUT_OF_JAIL
            })
        
        # 困难AI更倾向于尽快出狱（除非快赢了）
        if player.player_type == PlayerType.AI_HARD:
            # 如果现金充足，缴纳保释金
            if player.cash >= JAIL_BAIL_COST:
                # 困难AI会在有优势时选择出狱
                return (AIActionType.USE_ITEM, {
                    "bail": True
                })
        else:
            # 简单AI随机决定
            if random.random() < 0.5 and player.cash >= JAIL_BAIL_COST:
                return (AIActionType.USE_ITEM, {
                    "bail": True
                })
        
        # 等待摇骰子出狱
        return (AIActionType.ROLL_DICE, {})
    
    # ==================== 紧急资金决策 ====================
    
    def _needs_emergency_funds(self, player: Player) -> bool:
        """
        检查是否需要紧急资金
        :param player: AI玩家
        :return: 是否需要
        """
        # 现金低于阈值
        emergency_threshold = 1000
        return player.cash < emergency_threshold
    
    def _decide_emergency_action(self, player: Player) -> Tuple[AIActionType, Dict[str, Any]]:
        """
        决定紧急资金行动
        :param player: AI玩家
        :return: 动作
        """
        # 优先从银行取款
        if player.bank_deposit > 0:
            withdraw_amount = min(player.bank_deposit, 5000)
            # 注意：这不是标准动作类型，需要在游戏核心中处理
            # 暂时返回抵押/变卖决策
            pass
        
        # 抵押地产
        for prop_id in list(player.properties.keys()):
            # 优先抵押没有建筑的地产
            building_level = player.properties[prop_id]
            if building_level == 0:
                return (AIActionType.MORTGAGE_PROPERTY, {
                    "property_id": prop_id
                })
        
        # 变卖有建筑的地产
        for prop_id in list(player.properties.keys()):
            return (AIActionType.SELL_PROPERTY, {
                "property_id": prop_id
            })
        
        return (AIActionType.END_TURN, {})
    
    # ==================== 道具使用决策 ====================
    
    def _decide_item_use(self, player: Player, all_players: List[Player]) -> Optional[Tuple[AIActionType, Dict[str, Any]]]:
        """
        决定是否使用道具
        :param player: AI玩家
        :param all_players: 所有玩家
        :return: 动作或None
        """
        # 免罪卡只在监狱中使用（已在监狱决策中处理）
        
        # 护盾卡：当可能面临罚款时使用
        if player.has_item(ItemType.SHIELD):
            # 困难AI会在接近税务格时使用护盾
            if player.player_type == PlayerType.AI_HARD:
                next_positions = [(player.position + i) % 40 for i in range(1, 13)]
                for pos in next_positions:
                    prop_data = self.board_manager.get_property_data(pos)
                    if prop_data.get("type") == "tax":
                        # 前方有税务格，使用护盾
                        return (AIActionType.USE_ITEM, {
                            "item_type": ItemType.SHIELD
                        })
        
        # 双倍收费卡：当有高价值地产被踩到概率高时使用
        if player.has_item(ItemType.DOUBLE_RENT):
            if player.player_type == PlayerType.AI_HARD:
                # 检查是否有高价值地产
                high_value_props = []
                for prop_id in player.properties:
                    prop_data = self.board_manager.get_property_data(prop_id)
                    price = prop_data.get("price", 0)
                    if price > 2000:
                        high_value_props.append(prop_id)
                
                if high_value_props:
                    return (AIActionType.USE_ITEM, {
                        "item_type": ItemType.DOUBLE_RENT
                    })
        
        # 路障：针对领先的玩家
        if player.has_item(ItemType.ROADBLOCK):
            # 找到资产最多的对手
            richest_opponent = None
            max_assets = 0
            
            for p in all_players:
                if p.player_id != player.player_id and not p.is_bankrupt:
                    assets = p.get_total_assets()
                    if assets > max_assets:
                        max_assets = assets
                        richest_opponent = p
            
            if richest_opponent and player.player_type == PlayerType.AI_HARD:
                return (AIActionType.USE_ITEM, {
                    "item_type": ItemType.ROADBLOCK,
                    "target_player": richest_opponent
                })
        
        return None
    
    # ==================== 建筑升级决策 ====================
    
    def _decide_upgrade(self, player: Player) -> Optional[Tuple[AIActionType, Dict[str, Any]]]:
        """
        决定是否升级建筑
        :param player: AI玩家
        :return: 动作或None
        """
        # 获取玩家垄断的街区
        monopolized_districts = self.board_manager.get_player_monopolized_districts(player.player_id)
        
        if not monopolized_districts:
            return None
        
        # 升级概率
        if player.player_type == PlayerType.AI_HARD:
            upgrade_chance = AI_HARD_UPGRADE_CHANCE
        else:
            upgrade_chance = AI_EASY_UPGRADE_CHANCE
        
        # 优先升级高价值地产
        upgrade_candidates = []
        
        for district in monopolized_districts:
            district_props = get_district_properties(district)
            for prop in district_props:
                prop_id = prop["id"]
                if prop_id in player.properties:
                    current_level = player.properties[prop_id]
                    if current_level < 4:
                        upgrade_cost = self.board_manager.calculate_upgrade_cost(prop_id)
                        upgrade_candidates.append({
                            "property_id": prop_id,
                            "level": current_level,
                            "cost": upgrade_cost,
                            "price": prop.get("price", 0),
                        })
        
        if not upgrade_candidates:
            return None
        
        # 按价值排序（优先升级高价地产）
        upgrade_candidates.sort(key=lambda x: x["price"], reverse=True)
        
        # 困难AI会优先升级到最高级
        if player.player_type == PlayerType.AI_HARD:
            for candidate in upgrade_candidates:
                cost = candidate["cost"]
                # 保留应急资金
                if player.cash >= cost + 2000:
                    if random.random() < upgrade_chance + 0.2:
                        return (AIActionType.UPGRADE_PROPERTY, {
                            "property_id": candidate["property_id"]
                        })
                elif player.bank_deposit >= (cost - player.cash) + 2000:
                    if random.random() < upgrade_chance + 0.1:
                        return (AIActionType.UPGRADE_PROPERTY, {
                            "property_id": candidate["property_id"]
                        })
        else:
            # 简单AI随机升级
            for candidate in upgrade_candidates:
                cost = candidate["cost"]
                if player.cash >= cost:
                    if random.random() < upgrade_chance:
                        return (AIActionType.UPGRADE_PROPERTY, {
                            "property_id": candidate["property_id"]
                        })
        
        return None
    
    # ==================== 高级策略（困难AI） ====================
    
    def evaluate_property_value(self, property_id: int, player: Player) -> float:
        """
        评估地产价值（用于困难AI决策）
        :param property_id: 地块ID
        :param player: AI玩家
        :return: 价值分数（0-1）
        """
        prop_data = self.board_manager.get_property_data(property_id)
        price = prop_data.get("price", 0)
        district = prop_data.get("district")
        
        value = 0.5  # 基础价值
        
        # 价格越高价值越高
        value += min(0.3, price / 5000)
        
        # 如果能完成街区，价值翻倍
        if district:
            district_props = get_district_properties(district)
            owned_in_district = sum(1 for p in district_props 
                                    if self.board_manager.get_owner_id(p["id"]) == player.player_id)
            
            if owned_in_district + 1 == len(district_props):
                value += 0.3  # 能完成垄断，大幅增值
            elif owned_in_district > 0:
                value += 0.15  # 已有同街区，增值
        
        # 检查位置是否好（容易被踩到）
        # 骰子最可能出现的点数是6,7,8，所以距离当前位置6-8格的位置价值高
        # 这里简化处理
        
        return min(1.0, value)
    
    def decide_remote_dice_value(self, player: Player) -> int:
        """
        决定遥控骰子的点数（困难AI用）
        :param player: AI玩家
        :return: 目标点数（2-12）
        """
        # 分析未来12格的位置
        best_value = -1
        best_steps = 7  # 默认选最可能的7
        
        for steps in range(2, 13):
            target_pos = (player.position + steps) % 40
            prop_data = self.board_manager.get_property_data(target_pos)
            prop_type = prop_data.get("type")
            
            value = 0
            
            if prop_type == "property":
                owner_id = self.board_manager.get_owner_id(target_pos)
                if owner_id is None:
                    # 空地，可购买
                    value = self.evaluate_property_value(target_pos, player) * 100
                elif owner_id != player.player_id:
                    # 别人的地，可能需要付过路费
                    value = -50
            elif prop_type == "chance":
                value = 30  # 机会卡偏正向
            elif prop_type == "fate":
                value = -30  # 命运卡偏负向
            elif prop_type == "tax":
                value = -80
            elif prop_type == "go_to_jail":
                value = -100
            elif prop_type == "start":
                value = 50
            elif prop_type == "free_parking":
                value = 20
            
            # 检查是否路过起点
            if (player.position + steps) >= 40:
                value += 40  # 路过起点获得奖金
            
            if value > best_value:
                best_value = value
                best_steps = steps
        
        return best_steps
    
    # ==================== 破产预测 ====================
    
    def predict_bankruptcy_risk(self, player: Player, all_players: List[Player]) -> float:
        """
        预测破产风险
        :param player: AI玩家
        :param all_players: 所有玩家
        :return: 风险分数（0-1）
        """
        risk = 0.0
        
        # 现金不足风险
        if player.cash < 1000:
            risk += 0.3
        if player.cash < 500:
            risk += 0.2
        
        # 没有可变现资产风险
        if not player.properties and player.bank_deposit < 1000:
            risk += 0.3
        
        # 在监狱中风险
        if player.is_in_jail:
            risk += 0.1
        
        # 有未偿还贷款风险
        if player.loan_amount > 0:
            risk += 0.1
        
        return min(1.0, risk)
    
    def should_play_aggressively(self, player: Player, all_players: List[Player]) -> bool:
        """
        判断是否应该采取激进策略
        :param player: AI玩家
        :param all_players: 所有玩家
        :return: 是否激进
        """
        # 困难AI会根据局势调整策略
        
        # 计算资产排名
        player_assets = player.get_total_assets()
        all_assets = [p.get_total_assets() for p in all_players if not p.is_bankrupt]
        all_assets.sort(reverse=True)
        
        # 如果是领先者，保守策略
        if all_assets and player_assets >= all_assets[0] * 0.9:
            return False
        
        # 如果落后很多，激进策略
        if all_assets and player_assets < all_assets[0] * 0.5:
            return True
        
        # 破产风险高时，激进策略
        if self.predict_bankruptcy_risk(player, all_players) > 0.5:
            return True
        
        return False
