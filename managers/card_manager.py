import random
import pygame
from typing import List, Dict, Any, Optional, Callable, Tuple
from enum import Enum

from config.constants import *
from config.card_data import CHANCE_CARDS, FATE_CARDS, RANDOM_EVENTS
from models.player import Player
from utils.helpers import Helpers


class CardType(Enum):
    """卡牌类型"""
    CHANCE = "chance"      # 机会卡
    FATE = "fate"          # 命运卡


class CardManager:
    """
    卡牌管理器：管理机会卡和命运卡的牌库、抽取、效果执行
    支持：洗牌、抽卡、卡牌效果执行、牌库管理
    """
    
    def __init__(self):
        """初始化卡牌管理器"""
        # 机会卡牌库
        self.chance_deck: List[Dict[str, Any]] = []
        self.chance_discard: List[Dict[str, Any]] = []
        
        # 命运卡牌库
        self.fate_deck: List[Dict[str, Any]] = []
        self.fate_discard: List[Dict[str, Any]] = []
        
        # 当前显示的卡牌（用于UI）
        self.current_card: Optional[Dict[str, Any]] = None
        self.current_card_type: Optional[str] = None
        self.is_showing_card = False
        
        # 初始化牌库
        self._initialize_decks()
    
    def _initialize_decks(self) -> None:
        """初始化牌库"""
        # 机会卡
        self.chance_deck = CHANCE_CARDS.copy()
        random.shuffle(self.chance_deck)
        self.chance_discard = []
        
        # 命运卡
        self.fate_deck = FATE_CARDS.copy()
        random.shuffle(self.fate_deck)
        self.fate_discard = []
    
    # ==================== 抽卡操作 ====================
    
    def draw_chance_card(self) -> Dict[str, Any]:
        """
        抽取一张机会卡
        :return: 卡牌数据
        """
        # 如果牌库空了，使用弃牌堆重新洗牌
        if not self.chance_deck:
            self.chance_deck = self.chance_discard.copy()
            self.chance_discard = []
            random.shuffle(self.chance_deck)
        
        card = self.chance_deck.pop()
        self.chance_discard.append(card)
        
        self.current_card = card
        self.current_card_type = CardType.CHANCE
        self.is_showing_card = True
        
        return card
    
    def draw_fate_card(self, good_chance: Optional[float] = None) -> Dict[str, Any]:
        """
        抽取一张命运卡
        :param good_chance: 好事件概率（0-1），None表示使用默认牌库顺序
        :return: 卡牌数据
        """
        # 如果指定了好事件概率，使用加权随机
        if good_chance is not None and 0 <= good_chance <= 1:
            return self._draw_fate_card_weighted(good_chance)
        
        # 否则使用默认牌库顺序
        # 如果牌库空了，使用弃牌堆重新洗牌
        if not self.fate_deck:
            self.fate_deck = self.fate_discard.copy()
            self.fate_discard = []
            random.shuffle(self.fate_deck)
        
        card = self.fate_deck.pop()
        self.fate_discard.append(card)
        
        self.current_card = card
        self.current_card_type = CardType.FATE
        self.is_showing_card = True
        
        return card
    
    def _draw_fate_card_weighted(self, good_chance: float) -> Dict[str, Any]:
        """
        加权随机抽取命运卡（用于节日期间）
        :param good_chance: 好事件概率
        :return: 卡牌数据
        """
        # 获取所有好事件和坏事件
        all_cards = FATE_CARDS.copy()
        good_cards = [c for c in all_cards if c.get("is_good", False)]
        bad_cards = [c for c in all_cards if not c.get("is_good", False)]
        
        # 根据概率选择好事件或坏事件
        if random.random() < good_chance and good_cards:
            # 选择好事件
            card = random.choice(good_cards).copy()
        elif bad_cards:
            # 选择坏事件
            card = random.choice(bad_cards).copy()
        else:
            # 备选：从全卡池中随机选择
            card = random.choice(all_cards).copy()
        
        # 记录到弃牌堆（模拟使用）
        self.fate_discard.append(card)
        
        self.current_card = card
        self.current_card_type = CardType.FATE
        self.is_showing_card = True
        
        return card
    
    def draw_random_event(self) -> Dict[str, Any]:
        """
        抽取一个随机事件
        :return: 事件数据
        """
        event = random.choice(RANDOM_EVENTS).copy()
        
        self.current_card = event
        self.current_card_type = "random"
        self.is_showing_card = True
        
        return event
    
    def hide_card(self) -> None:
        """隐藏当前卡牌"""
        self.is_showing_card = False
        self.current_card = None
    
    # ==================== 卡牌效果执行 ====================
    
    def execute_card_effect(self, card: Dict[str, Any], current_player: Player, 
                            all_players: List[Player], board_manager) -> Tuple[str, str]:
        """
        执行卡牌效果
        :param card: 卡牌数据
        :param current_player: 当前玩家
        :param all_players: 所有玩家列表
        :param board_manager: 棋盘管理器
        :return: (结果消息, 特殊指令)
        """
        effect = card.get("effect", "")
        value = card.get("value", 0)
        name = card.get("name", "")
        description = card.get("description", "")
        
        result_message = f"{name}: {description}\n"
        special_instruction = ""
        
        # 处理护盾效果
        has_shield = current_player.has_shield
        
        if effect == "add_money":
            # 增加资金
            current_player.add_cash(value)
            result_message += f"获得 ¥{value}"
        
        elif effect == "lose_money":
            # 减少资金
            if has_shield:
                current_player.has_shield = False
                result_message += "护盾抵挡了损失！"
            else:
                if current_player.subtract_cash(value):
                    result_message += f"失去 ¥{value}"
                else:
                    # 现金不足，尝试从银行取款
                    needed = value - current_player.cash
                    if current_player.bank_deposit >= needed:
                        current_player.withdraw_from_bank(needed)
                        current_player.subtract_cash(value)
                        result_message += f"失去 ¥{value}（使用了银行存款）"
                    else:
                        result_message += f"无法支付 ¥{value}，需要变卖资产"
                        special_instruction = "need_sell_assets"
        
        elif effect == "teleport":
            # 传送到指定位置
            target_pos = value
            old_pos = current_player.position
            current_player.position = target_pos
            current_player.target_position = target_pos
            
            # 检查是否路过起点
            passed_start = target_pos < old_pos
            if passed_start and target_pos != 0:
                current_player.add_cash(PASS_START_REWARD)
                result_message += f"传送至位置{target_pos}，路过起点获得 ¥{PASS_START_REWARD}"
            else:
                result_message += f"传送至位置{target_pos}"
            
            special_instruction = "teleported"
        
        elif effect == "move_forward":
            # 前进指定格数
            steps = value
            passed_start, new_pos = current_player.move_forward(steps)
            
            if passed_start:
                current_player.add_cash(PASS_START_REWARD)
                result_message += f"前进{steps}格至位置{new_pos}，路过起点获得 ¥{PASS_START_REWARD}"
            else:
                result_message += f"前进{steps}格至位置{new_pos}"
            
            special_instruction = "moved"
        
        elif effect == "move_back":
            # 后退指定格数
            steps = value
            new_pos = current_player.move_backward(steps)
            result_message += f"后退{steps}格至位置{new_pos}"
            special_instruction = "moved"
        
        elif effect == "go_to_jail":
            # 进入监狱
            current_player.go_to_jail()
            result_message += "你被送入监狱！"
            special_instruction = "go_to_jail"
        
        elif effect == "collect_from_all":
            # 向所有玩家收取
            amount = value
            total_collected = 0
            
            for player in all_players:
                if player.player_id != current_player.player_id and not player.is_bankrupt:
                    if player.subtract_cash(amount):
                        current_player.add_cash(amount)
                        total_collected += amount
            
            result_message += f"从每位玩家收取 ¥{amount}，共获得 ¥{total_collected}"
        
        elif effect == "pay_to_all":
            # 向所有玩家支付
            amount = value
            players_count = sum(1 for p in all_players 
                               if p.player_id != current_player.player_id and not p.is_bankrupt)
            total_payment = amount * players_count
            
            if has_shield:
                current_player.has_shield = False
                result_message += "护盾抵挡了支付！"
            else:
                if current_player.subtract_cash(total_payment):
                    # 分配给其他玩家
                    for player in all_players:
                        if player.player_id != current_player.player_id and not player.is_bankrupt:
                            player.add_cash(amount)
                    result_message += f"向每位玩家支付 ¥{amount}，共支付 ¥{total_payment}"
                else:
                    result_message += f"无法支付 ¥{total_payment}，需要变卖资产"
                    special_instruction = "need_sell_assets"
        
        elif effect == "property_repair":
            # 房产维修费用
            per_property = value
            property_count = len(current_player.properties)
            total_cost = per_property * property_count
            
            if has_shield:
                current_player.has_shield = False
                result_message += "护盾抵挡了维修费用！"
            else:
                if current_player.subtract_cash(total_cost):
                    result_message += f"{property_count}处房产维修，共支付 ¥{total_cost}"
                else:
                    result_message += f"无法支付 ¥{total_cost}维修费，需要变卖资产"
                    special_instruction = "need_sell_assets"
        
        elif effect == "get_out_of_jail_free":
            # 获得免罪卡
            current_player.add_item(ItemType.GET_OUT_OF_JAIL, 1)
            result_message += "获得一张免罪卡！"
        
        return (result_message, special_instruction)
    
    # ==================== 牌库状态 ====================
    
    def get_chance_deck_count(self) -> int:
        """获取机会卡牌库剩余数量"""
        return len(self.chance_deck)
    
    def get_fate_deck_count(self) -> int:
        """获取命运卡牌库剩余数量"""
        return len(self.fate_deck)
    
    def get_chance_discard_count(self) -> int:
        """获取机会卡弃牌堆数量"""
        return len(self.chance_discard)
    
    def get_fate_discard_count(self) -> int:
        """获取命运卡弃牌堆数量"""
        return len(self.fate_discard)
    
    # ==================== 渲染 ====================
    
    def draw_card_display(self, surface: pygame.Surface, fonts: Dict[str, pygame.font.Font],
                          screen_width: int, screen_height: int) -> None:
        """
        绘制卡牌显示弹窗
        :param surface: 绘制目标表面
        :param fonts: 字体字典
        :param screen_width: 屏幕宽度
        :param screen_height: 屏幕高度
        """
        if not self.is_showing_card or not self.current_card:
            return
        
        card = self.current_card
        card_type = self.current_card_type
        
        # 确定卡牌背景色
        if card_type == CardType.CHANCE:
            bg_color = (200, 220, 255)  # 浅蓝色
            title_color = BLUE
            title_text = "机会卡"
        elif card_type == CardType.FATE:
            bg_color = (255, 200, 200)  # 浅红色
            title_color = RED
            title_text = "命运卡"
        else:
            bg_color = (255, 240, 200)  # 浅黄色
            title_color = ORANGE
            title_text = "随机事件"
        
        # 卡牌尺寸
        card_width = 400
        card_height = 300
        card_x = (screen_width - card_width) // 2
        card_y = (screen_height - card_height) // 2
        
        # 绘制半透明遮罩
        overlay = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))  # 半透明黑色
        surface.blit(overlay, (0, 0))
        
        # 绘制卡牌背景
        card_rect = pygame.Rect(card_x, card_y, card_width, card_height)
        Helpers.draw_rounded_rect(surface, bg_color, card_rect, 20)
        pygame.draw.rect(surface, BLACK, card_rect, width=3, border_radius=20)
        
        # 绘制标题
        title_font = fonts.get("large", pygame.font.Font(None, 32))
        Helpers.draw_text(surface, title_text, title_font, title_color,
                         card_rect.centerx, card_y + 30, center=True)
        
        # 绘制卡牌名称
        name_font = fonts.get("medium", pygame.font.Font(None, 24))
        Helpers.draw_text(surface, card.get("name", ""), name_font, BLACK,
                         card_rect.centerx, card_y + 70, center=True)
        
        # 绘制描述文字（自动换行）
        desc_font = fonts.get("small", pygame.font.Font(None, 18))
        desc_rect = pygame.Rect(card_x + 30, card_y + 100, card_width - 60, 120)
        Helpers.draw_text_wrap(surface, card.get("description", ""), desc_font, BLACK, desc_rect)
        
        # 绘制确认按钮
        button_width = 120
        button_height = 40
        button_x = card_rect.centerx - button_width // 2
        button_y = card_y + card_height - 60
        button_rect = pygame.Rect(button_x, button_y, button_width, button_height)
        
        Helpers.draw_button(surface, button_rect, "确定", name_font, 
                           GREEN, WHITE, BLACK, 2, 10)
    
    def is_card_clicked(self, mouse_pos: Tuple[int, int], 
                        screen_width: int, screen_height: int) -> bool:
        """
        检查是否点击了卡牌区域（用于关闭卡牌）
        :param mouse_pos: 鼠标位置
        :param screen_width: 屏幕宽度
        :param screen_height: 屏幕高度
        :return: 是否点击了确认按钮
        """
        if not self.is_showing_card:
            return False
        
        card_width = 400
        card_height = 300
        card_x = (screen_width - card_width) // 2
        card_y = (screen_height - card_height) // 2
        
        button_width = 120
        button_height = 40
        button_x = card_x + (card_width - button_width) // 2
        button_y = card_y + card_height - 60
        
        button_rect = pygame.Rect(button_x, button_y, button_width, button_height)
        
        return button_rect.collidepoint(mouse_pos)
    
    # ==================== 存档支持 ====================
    
    def to_dict(self) -> Dict[str, Any]:
        """
        序列化为字典（用于存档）
        :return: 字典表示
        """
        return {
            "chance_deck": self.chance_deck.copy(),
            "chance_discard": self.chance_discard.copy(),
            "fate_deck": self.fate_deck.copy(),
            "fate_discard": self.fate_discard.copy(),
        }
    
    def from_dict(self, data: Dict[str, Any]) -> None:
        """
        从字典反序列化（用于读档）
        :param data: 字典数据
        """
        if "chance_deck" in data:
            self.chance_deck = data["chance_deck"].copy()
        if "chance_discard" in data:
            self.chance_discard = data["chance_discard"].copy()
        if "fate_deck" in data:
            self.fate_deck = data["fate_deck"].copy()
        if "fate_discard" in data:
            self.fate_discard = data["fate_discard"].copy()
