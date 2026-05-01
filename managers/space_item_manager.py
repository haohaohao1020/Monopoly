import random
from typing import List, Dict, Any, Optional, Tuple
from enum import Enum

from config.constants import *
from models.player import Player


class SpaceItemManager:
    """
    星际地图道具管理器：管理星际专属道具的获取、使用、效果执行
    支持：空间瞬移卡、引力锁定卡、星尘护盾卡、黑洞牵引卡
    """
    
    def __init__(self):
        """初始化星际地图道具管理器"""
        self.item_prices = {**ITEM_PRICES, **SPACE_ITEM_PRICES}
        
        self.active_effects: Dict[int, Dict[str, Any]] = {}
        
        self.gravity_locked_players: Dict[int, int] = {}
    
    def buy_item(self, player: Player, item_type: str) -> Tuple[bool, str]:
        """
        购买道具
        :param player: 玩家
        :param item_type: 道具类型
        :return: (是否成功, 消息)
        """
        if item_type in ITEM_PRICES:
            price = ITEM_PRICES[item_type]
        elif item_type in SPACE_ITEM_PRICES:
            price = SPACE_ITEM_PRICES[item_type]
        else:
            return (False, "无效的道具类型")
        
        if player.cash < price:
            needed = price - player.cash
            if player.bank_deposit >= needed:
                player.withdraw_from_bank(needed)
            else:
                return (False, f"资金不足，需要 ¥{price}")
        
        player.subtract_cash(price)
        player.add_item(item_type, 1)
        
        item_name = ITEM_NAMES.get(item_type, SPACE_ITEM_NAMES.get(item_type, "道具"))
        return (True, f"购买成功: {item_name}")
    
    def use_item(self, player: Player, item_type: str, 
                 target_player: Optional[Player] = None,
                 custom_value: Optional[int] = None,
                 fail_chance: float = 0.0) -> Tuple[bool, str, str]:
        """
        使用道具
        :param player: 使用道具的玩家
        :param item_type: 道具类型
        :param target_player: 目标玩家（可选）
        :param custom_value: 自定义值（可选）
        :param fail_chance: 失效概率
        :return: (是否成功, 消息, 特殊指令)
        """
        if item_type in ITEM_PRICES:
            return self._use_standard_item(player, item_type, target_player, custom_value, fail_chance)
        elif item_type in SPACE_ITEM_PRICES:
            return self._use_space_item(player, item_type, target_player, custom_value, fail_chance)
        else:
            return (False, "无效的道具类型", "")
    
    def _use_standard_item(self, player: Player, item_type: str,
                            target_player: Optional[Player] = None,
                            custom_value: Optional[int] = None,
                            fail_chance: float = 0.0) -> Tuple[bool, str, str]:
        """使用标准道具（与城市地图相同）"""
        if not player.has_item(item_type):
            item_name = ITEM_NAMES.get(item_type, "道具")
            return (False, f"你没有 {item_name}", "")
        
        can_use, reason = self._can_use_standard_item(player, item_type)
        if not can_use:
            return (False, reason, "")
        
        if fail_chance > 0 and random.random() < fail_chance:
            player.remove_item(item_type)
            item_name = ITEM_NAMES.get(item_type, "道具")
            return (False, f"{item_name} 使用失败了！迷雾中道具失灵了...", "item_failed")
        
        player.remove_item(item_type)
        
        success, message, special = self._execute_standard_item_effect(
            player, item_type, target_player, custom_value
        )
        
        return (success, message, special)
    
    def _can_use_standard_item(self, player: Player, item_type: str) -> Tuple[bool, str]:
        """检查是否可以使用标准道具"""
        if item_type == ItemType.GET_OUT_OF_JAIL:
            if not player.is_in_jail:
                return (False, "你不在监狱中，无需使用免罪卡")
            return (True, "")
        
        elif item_type == ItemType.REMOTE_DICE:
            if player.has_rolled:
                return (False, "你已经掷过骰子了")
            return (True, "")
        
        elif item_type == ItemType.ROADBLOCK:
            return (True, "")
        
        elif item_type == ItemType.SHIELD:
            if player.has_shield:
                return (False, "你已经有护盾了")
            return (True, "")
        
        elif item_type == ItemType.DOUBLE_RENT:
            return (True, "")
        
        return (False, "未知道具类型")
    
    def _execute_standard_item_effect(self, player: Player, item_type: str,
                                        target_player: Optional[Player] = None,
                                        custom_value: Optional[int] = None) -> Tuple[bool, str, str]:
        """执行标准道具效果"""
        if item_type == ItemType.GET_OUT_OF_JAIL:
            player.is_in_jail = False
            player.jail_turns_left = 0
            return (True, "使用免罪卡，立即出狱！", "released_from_jail")
        
        elif item_type == ItemType.REMOTE_DICE:
            if custom_value is not None and 1 <= custom_value <= 12:
                if player.player_id not in self.active_effects:
                    self.active_effects[player.player_id] = {}
                self.active_effects[player.player_id]["remote_dice"] = {
                    "target": custom_value,
                }
                return (True, f"设置遥控骰子目标为 {custom_value} 点", "remote_dice_set")
            else:
                player.add_item(item_type, 1)
                return (False, "需要指定骰子点数（1-12）", "")
        
        elif item_type == ItemType.ROADBLOCK:
            if target_player is None or target_player.is_bankrupt:
                player.add_item(item_type, 1)
                return (False, "需要选择一个有效的目标玩家", "")
            
            if target_player.player_id not in self.active_effects:
                self.active_effects[target_player.player_id] = {}
            self.active_effects[target_player.player_id]["roadblock"] = {
                "from_player": player.player_id,
            }
            return (True, f"对 {target_player.name} 使用路障，阻止其下次移动！", "roadblock_set")
        
        elif item_type == ItemType.SHIELD:
            player.has_shield = True
            return (True, "获得护盾，可抵挡一次罚款或收费！", "shield_activated")
        
        elif item_type == ItemType.DOUBLE_RENT:
            if player.player_id not in self.active_effects:
                self.active_effects[player.player_id] = {}
            self.active_effects[player.player_id]["double_rent"] = {
                "active": True,
            }
            return (True, "下次收取过路费时翻倍！", "double_rent_activated")
        
        return (False, "未知道具类型", "")
    
    def _use_space_item(self, player: Player, item_type: str,
                         target_player: Optional[Player] = None,
                         custom_value: Optional[int] = None,
                         fail_chance: float = 0.0) -> Tuple[bool, str, str]:
        """使用星际专属道具"""
        if not player.has_item(item_type):
            item_name = SPACE_ITEM_NAMES.get(item_type, "道具")
            return (False, f"你没有 {item_name}", "")
        
        can_use, reason = self._can_use_space_item(player, item_type, target_player)
        if not can_use:
            return (False, reason, "")
        
        if fail_chance > 0 and random.random() < fail_chance:
            player.remove_item(item_type)
            item_name = SPACE_ITEM_NAMES.get(item_type, "道具")
            return (False, f"{item_name} 使用失败了！迷雾中道具失灵了...", "item_failed")
        
        player.remove_item(item_type)
        
        success, message, special = self._execute_space_item_effect(
            player, item_type, target_player, custom_value
        )
        
        return (success, message, special)
    
    def _can_use_space_item(self, player: Player, item_type: str,
                             target_player: Optional[Player] = None) -> Tuple[bool, str]:
        """检查是否可以使用星际专属道具"""
        if item_type == SpaceItemType.SPACE_TELEPORT:
            if not player.properties:
                return (False, "你没有任何星球领地，无法使用空间瞬移卡")
            return (True, "")
        
        elif item_type == SpaceItemType.GRAVITY_LOCK:
            if target_player is None or target_player.is_bankrupt:
                return (False, "需要选择一个有效的目标玩家")
            if target_player.player_id == player.player_id:
                return (False, "不能对自己使用引力锁定卡")
            return (True, "")
        
        elif item_type == SpaceItemType.STARDUST_SHIELD:
            if player.has_shield:
                return (False, "你已经有护盾了")
            return (True, "")
        
        elif item_type == SpaceItemType.BLACK_HOLE_TRACTOR:
            if target_player is None or target_player.is_bankrupt:
                return (False, "需要选择一个有效的目标玩家")
            if target_player.player_id == player.player_id:
                return (False, "不能对自己使用黑洞牵引卡")
            return (True, "")
        
        return (False, "未知道具类型")
    
    def _execute_space_item_effect(self, player: Player, item_type: str,
                                     target_player: Optional[Player] = None,
                                     custom_value: Optional[int] = None) -> Tuple[bool, str, str]:
        """执行星际专属道具效果"""
        if item_type == SpaceItemType.SPACE_TELEPORT:
            if custom_value is not None and custom_value in player.properties:
                player.position = custom_value
                player.target_position = custom_value
                return (True, f"空间瞬移至位置 {custom_value}！", "teleported")
            else:
                if player.properties:
                    random_prop = random.choice(list(player.properties.keys()))
                    player.position = random_prop
                    player.target_position = random_prop
                    return (True, f"随机空间瞬移至位置 {random_prop}！", "teleported")
                else:
                    player.add_item(item_type, 1)
                    return (False, "你没有任何星球领地", "")
        
        elif item_type == SpaceItemType.GRAVITY_LOCK:
            if target_player:
                lock_steps = random.randint(1, 3)
                self.gravity_locked_players[target_player.player_id] = lock_steps
                return (True, f"对 {target_player.name} 使用引力锁定，限制其下次行走 {lock_steps} 步！", "gravity_locked")
            else:
                player.add_item(item_type, 1)
                return (False, "需要指定目标玩家", "")
        
        elif item_type == SpaceItemType.STARDUST_SHIELD:
            player.has_shield = True
            return (True, "获得星尘护盾，可抵挡一次过路费！", "shield_activated")
        
        elif item_type == SpaceItemType.BLACK_HOLE_TRACTOR:
            if target_player:
                player_pos = player.position
                target_player.position = player_pos
                target_player.target_position = player_pos
                return (True, f"使用黑洞牵引，将 {target_player.name} 拉至位置 {player_pos}！", "tractor_applied")
            else:
                player.add_item(item_type, 1)
                return (False, "需要指定目标玩家", "")
        
        return (False, "未知道具类型", "")
    
    def check_remote_dice(self, player: Player) -> Optional[int]:
        """检查是否有遥控骰子效果"""
        if player.player_id in self.active_effects:
            effects = self.active_effects[player.player_id]
            if "remote_dice" in effects:
                target = effects["remote_dice"]["target"]
                del effects["remote_dice"]
                if not effects:
                    del self.active_effects[player.player_id]
                return target
        return None
    
    def check_roadblock(self, player: Player) -> bool:
        """检查是否有路障效果"""
        if player.player_id in self.active_effects:
            effects = self.active_effects[player.player_id]
            if "roadblock" in effects:
                del effects["roadblock"]
                if not effects:
                    del self.active_effects[player.player_id]
                return True
        return False
    
    def check_double_rent(self, player: Player) -> bool:
        """检查是否有双倍收费效果"""
        if player.player_id in self.active_effects:
            effects = self.active_effects[player.player_id]
            if "double_rent" in effects:
                del effects["double_rent"]
                if not effects:
                    del self.active_effects[player.player_id]
                return True
        return False
    
    def check_gravity_lock(self, player: Player) -> Optional[int]:
        """检查是否有引力锁定效果"""
        if player.player_id in self.gravity_locked_players:
            lock_steps = self.gravity_locked_players[player.player_id]
            del self.gravity_locked_players[player.player_id]
            return lock_steps
        return None
    
    def get_available_items(self, player: Player) -> List[Dict[str, Any]]:
        """
        获取玩家可用的道具列表
        :param player: 玩家
        :return: 道具信息列表
        """
        items = []
        
        for item_type, count in player.items.items():
            if count > 0:
                if item_type in ITEM_PRICES:
                    can_use, _ = self._can_use_standard_item(player, item_type)
                    item_name = ITEM_NAMES[item_type]
                    item_desc = ITEM_DESCRIPTIONS[item_type]
                    item_price = ITEM_PRICES[item_type]
                elif item_type in SPACE_ITEM_PRICES:
                    can_use, _ = self._can_use_space_item(player, item_type, None)
                    item_name = SPACE_ITEM_NAMES[item_type]
                    item_desc = SPACE_ITEM_DESCRIPTIONS[item_type]
                    item_price = SPACE_ITEM_PRICES[item_type]
                else:
                    continue
                
                items.append({
                    "type": item_type,
                    "name": item_name,
                    "description": item_desc,
                    "count": count,
                    "price": item_price,
                    "can_use": can_use,
                })
        
        return items
    
    def get_shop_items(self, include_space: bool = True) -> List[Dict[str, Any]]:
        """
        获取商店可购买的道具列表
        :param include_space: 是否包含星际专属道具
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
        
        if include_space:
            for item_type, price in SPACE_ITEM_PRICES.items():
                items.append({
                    "type": item_type,
                    "name": SPACE_ITEM_NAMES[item_type],
                    "description": SPACE_ITEM_DESCRIPTIONS[item_type],
                    "price": price,
                })
        
        return items
    
    def to_dict(self) -> Dict[str, Any]:
        """
        序列化为字典（用于存档）
        :return: 字典表示
        """
        serializable_effects = {}
        for player_id, effects in self.active_effects.items():
            serializable_effects[player_id] = effects.copy()
        
        return {
            "active_effects": serializable_effects,
            "gravity_locked_players": self.gravity_locked_players.copy(),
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
        
        if "gravity_locked_players" in data:
            self.gravity_locked_players = {}
            for player_id, lock_steps in data["gravity_locked_players"].items():
                self.gravity_locked_players[int(player_id)] = lock_steps
