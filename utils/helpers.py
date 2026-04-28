import pygame
import random
import math
from typing import Tuple, List, Optional, Any

from config.constants import *


class Helpers:
    """通用工具类，提供各种辅助方法"""
    
    @staticmethod
    def draw_rounded_rect(surface: pygame.Surface, color: Tuple[int, int, int], 
                           rect: pygame.Rect, border_radius: int) -> None:
        """
        绘制圆角矩形
        :param surface: 绘制目标表面
        :param color: 颜色
        :param rect: 矩形区域
        :param border_radius: 圆角半径
        """
        if border_radius <= 0:
            pygame.draw.rect(surface, color, rect)
            return
        
        # 绘制四个圆角
        pygame.draw.circle(surface, color, (rect.left + border_radius, rect.top + border_radius), border_radius)
        pygame.draw.circle(surface, color, (rect.right - border_radius, rect.top + border_radius), border_radius)
        pygame.draw.circle(surface, color, (rect.left + border_radius, rect.bottom - border_radius), border_radius)
        pygame.draw.circle(surface, color, (rect.right - border_radius, rect.bottom - border_radius), border_radius)
        
        # 绘制中间矩形部分
        pygame.draw.rect(surface, color, (rect.left, rect.top + border_radius, rect.width, rect.height - 2 * border_radius))
        pygame.draw.rect(surface, color, (rect.left + border_radius, rect.top, rect.width - 2 * border_radius, rect.height))
    
    @staticmethod
    def draw_text(surface: pygame.Surface, text: str, font: pygame.font.Font, 
                  color: Tuple[int, int, int], x: int, y: int, 
                  center: bool = False, right: bool = False) -> pygame.Rect:
        """
        绘制文本
        :param surface: 绘制目标表面
        :param text: 文本内容
        :param font: 字体对象
        :param color: 颜色
        :param x: X坐标
        :param y: Y坐标
        :param center: 是否居中
        :param right: 是否右对齐
        :return: 文本的矩形区域
        """
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        
        if center:
            text_rect.center = (x, y)
        elif right:
            text_rect.right = x
            text_rect.y = y
        else:
            text_rect.topleft = (x, y)
        
        surface.blit(text_surface, text_rect)
        return text_rect
    
    @staticmethod
    def draw_text_wrap(surface: pygame.Surface, text: str, font: pygame.font.Font,
                       color: Tuple[int, int, int], rect: pygame.Rect, 
                       line_spacing: int = 5) -> int:
        """
        绘制自动换行的文本
        :param surface: 绘制目标表面
        :param text: 文本内容
        :param font: 字体对象
        :param color: 颜色
        :param rect: 文本区域
        :param line_spacing: 行间距
        :return: 实际绘制的高度
        """
        words = text.split(' ')
        lines = []
        current_line = ''
        
        for word in words:
            test_line = current_line + ' ' + word if current_line else word
            test_width = font.size(test_line)[0]
            
            if test_width <= rect.width:
                current_line = test_line
            else:
                lines.append(current_line)
                current_line = word
        
        if current_line:
            lines.append(current_line)
        
        y = rect.y
        line_height = font.get_height()
        
        for line in lines:
            text_surface = font.render(line, True, color)
            surface.blit(text_surface, (rect.x, y))
            y += line_height + line_spacing
        
        return y - rect.y
    
    @staticmethod
    def format_money(amount: int) -> str:
        """
        格式化金额显示
        :param amount: 金额数值
        :return: 格式化后的字符串，如 ¥15,000
        """
        return f"¥{amount:,}"
    
    @staticmethod
    def lerp(start: float, end: float, t: float) -> float:
        """
        线性插值
        :param start: 起始值
        :param end: 结束值
        :param t: 插值参数（0-1）
        :return: 插值结果
        """
        return start + (end - start) * t
    
    @staticmethod
    def ease_in_out(t: float) -> float:
        """
        缓动函数（先加速后减速）
        :param t: 时间参数（0-1）
        :return: 缓动后的值
        """
        return t * t * (3 - 2 * t)
    
    @staticmethod
    def ease_out(t: float) -> float:
        """
        缓动函数（减速）
        :param t: 时间参数（0-1）
        :return: 缓动后的值
        """
        return 1 - (1 - t) ** 3
    
    @staticmethod
    def ease_in(t: float) -> float:
        """
        缓动函数（加速）
        :param t: 时间参数（0-1）
        :return: 缓动后的值
        """
        return t ** 2
    
    @staticmethod
    def point_in_rect(point: Tuple[int, int], rect: pygame.Rect) -> bool:
        """
        检查点是否在矩形内
        :param point: 点坐标 (x, y)
        :param rect: 矩形
        :return: 是否在矩形内
        """
        return rect.collidepoint(point)
    
    @staticmethod
    def rects_overlap(rect1: pygame.Rect, rect2: pygame.Rect) -> bool:
        """
        检查两个矩形是否重叠
        :param rect1: 第一个矩形
        :param rect2: 第二个矩形
        :return: 是否重叠
        """
        return rect1.colliderect(rect2)
    
    @staticmethod
    def clamp(value: float, min_value: float, max_value: float) -> float:
        """
        将值限制在范围内
        :param value: 输入值
        :param min_value: 最小值
        :param max_value: 最大值
        :return: 限制后的值
        """
        return max(min_value, min(value, max_value))
    
    @staticmethod
    def distance(pos1: Tuple[float, float], pos2: Tuple[float, float]) -> float:
        """
        计算两点之间的距离
        :param pos1: 第一个点
        :param pos2: 第二个点
        :return: 距离
        """
        return math.hypot(pos1[0] - pos2[0], pos1[1] - pos2[1])
    
    @staticmethod
    def random_range(min_val: float, max_val: float) -> float:
        """
        生成指定范围内的随机数
        :param min_val: 最小值
        :param max_val: 最大值
        :return: 随机数
        """
        return random.uniform(min_val, max_val)
    
    @staticmethod
    def random_choice(choices: List[Any]) -> Any:
        """
        从列表中随机选择一个元素
        :param choices: 选择列表
        :return: 选中的元素
        """
        return random.choice(choices)
    
    @staticmethod
    def shuffle_list(lst: List[Any]) -> List[Any]:
        """
        打乱列表顺序
        :param lst: 原列表
        :return: 打乱后的新列表
        """
        shuffled = lst.copy()
        random.shuffle(shuffled)
        return shuffled
    
    @staticmethod
    def create_gradient(surface: pygame.Surface, color1: Tuple[int, int, int], 
                        color2: Tuple[int, int, int], vertical: bool = True) -> None:
        """
        在表面上创建渐变效果
        :param surface: 目标表面
        :param color1: 起始颜色
        :param color2: 结束颜色
        :param vertical: 是否垂直渐变
        """
        width, height = surface.get_size()
        
        if vertical:
            for y in range(height):
                ratio = y / height
                r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
                g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
                b = int(color1[2] * (1 - ratio) + color2[2] * ratio)
                pygame.draw.line(surface, (r, g, b), (0, y), (width, y))
        else:
            for x in range(width):
                ratio = x / width
                r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
                g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
                b = int(color1[2] * (1 - ratio) + color2[2] * ratio)
                pygame.draw.line(surface, (r, g, b), (x, 0), (x, height))
    
    @staticmethod
    def draw_button(surface: pygame.Surface, rect: pygame.Rect, text: str, 
                    font: pygame.font.Font, bg_color: Tuple[int, int, int], 
                    text_color: Tuple[int, int, int], border_color: Tuple[int, int, int] = None,
                    border_width: int = 2, border_radius: int = 10) -> None:
        """
        绘制按钮
        :param surface: 绘制目标表面
        :param rect: 按钮区域
        :param text: 按钮文本
        :param font: 字体
        :param bg_color: 背景色
        :param text_color: 文本颜色
        :param border_color: 边框颜色
        :param border_width: 边框宽度
        :param border_radius: 圆角半径
        """
        # 绘制背景
        Helpers.draw_rounded_rect(surface, bg_color, rect, border_radius)
        
        # 绘制边框
        if border_color:
            border_rect = rect.copy()
            for i in range(border_width):
                border_rect.inflate_ip(-2, -2)
                pygame.draw.rect(surface, border_color, border_rect, border_radius=border_radius)
        
        # 绘制文本
        Helpers.draw_text(surface, text, font, text_color, rect.centerx, rect.centery, center=True)
    
    @staticmethod
    def is_color_bright(color: Tuple[int, int, int]) -> bool:
        """
        判断颜色是否为亮色（用于决定文本颜色）
        :param color: RGB颜色
        :return: 是否为亮色
        """
        brightness = (color[0] * 299 + color[1] * 587 + color[2] * 114) / 1000
        return brightness > 128


