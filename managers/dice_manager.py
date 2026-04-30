import random
import pygame
from typing import Tuple, Optional, Dict, Any

from config.constants import *


class DiceManager:
    """
    骰子管理器：管理双骰子的滚动、结果判断和动画
    支持：双倍骰子奖励、连续三次双倍入狱惩罚
    """
    
    def __init__(self):
        """初始化骰子管理器"""
        # 骰子结果
        self.dice1_value = 0
        self.dice2_value = 0
        
        # 动画状态
        self.is_rolling = False
        self.roll_start_time = 0
        self.roll_duration = 1000  # 动画持续时间（毫秒）
        
        # 动画帧数据
        self.anim_frame = 0
        self.anim_dice1 = 0
        self.anim_dice2 = 0
        
        # 双倍骰子计数
        self.double_count = 0
        self.last_roll_was_double = False
        
        # 遥控骰子支持
        self.remote_dice_target = None  # 遥控骰子目标点数
    
    def roll(self, fixed_values: Optional[Tuple[int, int]] = None, 
             dice_bias: Any = 0) -> Tuple[int, int, bool]:
        """
        掷骰子
        :param fixed_values: 固定值（用于遥控骰子）
        :param dice_bias: 骰子偏差类型（'low'表示低点数, 'random_offset'表示随机偏移）
        :return: (骰子1, 骰子2, 是否为双倍)
        """
        if fixed_values:
            self.dice1_value, self.dice2_value = fixed_values
        else:
            # 根据偏差类型生成骰子值
            if dice_bias == "low":
                # 雨天：低点数概率更高
                self.dice1_value = self._roll_low_dice()
                self.dice2_value = self._roll_low_dice()
            else:
                # 正常掷骰子
                self.dice1_value = random.randint(1, 6)
                self.dice2_value = random.randint(1, 6)
        
        is_double = self.dice1_value == self.dice2_value
        
        # 更新双倍计数
        if is_double:
            self.double_count += 1
            self.last_roll_was_double = True
        else:
            self.double_count = 0
            self.last_roll_was_double = False
        
        # 开始动画
        self.start_roll_animation()
        
        return (self.dice1_value, self.dice2_value, is_double)
    
    def _roll_low_dice(self) -> int:
        """
        掷低点数骰子（雨天效果）
        低点数（1-3）概率更高，高点数（5-6）概率降低
        :return: 骰子值（1-6）
        """
        # 权重：低点数权重更高
        # 1: 25%, 2: 25%, 3: 20%, 4: 15%, 5: 10%, 6: 5%
        weights = [5, 5, 4, 3, 2, 1]
        total = sum(weights)
        rand_val = random.randint(1, total)
        
        current_sum = 0
        for i, weight in enumerate(weights):
            current_sum += weight
            if rand_val <= current_sum:
                return i + 1
        
        return 1  # 默认返回1
    
    def apply_random_offset(self, steps: int) -> int:
        """
        应用随机偏移（大雾效果）
        :param steps: 原始步数
        :return: 偏移后的步数（最少1步，最多12步）
        """
        # 50%概率偏移
        if random.random() < 0.5:
            # 随机+1或-1
            offset = random.choice([-1, 1])
            new_steps = steps + offset
            # 确保步数在合理范围内（最少1步，最多12步）
            return max(1, min(12, new_steps))
        return steps
    
    def start_roll_animation(self) -> None:
        """开始掷骰子动画"""
        self.is_rolling = True
        self.roll_start_time = pygame.time.get_ticks()
        self.anim_frame = 0
    
    def update_animation(self, current_time: int) -> bool:
        """
        更新骰子动画
        :param current_time: 当前时间
        :return: 动画是否还在进行中
        """
        if not self.is_rolling:
            return False
        
        elapsed = current_time - self.roll_start_time
        progress = min(1.0, elapsed / self.roll_duration)
        
        # 每一帧更新动画骰子值（减速效果）
        frame_interval = max(20, int(200 * progress))  # 越来越慢
        
        if elapsed % frame_interval < 50:  # 大约每50毫秒更新一次
            self.anim_frame += 1
            # 动画期间随机显示数字
            self.anim_dice1 = random.randint(1, 6)
            self.anim_dice2 = random.randint(1, 6)
        
        # 动画结束
        if progress >= 1.0:
            self.is_rolling = False
            self.anim_dice1 = self.dice1_value
            self.anim_dice2 = self.dice2_value
            return False
        
        return True
    
    def get_total(self) -> int:
        """
        获取两个骰子的总点数
        :return: 总点数
        """
        return self.dice1_value + self.dice2_value
    
    def is_double(self) -> bool:
        """
        检查是否为双倍（两个骰子点数相同）
        :return: 是否为双倍
        """
        return self.dice1_value == self.dice2_value
    
    def get_double_count(self) -> int:
        """
        获取连续双倍次数
        :return: 连续双倍次数
        """
        return self.double_count
    
    def should_go_to_jail(self) -> bool:
        """
        检查是否应该因为连续三次双倍而入狱
        :return: 是否应该入狱
        """
        return self.double_count >= 3
    
    def reset_double_count(self) -> None:
        """重置双倍计数"""
        self.double_count = 0
        self.last_roll_was_double = False
    
    # ==================== 骰子绘制 ====================
    
    def draw_dice(self, surface: pygame.Surface, x: int, y: int, 
                  value: int, size: int = 60, 
                  bg_color: Tuple[int, int, int] = WHITE,
                  dot_color: Tuple[int, int, int] = BLACK) -> None:
        """
        绘制单个骰子
        :param surface: 绘制目标表面
        :param x: X坐标（左上角）
        :param y: Y坐标（左上角）
        :param value: 骰子点数（1-6）
        :param size: 骰子大小
        :param bg_color: 背景色
        :param dot_color: 点颜色
        """
        # 绘制骰子背景（圆角矩形）
        rect = pygame.Rect(x, y, size, size)
        border_radius = size // 6
        
        # 背景
        pygame.draw.rect(surface, bg_color, rect, border_radius=border_radius)
        
        # 边框
        pygame.draw.rect(surface, DARK_GRAY, rect, width=2, border_radius=border_radius)
        
        # 绘制点数
        dot_radius = size // 10
        center_x = x + size // 2
        center_y = y + size // 2
        
        # 各点的相对位置
        dot_positions = {
            1: [(center_x, center_y)],
            2: [(center_x - size//4, center_y - size//4), 
                (center_x + size//4, center_y + size//4)],
            3: [(center_x - size//4, center_y - size//4),
                (center_x, center_y),
                (center_x + size//4, center_y + size//4)],
            4: [(center_x - size//4, center_y - size//4),
                (center_x + size//4, center_y - size//4),
                (center_x - size//4, center_y + size//4),
                (center_x + size//4, center_y + size//4)],
            5: [(center_x - size//4, center_y - size//4),
                (center_x + size//4, center_y - size//4),
                (center_x, center_y),
                (center_x - size//4, center_y + size//4),
                (center_x + size//4, center_y + size//4)],
            6: [(center_x - size//4, center_y - size//4),
                (center_x + size//4, center_y - size//4),
                (center_x - size//4, center_y),
                (center_x + size//4, center_y),
                (center_x - size//4, center_y + size//4),
                (center_x + size//4, center_y + size//4)],
        }
        
        if value in dot_positions:
            for dot_x, dot_y in dot_positions[value]:
                pygame.draw.circle(surface, dot_color, (int(dot_x), int(dot_y)), dot_radius)
    
    def draw_both_dice(self, surface: pygame.Surface, x: int, y: int, 
                        spacing: int = 20, size: int = 60) -> None:
        """
        绘制两个骰子
        :param surface: 绘制目标表面
        :param x: X坐标（第一个骰子的左上角）
        :param y: Y坐标（第一个骰子的左上角）
        :param spacing: 两个骰子之间的间距
        :param size: 骰子大小
        """
        # 确定要显示的值（动画期间显示动画值，否则显示实际值）
        if self.is_rolling:
            val1, val2 = self.anim_dice1, self.anim_dice2
        else:
            val1, val2 = self.dice1_value, self.dice2_value
        
        # 绘制两个骰子
        self.draw_dice(surface, x, y, val1, size)
        self.draw_dice(surface, x + size + spacing, y, val2, size)
        
        # 如果是双倍，绘制高亮效果
        if not self.is_rolling and self.is_double():
            # 绘制闪烁的双倍指示
            font = pygame.font.Font(None, 24)
            text = font.render("双倍!", True, RED)
            text_x = x + size + spacing // 2
            text_y = y - 25
            surface.blit(text, (text_x, text_y))
    
    # ==================== 存档支持 ====================
    
    def to_dict(self) -> Dict[str, Any]:
        """
        序列化为字典（用于存档）
        :return: 字典表示
        """
        return {
            "dice1_value": self.dice1_value,
            "dice2_value": self.dice2_value,
            "double_count": self.double_count,
            "last_roll_was_double": self.last_roll_was_double,
        }
    
    def from_dict(self, data: Dict[str, Any]) -> None:
        """
        从字典反序列化（用于读档）
        :param data: 字典数据
        """
        self.dice1_value = data.get("dice1_value", 0)
        self.dice2_value = data.get("dice2_value", 0)
        self.double_count = data.get("double_count", 0)
        self.last_roll_was_double = data.get("last_roll_was_double", False)
