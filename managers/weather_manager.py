import random
from typing import Dict, Any, Optional
from enum import Enum

from config.constants import (
    WeatherType,
    WEATHER_CONFIG,
    WEATHER_CHANGE_PROBABILITY,
    WEATHER_INITIAL_WEIGHTS,
)


class WeatherManager:
    """
    天气管理器：管理游戏中的天气变化、效果和持续时间
    支持四种天气：晴天、雨天、大雾、暴风雪
    """
    
    def __init__(self):
        """初始化天气管理器"""
        # 当前天气
        self.current_weather: str = WeatherType.SUNNY
        
        # 天气持续回合数
        self.weather_duration: int = 0
        self.weather_remaining_turns: int = 0
        
        # 天气变化历史
        self.weather_history: list = []
        
        # 初始化天气
        self._initialize_weather()
    
    def _initialize_weather(self) -> None:
        """初始化天气"""
        # 默认从晴天开始
        self._set_weather(WeatherType.SUNNY)
    
    def _set_weather(self, weather_type: str) -> None:
        """
        设置天气
        :param weather_type: 天气类型
        """
        self.current_weather = weather_type
        
        # 从配置中获取持续时间范围
        config = WEATHER_CONFIG.get(weather_type, WEATHER_CONFIG[WeatherType.SUNNY])
        min_dur = config.get("min_duration", 2)
        max_dur = config.get("max_duration", 5)
        
        # 随机选择持续时间
        self.weather_duration = random.randint(min_dur, max_dur)
        self.weather_remaining_turns = self.weather_duration
        
        # 记录到历史
        self.weather_history.append({
            "weather": weather_type,
            "duration": self.weather_duration,
        })
    
    def _get_available_weathers(self, exclude_current: bool = True) -> list:
        """
        获取可用的天气列表
        :param exclude_current: 是否排除当前天气
        :return: 天气类型列表
        """
        available = list(WEATHER_CONFIG.keys())
        
        if exclude_current and len(available) > 1:
            available = [w for w in available if w != self.current_weather]
        
        return available
    
    def _weighted_random_weather(self, available_weathers: list) -> str:
        """
        按权重随机选择天气
        :param available_weathers: 可用天气列表
        :return: 选择的天气类型
        """
        # 根据可用天气筛选权重
        weights = {
            w: WEATHER_INITIAL_WEIGHTS.get(w, 10) 
            for w in available_weathers
        }
        
        # 计算总权重
        total_weight = sum(weights.values())
        
        # 随机选择
        rand_val = random.randint(1, total_weight)
        current_sum = 0
        
        for weather, weight in weights.items():
            current_sum += weight
            if rand_val <= current_sum:
                return weather
        
        # 默认返回第一个
        return available_weathers[0]
    
    def check_weather_change(self) -> tuple:
        """
        检查是否需要更换天气（在回合结束时调用）
        :return: (是否更换, 旧天气, 新天气)
        """
        old_weather = self.current_weather
        
        # 减少剩余回合
        if self.weather_remaining_turns > 0:
            self.weather_remaining_turns -= 1
        
        # 如果天气持续回合结束，或者有一定概率更换
        should_change = False
        
        if self.weather_remaining_turns <= 0:
            # 持续时间结束，必须更换
            should_change = True
        elif random.random() < WEATHER_CHANGE_PROBABILITY:
            # 有一定概率在持续时间内更换
            should_change = True
        
        if should_change:
            # 获取可用天气（排除当前天气）
            available = self._get_available_weathers(exclude_current=True)
            
            # 随机选择新天气
            new_weather = self._weighted_random_weather(available)
            
            # 设置新天气
            self._set_weather(new_weather)
            
            return (True, old_weather, new_weather)
        
        return (False, old_weather, old_weather)
    
    def get_current_weather(self) -> str:
        """
        获取当前天气
        :return: 天气类型
        """
        return self.current_weather
    
    def get_weather_config(self) -> Dict[str, Any]:
        """
        获取当前天气的配置
        :return: 天气配置字典
        """
        return WEATHER_CONFIG.get(self.current_weather, WEATHER_CONFIG[WeatherType.SUNNY])
    
    def get_weather_effects(self) -> Dict[str, Any]:
        """
        获取当前天气的效果配置
        :return: 效果字典
        """
        config = self.get_weather_config()
        return config.get("effects", {})
    
    def get_weather_name(self) -> str:
        """
        获取当前天气名称
        :return: 天气名称
        """
        config = self.get_weather_config()
        return config.get("name", "未知")
    
    def get_weather_icon(self) -> str:
        """
        获取当前天气图标
        :return: 天气图标字符串
        """
        config = self.get_weather_config()
        return config.get("icon", "?")
    
    def get_weather_description(self) -> str:
        """
        获取当前天气描述
        :return: 天气描述
        """
        config = self.get_weather_config()
        return config.get("description", "")
    
    def get_weather_colors(self) -> tuple:
        """
        获取当前天气的颜色配置
        :return: (背景色, 文字色)
        """
        config = self.get_weather_config()
        bg_color = config.get("bg_color", (255, 255, 255))
        text_color = config.get("text_color", (0, 0, 0))
        return (bg_color, text_color)
    
    def get_remaining_turns(self) -> int:
        """
        获取当前天气剩余回合数
        :return: 剩余回合数
        """
        return self.weather_remaining_turns
    
    # ==================== 天气效果判断方法 ====================
    
    def is_sunny(self) -> bool:
        """是否是晴天"""
        return self.current_weather == WeatherType.SUNNY
    
    def is_rainy(self) -> bool:
        """是否是雨天"""
        return self.current_weather == WeatherType.RAINY
    
    def is_foggy(self) -> bool:
        """是否是大雾"""
        return self.current_weather == WeatherType.FOGGY
    
    def is_blizzard(self) -> bool:
        """是否是暴风雪"""
        return self.current_weather == WeatherType.BLIZZARD
    
    def should_skip_turn(self) -> bool:
        """
        是否应该跳过本回合（暴风雪天气）
        :return: 是否跳过
        """
        effects = self.get_weather_effects()
        return effects.get("skip_turn", False)
    
    def get_rent_multiplier(self) -> float:
        """
        获取过路费倍数
        :return: 倍数
        """
        effects = self.get_weather_effects()
        return effects.get("rent_multiplier", 1.0)
    
    def get_property_cost_multiplier(self) -> float:
        """
        获取地产购买/升级费用倍数
        :return: 倍数
        """
        effects = self.get_weather_effects()
        return effects.get("property_cost_multiplier", 1.0)
    
    def get_item_fail_chance(self) -> float:
        """
        获取道具失效概率
        :return: 概率 (0-1)
        """
        effects = self.get_weather_effects()
        return effects.get("item_fail_chance", 0.0)
    
    def get_dice_bias(self) -> Any:
        """
        获取骰子偏差类型
        :return: 偏差类型 ('low', 'random_offset', 0)
        """
        effects = self.get_weather_effects()
        return effects.get("dice_bias", 0)
    
    # ==================== 存档支持 ====================
    
    def to_dict(self) -> Dict[str, Any]:
        """
        序列化为字典（用于存档）
        :return: 字典表示
        """
        return {
            "current_weather": self.current_weather,
            "weather_duration": self.weather_duration,
            "weather_remaining_turns": self.weather_remaining_turns,
            "weather_history": self.weather_history.copy() if len(self.weather_history) > 0 else [],
        }
    
    def from_dict(self, data: Dict[str, Any]) -> None:
        """
        从字典反序列化（用于读档）
        :param data: 字典数据
        """
        if "current_weather" in data:
            self.current_weather = data["current_weather"]
        if "weather_duration" in data:
            self.weather_duration = data["weather_duration"]
        if "weather_remaining_turns" in data:
            self.weather_remaining_turns = data["weather_remaining_turns"]
        if "weather_history" in data:
            self.weather_history = data["weather_history"].copy()
