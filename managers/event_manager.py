import random
from typing import Dict, Any, Optional, List
from enum import Enum

from config.constants import (
    EventType,
    FESTIVAL_CONFIG,
    EVENT_TRIGGER_PROBABILITY,
    NON_STACKABLE_WEATHERS,
)


class EventManager:
    """
    全局事件管理器：管理游戏中的节日等全局Buff事件
    目前支持：节日狂欢节
    """
    
    def __init__(self):
        """初始化全局事件管理器"""
        # 当前活动事件
        self.active_event: Optional[str] = None
        
        # 事件持续回合
        self.event_duration: int = 0
        self.event_remaining_turns: int = 0
        
        # 事件历史
        self.event_history: List[Dict[str, Any]] = []
        
        # 事件配置
        self.event_configs = {
            EventType.FESTIVAL: FESTIVAL_CONFIG,
        }
    
    def _can_trigger_event(self, weather_manager=None) -> bool:
        """
        检查是否可以触发事件
        :param weather_manager: 天气管理器（用于检查冲突天气）
        :return: 是否可以触发
        """
        # 如果已经有活动事件，不能触发新事件
        if self.active_event is not None:
            return False
        
        # 检查是否有冲突的天气（如暴风雪不能与事件叠加）
        if weather_manager is not None:
            current_weather = weather_manager.get_current_weather()
            if current_weather in NON_STACKABLE_WEATHERS:
                return False
        
        # 按概率检查
        return random.random() < EVENT_TRIGGER_PROBABILITY
    
    def _get_available_events(self) -> List[str]:
        """
        获取可用的事件列表
        :return: 事件类型列表
        """
        return list(self.event_configs.keys())
    
    def _select_random_event(self) -> str:
        """
        随机选择一个事件
        :return: 事件类型
        """
        available = self._get_available_events()
        return random.choice(available)
    
    def _set_event(self, event_type: str) -> None:
        """
        设置活动事件
        :param event_type: 事件类型
        """
        self.active_event = event_type
        
        # 从配置中获取持续时间
        config = self.event_configs.get(event_type, {})
        self.event_duration = config.get("duration", 3)
        self.event_remaining_turns = self.event_duration
        
        # 记录到历史
        self.event_history.append({
            "event": event_type,
            "duration": self.event_duration,
        })
    
    def check_event_trigger(self, weather_manager=None) -> tuple:
        """
        检查是否需要触发新事件（在回合开始/结束时调用）
        :param weather_manager: 天气管理器
        :return: (是否触发, 事件类型)
        """
        # 减少现有事件的剩余回合
        if self.active_event is not None and self.event_remaining_turns > 0:
            self.event_remaining_turns -= 1
            
            # 检查事件是否结束
            if self.event_remaining_turns <= 0:
                ended_event = self.active_event
                self.active_event = None
                return (False, ended_event)  # 事件结束
        
        # 检查是否可以触发新事件
        if self._can_trigger_event(weather_manager):
            event_type = self._select_random_event()
            self._set_event(event_type)
            return (True, event_type)
        
        return (False, self.active_event)
    
    def has_active_event(self) -> bool:
        """
        检查是否有活动的事件
        :return: 是否有活动事件
        """
        return self.active_event is not None
    
    def get_active_event(self) -> Optional[str]:
        """
        获取当前活动的事件
        :return: 事件类型或None
        """
        return self.active_event
    
    def get_event_config(self) -> Dict[str, Any]:
        """
        获取当前活动事件的配置
        :return: 配置字典
        """
        if self.active_event is None:
            return {}
        return self.event_configs.get(self.active_event, {})
    
    def get_event_effects(self) -> Dict[str, Any]:
        """
        获取当前活动事件的效果配置
        :return: 效果字典
        """
        config = self.get_event_config()
        return config.get("effects", {})
    
    def get_event_name(self) -> str:
        """
        获取当前事件名称
        :return: 事件名称
        """
        config = self.get_event_config()
        return config.get("name", "")
    
    def get_event_icon(self) -> str:
        """
        获取当前事件图标
        :return: 事件图标
        """
        config = self.get_event_config()
        return config.get("icon", "?")
    
    def get_event_description(self) -> str:
        """
        获取当前事件描述
        :return: 事件描述
        """
        config = self.get_event_config()
        return config.get("description", "")
    
    def get_event_colors(self) -> tuple:
        """
        获取当前事件的颜色配置
        :return: (背景色, 文字色)
        """
        config = self.get_event_config()
        bg_color = config.get("bg_color", (255, 255, 255))
        text_color = config.get("text_color", (0, 0, 0))
        return (bg_color, text_color)
    
    def get_event_remaining_turns(self) -> int:
        """
        获取当前事件剩余回合数
        :return: 剩余回合数
        """
        return self.event_remaining_turns
    
    # ==================== 事件效果判断方法 ====================
    
    def is_festival(self) -> bool:
        """是否是节日事件"""
        return self.active_event == EventType.FESTIVAL
    
    def get_rent_multiplier(self) -> float:
        """
        获取过路费倍数（节日期间翻倍）
        :return: 倍数
        """
        effects = self.get_event_effects()
        return effects.get("rent_multiplier", 1.0)
    
    def get_item_discount(self) -> float:
        """
        获取道具折扣系数
        :return: 折扣系数（0-1），1表示不打折
        """
        effects = self.get_event_effects()
        return effects.get("item_discount", 1.0)
    
    def get_fate_card_good_chance(self) -> float:
        """
        获取命运卡好事件概率
        :return: 概率 (0-1)
        """
        effects = self.get_event_effects()
        return effects.get("fate_card_good_chance", 0.5)
    
    # ==================== 组合效果方法（天气+事件） ====================
    
    def get_combined_rent_multiplier(self, weather_manager=None) -> float:
        """
        获取组合的过路费倍数（天气+事件）
        :param weather_manager: 天气管理器
        :return: 组合倍数
        """
        multiplier = 1.0
        
        # 天气效果
        if weather_manager is not None:
            multiplier *= weather_manager.get_rent_multiplier()
        
        # 事件效果
        if self.has_active_event():
            multiplier *= self.get_rent_multiplier()
        
        return multiplier
    
    def get_combined_property_cost_multiplier(self, weather_manager=None) -> float:
        """
        获取组合的地产购买/升级费用倍数（天气+事件）
        :param weather_manager: 天气管理器
        :return: 组合倍数
        """
        multiplier = 1.0
        
        # 天气效果
        if weather_manager is not None:
            multiplier *= weather_manager.get_property_cost_multiplier()
        
        # 事件目前不影响购买费用
        return multiplier
    
    def get_combined_item_price(self, base_price: int, weather_manager=None) -> int:
        """
        获取组合的道具价格（考虑折扣）
        :param base_price: 基础价格
        :param weather_manager: 天气管理器
        :return: 最终价格
        """
        price = base_price
        
        # 事件折扣（节日打折）
        if self.has_active_event():
            discount = self.get_item_discount()
            price = int(price * discount)
        
        # 天气目前不影响道具价格
        return max(1, price)  # 确保价格至少为1
    
    # ==================== 存档支持 ====================
    
    def to_dict(self) -> Dict[str, Any]:
        """
        序列化为字典（用于存档）
        :return: 字典表示
        """
        return {
            "active_event": self.active_event,
            "event_duration": self.event_duration,
            "event_remaining_turns": self.event_remaining_turns,
            "event_history": self.event_history.copy() if len(self.event_history) > 0 else [],
        }
    
    def from_dict(self, data: Dict[str, Any]) -> None:
        """
        从字典反序列化（用于读档）
        :param data: 字典数据
        """
        if "active_event" in data:
            self.active_event = data["active_event"]
        if "event_duration" in data:
            self.event_duration = data["event_duration"]
        if "event_remaining_turns" in data:
            self.event_remaining_turns = data["event_remaining_turns"]
        if "event_history" in data:
            self.event_history = data["event_history"].copy()
