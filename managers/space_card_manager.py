import random
import pygame
from typing import List, Dict, Any, Optional, Callable, Tuple
from enum import Enum

from config.constants import *
from config.space_card_data import (
    SPACE_CHANCE_CARDS, 
    SPACE_FATE_CARDS, 
    SPACE_RANDOM_EVENTS
)
from models.player import Player
from utils.helpers import Helpers


class SpaceCardType(Enum):
    """星际地图卡牌类型"""
    CHANCE = "chance"      # 星际寻宝卡
    FATE = "fate"          # 宇宙事件卡


class SpaceCardManager:
    """
    星际地图卡牌管理器：管理星际寻宝卡和宇宙事件卡的牌库、抽取、效果执行
    支持：洗牌、抽卡、卡牌效果执行、牌库管理
    """
    
    def __init__(self):
        """初始化星际地图卡牌管理器"""
        self.chance_deck: List[Dict[str, Any]] = []
        self.chance_discard: List[Dict[str, Any]] = []
        
        self.fate_deck: List[Dict[str, Any]] = []
        self.fate_discard: List[Dict[str, Any]] = []
        
        self.current_card: Optional[Dict[str, Any]] = None
        self.current_card_type: Optional[str] = None
        self.is_showing_card = False
        
        self._initialize_decks()
    
    def _initialize_decks(self) -> None:
        """初始化牌库"""
        self.chance_deck = SPACE_CHANCE_CARDS.copy()
        random.shuffle(self.chance_deck)
        self.chance_discard = []
        
        self.fate_deck = SPACE_FATE_CARDS.copy()
        random.shuffle(self.fate_deck)
        self.fate_discard = []
    
    def draw_chance_card(self) -> Dict[str, Any]:
        """
        抽取一张星际寻宝卡
        :return: 卡牌数据
        """
        if not self.chance_deck:
            self.chance_deck = self.chance_discard.copy()
            self.chance_discard = []
            random.shuffle(self.chance_deck)
        
        card = self.chance_deck.pop()
        self.chance_discard.append(card)
        
        self.current_card = card
        self.current_card_type = SpaceCardType.CHANCE
        self.is_showing_card = True
        
        return card
    
    def draw_fate_card(self, good_chance: Optional[float] = None) -> Dict[str, Any]:
        """
        抽取一张宇宙事件卡
        :param good_chance: 好事件概率（0-1），None表示使用默认牌库顺序
        :return: 卡牌数据
        """
        if good_chance is not None and 0 <= good_chance <= 1:
            return self._draw_fate_card_weighted(good_chance)
        
        if not self.fate_deck:
            self.fate_deck = self.fate_discard.copy()
            self.fate_discard = []
            random.shuffle(self.fate_deck)
        
        card = self.fate_deck.pop()
        self.fate_discard.append(card)
        
        self.current_card = card
        self.current_card_type = SpaceCardType.FATE
        self.is_showing_card = True
        
        return card
    
    def _draw_fate_card_weighted(self, good_chance: float) -> Dict[str, Any]:
        """
        加权随机抽取宇宙事件卡（用于节日期间）
        :param good_chance: 好事件概率
        :return: 卡牌数据
        """
        all_cards = SPACE_FATE_CARDS.copy()
        good_cards = [c for c in all_cards if c.get("is_good", False)]
        bad_cards = [c for c in all_cards if not c.get("is_good", False)]
        
        if random.random() < good_chance and good_cards:
            card = random.choice(good_cards).copy()
        elif bad_cards:
            card = random.choice(bad_cards).copy()
        else:
            card = random.choice(all_cards).copy()
        
        self.fate_discard.append(card)
        
        self.current_card = card
        self.current_card_type = SpaceCardType.FATE
        self.is_showing_card = True
        
        return card
    
    def draw_random_event(self) -> Dict[str, Any]:
        """
        抽取一个星际随机事件
        :return: 事件数据
        """
        event = random.choice(SPACE_RANDOM_EVENTS).copy()
        
        self.current_card = event
        self.current_card_type = "random"
        self.is_showing_card = True
        
        return event
    
    def hide_card(self) -> None:
        """隐藏当前卡牌"""
        self.is_showing_card = False
        self.current_card = None
    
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
        
        has_shield = current_player.has_shield
        
        if effect == "add_money":
            current_player.add_cash(value)
            result_message += f"获得 ¥{value}"
        
        elif effect == "lose_money":
            if has_shield:
                current_player.has_shield = False
                result_message += "护盾抵挡了损失！"
            else:
                if current_player.subtract_cash(value):
                    result_message += f"失去 ¥{value}"
                else:
                    needed = value - current_player.cash
                    if current_player.bank_deposit >= needed:
                        current_player.withdraw_from_bank(needed)
                        current_player.subtract_cash(value)
                        result_message += f"失去 ¥{value}（使用了银行存款）"
                    else:
                        result_message += f"无法支付 ¥{value}，需要变卖资产"
                        special_instruction = "need_sell_assets"
        
        elif effect == "add_item":
            item_type = value
            if isinstance(item_type, str):
                current_player.add_item(item_type, 1)
                item_name = ITEM_NAMES.get(item_type, SPACE_ITEM_NAMES.get(item_type, "道具"))
                result_message += f"获得 {item_name}"
        
        elif effect == "teleport":
            target_pos = value
            old_pos = current_player.position
            current_player.position = target_pos
            current_player.target_position = target_pos
            
            passed_start = target_pos < old_pos
            if passed_start and target_pos != 0:
                current_player.add_cash(PASS_START_REWARD)
                result_message += f"传送至位置{target_pos}，路过起点获得 ¥{PASS_START_REWARD}"
            else:
                result_message += f"传送至位置{target_pos}"
            
            special_instruction = "teleported"
        
        elif effect == "random_teleport":
            total_props = len(board_manager.board_data)
            target_pos = random.randint(0, total_props - 1)
            old_pos = current_player.position
            current_player.position = target_pos
            current_player.target_position = target_pos
            
            result_message += f"随机传送至位置{target_pos}"
            special_instruction = "teleported"
        
        elif effect == "move_forward":
            steps = value
            passed_start, new_pos = current_player.move_forward(steps)
            
            if passed_start:
                current_player.add_cash(PASS_START_REWARD)
                result_message += f"前进{steps}格至位置{new_pos}，路过起点获得 ¥{PASS_START_REWARD}"
            else:
                result_message += f"前进{steps}格至位置{new_pos}"
            
            special_instruction = "moved"
        
        elif effect == "move_back":
            steps = value
            new_pos = current_player.move_backward(steps)
            result_message += f"后退{steps}格至位置{new_pos}"
            special_instruction = "moved"
        
        elif effect == "go_to_jail":
            current_player.go_to_jail()
            result_message += "你被送入星际引力牢笼！"
            special_instruction = "go_to_jail"
        
        elif effect == "collect_from_all":
            amount = value
            total_collected = 0
            
            for player in all_players:
                if player.player_id != current_player.player_id and not player.is_bankrupt:
                    if player.subtract_cash(amount):
                        current_player.add_cash(amount)
                        total_collected += amount
            
            result_message += f"从每位玩家收取 ¥{amount}，共获得 ¥{total_collected}"
        
        elif effect == "pay_to_all":
            amount = value
            players_count = sum(1 for p in all_players 
                               if p.player_id != current_player.player_id and not p.is_bankrupt)
            total_payment = amount * players_count
            
            if has_shield:
                current_player.has_shield = False
                result_message += "护盾抵挡了支付！"
            else:
                if current_player.subtract_cash(total_payment):
                    for player in all_players:
                        if player.player_id != current_player.player_id and not p.is_bankrupt:
                            player.add_cash(amount)
                    result_message += f"向每位玩家支付 ¥{amount}，共支付 ¥{total_payment}"
                else:
                    result_message += f"无法支付 ¥{total_payment}，需要变卖资产"
                    special_instruction = "need_sell_assets"
        
        elif effect == "property_repair":
            per_property = value
            property_count = len(current_player.properties)
            total_cost = per_property * property_count
            
            if has_shield:
                current_player.has_shield = False
                result_message += "护盾抵挡了维修费用！"
            else:
                if current_player.subtract_cash(total_cost):
                    result_message += f"{property_count}处星球设施维修，共支付 ¥{total_cost}"
                else:
                    result_message += f"无法支付 ¥{total_cost}维修费，需要变卖资产"
                    special_instruction = "need_sell_assets"
        
        elif effect == "get_out_of_jail_free":
            current_player.add_item(ItemType.GET_OUT_OF_JAIL, 1)
            result_message += "获得一张星际免罪卡！"
        
        return (result_message, special_instruction)
    
    def get_chance_deck_count(self) -> int:
        """获取星际寻宝卡牌库剩余数量"""
        return len(self.chance_deck)
    
    def get_fate_deck_count(self) -> int:
        """获取宇宙事件卡牌库剩余数量"""
        return len(self.fate_deck)
    
    def get_chance_discard_count(self) -> int:
        """获取星际寻宝卡弃牌堆数量"""
        return len(self.chance_discard)
    
    def get_fate_discard_count(self) -> int:
        """获取宇宙事件卡弃牌堆数量"""
        return len(self.fate_discard)
    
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
        
        if card_type == SpaceCardType.CHANCE:
            bg_color = (200, 240, 255)
            title_color = CYAN
            title_text = "星际寻宝卡"
        elif card_type == SpaceCardType.FATE:
            bg_color = (255, 220, 220)
            title_color = RED
            title_text = "宇宙事件卡"
        else:
            bg_color = (255, 245, 200)
            title_color = ORANGE
            title_text = "星际随机事件"
        
        card_width = 400
        card_height = 300
        card_x = (screen_width - card_width) // 2
        card_y = (screen_height - card_height) // 2
        
        overlay = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        surface.blit(overlay, (0, 0))
        
        card_rect = pygame.Rect(card_x, card_y, card_width, card_height)
        Helpers.draw_rounded_rect(surface, bg_color, card_rect, 20)
        pygame.draw.rect(surface, BLACK, card_rect, width=3, border_radius=20)
        
        title_font = fonts.get("large", pygame.font.Font(None, 32))
        Helpers.draw_text(surface, title_text, title_font, title_color,
                         card_rect.centerx, card_y + 30, center=True)
        
        name_font = fonts.get("medium", pygame.font.Font(None, 24))
        Helpers.draw_text(surface, card.get("name", ""), name_font, BLACK,
                         card_rect.centerx, card_y + 70, center=True)
        
        desc_font = fonts.get("small", pygame.font.Font(None, 18))
        desc_rect = pygame.Rect(card_x + 30, card_y + 100, card_width - 60, 120)
        Helpers.draw_text_wrap(surface, card.get("description", ""), desc_font, BLACK, desc_rect)
        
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
        检查是否点击了卡牌区域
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
