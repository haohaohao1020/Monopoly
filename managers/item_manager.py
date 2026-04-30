import random
from typing import List, Dict, Any, Optional, Tuple
from enum import Enum

from config.constants import *
from models.player import Player


class ItemEffectType(Enum):
    """道具效果类型"""
    INSTANT = "instant"        # 即时生效
    PASSIVE = "passive"        # 被动效果
    NEXT_ACTION = "next_action"  # 下次行动生效


class ItemManager:
    """
    道具管理器：管理道具的获取、使用、效果执行
    支持：免罪卡、遥控骰子、路障、护盾卡、双倍收费卡
    """
    
    def __init__(self):
        """初始化道具管理器"""
        # 道具商店价格（也可从CONSTANTS获取）
        self.item_prices = ITEM_PRICES.copy()
        
        # 当前激活的道具效果
        self.active_effects: Dict[int, Dict[str, Any]] = {}
    
    # ==================== 道具购买 ====================
    
    def buy_item(self, player: Player, item_type: str) -> Tuple[bool, str]:
        """
        购买道具
        :param player: 玩家
        :param item_type: 道具类型
        :return: (是否成功, 消息)
        """
        if item_type not in ITEM_PRICES:
            return (False, "无效的道具类型")
        
        price = ITEM_PRICES[item_type]
        
        # 检查现金是否足够
        if player.cash < price:
            # 尝试从银行取款
            needed = price - player.cash
            if player.bank_deposit >= needed:
                player.withdraw_from_bank(needed)
            else:
                return (False, f"资金不足，需要 ¥{price}")
        
        player.subtract_cash(price)
        player.add_item(item_type, 1)
        
        return (True, f"购买成功: {ITEM_NAMES[item_type]}")
    
    # ==================== 道具使用 ====================
    
    def use_item(self, player: Player, item_type: str, 
                 target_player: Optional[Player] = None,
                 custom_value: Optional[int] = None,
                 fail_chance: float = 0.0) -> Tuple[bool, str, str]:
        """
        使用道具
        :param player: 使用道具的玩家
        :param item_type: 道具类型
        :param target_player: 目标玩家（可选，用于路障等）
        :param custom_value: 自定义值（可选，用于遥控骰子）
        :param fail_chance: 失效概率（0-1），用于大雾天气
        :return: (是否成功, 消息, 特殊指令)
        """
        if not player.has_item(item_type):
            return (False, f"你没有 {ITEM_NAMES[item_type]}", "")
        
        # 检查是否可以使用
        can_use, reason = self._can_use_item(player, item_type)
        if not can_use:
            return (False, reason, "")
        
        # 检查道具是否失效（大雾天气效果）
        if fail_chance > 0 and self._check_item_failure(fail_chance):
            # 道具失效，但仍然消耗道具
            player.remove_item(item_type)
            return (False, f"{ITEM_NAMES[item_type]} 使用失败了！迷雾中道具失灵了...", "item_failed")
        
        # 消耗道具
        player.remove_item(item_type)
        
        # 执行道具效果
        success, message, special = self._execute_item_effect(
            player, item_type, target_player, custom_value
        )
        
        return (success, message, special)
    
    def _check_item_failure(self, fail_chance: float) -> bool:
        """
        检查道具是否失效
        :param fail_chance: 失效概率（0-1）
        :return: 是否失效
        """
        return random.random() < fail_chance
    
    def _can_use_item(self, player: Player, item_type: str) -> Tuple[bool, str]:
        """
        检查是否可以使用道具
        :param player: 玩家
        :param item_type: 道具类型
        :return: (是否可以使用, 原因)
        """
        if item_type == ItemType.GET_OUT_OF_JAIL:
            # 免罪卡只能在监狱中使用
            if not player.is_in_jail:
                return (False, "你不在监狱中，无需使用免罪卡")
            return (True, "")
        
        elif item_type == ItemType.REMOTE_DICE:
            # 遥控骰子需要在掷骰子前使用
            if player.has_rolled:
                return (False, "你已经掷过骰子了")
            return (True, "")
        
        elif item_type == ItemType.ROADBLOCK:
            # 路障需要有目标玩家
            return (True, "")
        
        elif item_type == ItemType.SHIELD:
            # 护盾卡随时可用
            if player.has_shield:
                return (False, "你已经有护盾了")
            return (True, "")
        
        elif item_type == ItemType.DOUBLE_RENT:
            # 双倍收费卡需要在收取过路费前使用
            return (True, "")
        
        return (False, "未知道具类型")
    
    def _execute_item_effect(self, player: Player, item_type: str,
                              target_player: Optional[Player] = None,
                              custom_value: Optional[int] = None) -> Tuple[bool, str, str]:
        """
        执行道具效果
        :param player: 使用道具的玩家
        :param item_type: 道具类型
        :param target_player: 目标玩家
        :param custom_value: 自定义值
        :return: (是否成功, 消息, 特殊指令)
        """
        if item_type == ItemType.GET_OUT_OF_JAIL:
            # 免罪卡：出狱
            player.is_in_jail = False
            player.jail_turns_left = 0
            return (True, "使用免罪卡，立即出狱！", "released_from_jail")
        
        elif item_type == ItemType.REMOTE_DICE:
            # 遥控骰子：指定下次掷骰子的点数
            if custom_value is not None and 1 <= custom_value <= 12:
                # 存储遥控目标，下次掷骰子时使用
                self.active_effects[player.player_id] = {
                    "type": "remote_dice",
                    "target": custom_value,
                }
                return (True, f"设置遥控骰子目标为 {custom_value} 点", "remote_dice_set")
            else:
                # 返还道具（因为还没指定点数）
                player.add_item(item_type, 1)
                return (False, "需要指定骰子点数（1-12）", "")
        
        elif item_type == ItemType.ROADBLOCK:
            # 路障：阻止目标玩家移动
            if target_player is None or target_player.is_bankrupt:
                # 返还道具
                player.add_item(item_type, 1)
                return (False, "需要选择一个有效的目标玩家", "")
            
            # 记录路障效果
            if target_player.player_id not in self.active_effects:
                self.active_effects[target_player.player_id] = {}
            self.active_effects[target_player.player_id]["roadblock"] = {
                "from_player": player.player_id,
            }
            return (True, f"对 {target_player.name} 使用路障，阻止其下次移动！", "roadblock_set")
        
        elif item_type == ItemType.SHIELD:
            # 护盾卡：抵挡一次罚款或收费
            player.has_shield = True
            return (True, "获得护盾，可抵挡一次罚款或收费！", "shield_activated")
        
        elif item_type == ItemType.DOUBLE_RENT:
            # 双倍收费卡：下次收取过路费翻倍
            if player.player_id not in self.active_effects:
                self.active_effects[player.player_id] = {}
            self.active_effects[player.player_id]["double_rent"] = {
                "active": True,
            }
            return (True, "下次收取过路费时翻倍！", "double_rent_activated")
        
        return (False, "未知道具类型", "")
    
    # ==================== 道具效果检查 ====================
    
    def check_remote_dice(self, player: Player) -> Optional[int]:
        """
        检查是否有遥控骰子效果
        :param player: 玩家
        :return: 遥控目标点数，无则返回None
        """
        if player.player_id in self.active_effects:
            effects = self.active_effects[player.player_id]
            if "remote_dice" in effects:
                target = effects["remote_dice"]["target"]
                # 一次性效果，使用后移除
                del effects["remote_dice"]
                if not effects:
                    del self.active_effects[player.player_id]
                return target
        return None
    
    def check_roadblock(self, player: Player) -> bool:
        """
        检查是否有路障效果
        :param player: 玩家
        :return: 是否被路障阻挡
        """
        if player.player_id in self.active_effects:
            effects = self.active_effects[player.player_id]
            if "roadblock" in effects:
                # 一次性效果
                del effects["roadblock"]
                if not effects:
                    del self.active_effects[player.player_id]
                return True
        return False
    
    def check_double_rent(self, player: Player) -> bool:
        """
        检查是否有双倍收费效果
        :param player: 玩家
        :return: 是否有双倍效果
        """
        if player.player_id in self.active_effects:
            effects = self.active_effects[player.player_id]
            if "double_rent" in effects:
                # 一次性效果
                del effects["double_rent"]
                if not effects:
                    del self.active_effects[player.player_id]
                return True
        return False
    
    # ==================== 道具信息获取 ====================
    
    def get_available_items(self, player: Player) -> List[Dict[str, Any]]:
        """
        获取玩家可用的道具列表
        :param player: 玩家
        :return: 道具信息列表
        """
        items = []
        for item_type, count in player.items.items():
            if count > 0:
                can_use, _ = self._can_use_item(player, item_type)
                items.append({
                    "type": item_type,
                    "name": ITEM_NAMES[item_type],
                    "description": ITEM_DESCRIPTIONS[item_type],
                    "count": count,
                    "price": ITEM_PRICES[item_type],
                    "can_use": can_use,
                })
        return items
    
    def get_shop_items(self) -> List[Dict[str, Any]]:
        """
        获取商店可购买的道具列表
        :return: 道具列表
        """
        items = []
        for item_type, price in ITEM_PRICES.items():
            items.append({
                "type": item_type,
                "name": ITEM_NAMES[item_type],
                "description": ITEM_DESCRIPTIONS[item_type],
                "price": price,
            })
        return items
    
    # ==================== 存档支持 ====================
    
    def to_dict(self) -> Dict[str, Any]:
        """
        序列化为字典（用于存档）
        :return: 字典表示
        """
        # 转换active_effects为可序列化格式
        serializable_effects = {}
        for player_id, effects in self.active_effects.items():
            serializable_effects[player_id] = effects.copy()
        
        return {
            "active_effects": serializable_effects,
        }
    
    def from_dict(self, data: Dict[str, Any]) -> None:
        """
        从字典反序列化（用于读档）
        :param data: 字典数据
        """
        if "active_effects" in data:
            self.active_effects = {}
            for player_id, effects in data["active_effects"].items():
                self.active_effects[int(player_id)] = effects.copy()