class AnimationManager:
    """动画管理器，用于管理游戏中的各种动画效果"""
    
    def __init__(self):
        """初始化动画管理器"""
        self.animations = []
        self.float_texts = []
    
    def add_animation(self, animation: dict) -> None:
        """
        添加动画
        :param animation: 动画对象，包含 start_time, duration, update_func, complete_func
        """
        self.animations.append(animation)
    
    def add_float_text(self, text: str, pos: Tuple[int, int], color: Tuple[int, int, int], 
                       font: pygame.font.Font, duration: float = 2.0) -> None:
        """
        添加浮动文字动画
        :param text: 文字内容
        :param pos: 起始位置
        :param color: 颜色
        :param font: 字体
        :param duration: 持续时间（秒）
        """
        self.float_texts.append({
            'text': text,
            'x': pos[0],
            'y': pos[1],
            'start_y': pos[1],
            'color': color,
            'font': font,
            'start_time': pygame.time.get_ticks(),
            'duration': duration * 1000,  # 转换为毫秒
            'alpha': 255
        })
    
    def update(self, current_time: int) -> None:
        """
        更新所有动画
        :param current_time: 当前时间（毫秒）
        """
        # 更新普通动画
        completed = []
        for i, anim in enumerate(self.animations):
            elapsed = current_time - anim['start_time']
            progress = min(1.0, elapsed / anim['duration'])
            
            if 'update_func' in anim:
                anim['update_func'](progress)
            
            if progress >= 1.0:
                if 'complete_func' in anim:
                    anim['complete_func']()
                completed.append(i)
        
        # 移除已完成的动画
        for i in reversed(completed):
            del self.animations[i]
        
        # 更新浮动文字
        completed_float = []
        for i, ft in enumerate(self.float_texts):
            elapsed = current_time - ft['start_time']
            progress = elapsed / ft['duration']
            
            if progress >= 1.0:
                completed_float.append(i)
                continue
            
            # 更新位置（向上移动）
            ft['y'] = ft['start_y'] - progress * 50
            
            # 更新透明度（淡出）
            ft['alpha'] = int(255 * (1 - progress))
        
        # 移除已完成的浮动文字
        for i in reversed(completed_float):
            del self.float_texts[i]
    
    def draw(self, surface: pygame.Surface) -> None:
        """
        绘制所有动画元素
        :param surface: 目标表面
        """
        # 绘制浮动文字
        for ft in self.float_texts:
            text_surface = ft['font'].render(ft['text'], True, ft['color'])
            
            # 设置透明度
            if ft['alpha'] < 255:
                text_surface = text_surface.convert_alpha()
                text_surface.fill((255, 255, 255, ft['alpha']), special_flags=pygame.BLEND_RGBA_MULT)
            
            surface.blit(text_surface, (ft['x'], ft['y']))
    
    def is_animating(self) -> bool:
        """
        检查是否有动画正在进行
        :return: 是否有动画
        """
        return len(self.animations) > 0 or len(self.float_texts) > 0
    
    def clear_all(self) -> None:
        """清除所有动画"""
        self.animations.clear()
        self.float_texts.clear()
