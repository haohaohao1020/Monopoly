import pygame
import math
from typing import List, Dict, Any, Optional, Tuple, Callable
from enum import Enum

from config.constants import *
from config.board_data import BOARD_DATA
from models.player import Player
from managers.board_manager import BoardManager
from managers.dice_manager import DiceManager
from managers.card_manager import CardManager
from utils.helpers import Helpers, AnimationManager


class UIState(Enum):
    """UI状态枚举"""
    MAIN_MENU = "main_menu"
    PLAYER_SELECT = "player_select"
    GAMEPLAY = "gameplay"
    PAUSE = "pause"
    VICTORY = "victory"
    BANKRUPTCY = "bankruptcy"


class Button:
    """按钮组件"""
    
    def __init__(self, x: int, y: int, width: int, height: int, 
                 text: str, callback: Optional[Callable] = None,
                 bg_color: Tuple[int, int, int] = LIGHT_GRAY,
                 text_color: Tuple[int, int, int] = BLACK,
                 border_color: Tuple[int, int, int] = BLACK):
        """
        初始化按钮
        :param x: X坐标
        :param y: Y坐标
        :param width: 宽度
        :param height: 高度
        :param text: 按钮文本
        :param callback: 点击回调
        :param bg_color: 背景色
        :param text_color: 文本颜色
        :param border_color: 边框颜色
        """
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.callback = callback
        self.bg_color = bg_color
        self.text_color = text_color
        self.border_color = border_color
        self.hovered = False
        self.enabled = True
    
    def handle_event(self, event: pygame.event.Event) -> bool:
        """
        处理事件
        :param event: Pygame事件
        :return: 是否处理了事件
        """
        if not self.enabled:
            return False
        
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
            return False
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                if self.callback:
                    self.callback()
                return True
        
        return False
    
    def draw(self, surface: pygame.Surface, font: pygame.font.Font) -> None:
        """
        绘制按钮
        :param surface: 绘制目标表面
        :param font: 字体
        """
        # 悬停效果
        if self.hovered and self.enabled:
            bg_color = tuple(min(255, c + 30) for c in self.bg_color)
        elif not self.enabled:
            bg_color = GRAY
        else:
            bg_color = self.bg_color
        
        # 绘制按钮
        Helpers.draw_rounded_rect(surface, bg_color, self.rect, 10)
        
        if self.border_color:
            pygame.draw.rect(surface, self.border_color, self.rect, width=2, border_radius=10)
        
        # 绘制文本
        Helpers.draw_text(surface, self.text, font, self.text_color,
                         self.rect.centerx, self.rect.centery, center=True)


class UIManager:
    """
    UI管理器：管理所有界面元素、菜单、按钮、信息面板等
    """
    
    def __init__(self, screen_width: int, screen_height: int):
        """
        初始化UI管理器
        :param screen_width: 屏幕宽度
        :param screen_height: 屏幕高度
        """
        self.screen_width = screen_width
        self.screen_height = screen_height
        
        # 当前UI状态
        self.current_state = UIState.MAIN_MENU
        
        # 按钮集合（按状态分组）
        self.buttons: Dict[str, List[Button]] = {
            "main_menu": [],
            "player_select": [],
            "gameplay": [],
            "pause": [],
            "victory": [],
        }
        
        # 字体
        self.fonts: Dict[str, pygame.font.Font] = {}
        self._initialize_fonts()
        
        # 动画管理器
        self.animation_manager = AnimationManager()
        
        # UI元素位置
        self._calculate_ui_positions()
        
        # 回调函数
        self.callbacks: Dict[str, Callable] = {}
        
        # 临时消息
        self.temporary_message: Optional[Dict[str, Any]] = None
    
    def _initialize_fonts(self) -> None:
        """初始化字体"""
        # 尝试加载系统中文字体，如果失败使用默认字体
        try:
            # Windows系统常用中文字体
            font_names = ["msyh", "simhei", "simsun", "microsoftyahei"]
            font_loaded = False
            
            for font_name in font_names:
                try:
                    self.fonts["small"] = pygame.font.SysFont(font_name, FONT_SMALL)
                    self.fonts["medium"] = pygame.font.SysFont(font_name, FONT_MEDIUM)
                    self.fonts["large"] = pygame.font.SysFont(font_name, FONT_LARGE)
                    self.fonts["title"] = pygame.font.SysFont(font_name, FONT_TITLE)
                    font_loaded = True
                    break
                except:
                    continue
            
            if not font_loaded:
                raise Exception("No Chinese font found")
                
        except:
            # 回退到默认字体
            self.fonts["small"] = pygame.font.Font(None, FONT_SMALL)
            self.fonts["medium"] = pygame.font.Font(None, FONT_MEDIUM)
            self.fonts["large"] = pygame.font.Font(None, FONT_LARGE)
            self.fonts["title"] = pygame.font.Font(None, FONT_TITLE)
    
    def _calculate_ui_positions(self) -> None:
        """计算UI元素位置"""
        # 侧边信息面板
        self.sidebar_x = BOARD_X + BOARD_OUTER_WIDTH + 20
        self.sidebar_y = BOARD_Y
        self.sidebar_width = self.screen_width - self.sidebar_x - 20
        self.sidebar_height = BOARD_OUTER_HEIGHT
        
        # 骰子区域
        self.dice_x = self.sidebar_x
        self.dice_y = self.sidebar_y
        self.dice_size = 50
        
        # 按钮区域
        self.button_area_x = self.sidebar_x
        self.button_area_y = self.sidebar_y + 150
        self.button_width = 150
        self.button_height = 40
        self.button_spacing = 15
    
    # ==================== 主菜单 ====================
    
    def create_main_menu_buttons(self) -> None:
        """创建主菜单按钮"""
        center_x = self.screen_width // 2
        center_y = self.screen_height // 2
        
        button_width = 200
        button_height = 50
        spacing = 20
        
        start_y = center_y - 100
        
        # 开始游戏按钮
        self.buttons["main_menu"].append(Button(
            center_x - button_width // 2, start_y,
            button_width, button_height,
            "开始游戏",
            bg_color=GREEN,
            text_color=WHITE
        ))
        
        # 读取存档按钮
        self.buttons["main_menu"].append(Button(
            center_x - button_width // 2, start_y + button_height + spacing,
            button_width, button_height,
            "读取存档",
            bg_color=BLUE,
            text_color=WHITE
        ))
        
        # 退出游戏按钮
        self.buttons["main_menu"].append(Button(
            center_x - button_width // 2, start_y + (button_height + spacing) * 2,
            button_width, button_height,
            "退出游戏",
            bg_color=RED,
            text_color=WHITE
        ))
    
    def draw_main_menu(self, surface: pygame.Surface) -> None:
        """
        绘制主菜单
        :param surface: 绘制目标表面
        """
        # 背景渐变
        background_rect = pygame.Rect(0, 0, self.screen_width, self.screen_height)
        Helpers.create_gradient(surface, (50, 100, 150), (20, 40, 80))
        
        # 标题
        title_font = self.fonts["title"]
        title_text = "大富翁 - 中国城市版"
        title_surface = title_font.render(title_text, True, GOLD)
        title_rect = title_surface.get_rect(center=(self.screen_width // 2, 150))
        surface.blit(title_surface, title_rect)
        
        # 副标题
        subtitle_font = self.fonts["medium"]
        subtitle_text = "2-4人经典策略游戏"
        subtitle_surface = subtitle_font.render(subtitle_text, True, WHITE)
        subtitle_rect = subtitle_surface.get_rect(center=(self.screen_width // 2, 200))
        surface.blit(subtitle_surface, subtitle_rect)
        
        # 绘制按钮
        for button in self.buttons["main_menu"]:
            button.draw(surface, self.fonts["medium"])
    
    # ==================== 玩家选择界面 ====================
    
    def create_player_select_buttons(self) -> None:
        """创建玩家选择按钮"""
        # 这部分会在游戏核心中动态创建
        pass
    
    # ==================== 游戏界面 ====================
    
    def create_gameplay_buttons(self) -> None:
        """创建游戏界面按钮"""
        x = self.button_area_x
        y = self.button_area_y
        
        # 掷骰子按钮
        self.buttons["gameplay"].append(Button(
            x, y, self.button_width, self.button_height,
            "掷骰子",
            bg_color=GREEN,
            text_color=WHITE
        ))
        
        # 结束回合按钮
        self.buttons["gameplay"].append(Button(
            x, y + self.button_height + self.button_spacing,
            self.button_width, self.button_height,
            "结束回合",
            bg_color=ORANGE,
            text_color=WHITE
        ))
        
        # 存款按钮
        self.buttons["gameplay"].append(Button(
            x, y + (self.button_height + self.button_spacing) * 2,
            self.button_width // 2 - 5, self.button_height,
            "存款",
            bg_color=BLUE,
            text_color=WHITE
        ))
        
        # 取款按钮
        self.buttons["gameplay"].append(Button(
            x + self.button_width // 2 + 5, y + (self.button_height + self.button_spacing) * 2,
            self.button_width // 2 - 5, self.button_height,
            "取款",
            bg_color=CYAN,
            text_color=BLACK
        ))
        
        # 道具按钮
        self.buttons["gameplay"].append(Button(
            x, y + (self.button_height + self.button_spacing) * 3,
            self.button_width, self.button_height,
            "道具背包",
            bg_color=PURPLE,
            text_color=WHITE
        ))
        
        # 保存按钮
        self.buttons["gameplay"].append(Button(
            x, y + (self.button_height + self.button_spacing) * 4,
            self.button_width // 2 - 5, self.button_height,
            "保存",
            bg_color=GOLD,
            text_color=BLACK
        ))
        
        # 暂停按钮
        self.buttons["gameplay"].append(Button(
            x + self.button_width // 2 + 5, y + (self.button_height + self.button_spacing) * 4,
            self.button_width // 2 - 5, self.button_height,
            "暂停",
            bg_color=GRAY,
            text_color=WHITE
        ))
    
    def draw_gameplay(self, surface: pygame.Surface, players: List[Player],
                      board_manager: BoardManager, dice_manager: DiceManager,
                      card_manager: CardManager, current_player_idx: int,
                      turn_number: int) -> None:
        """
        绘制游戏界面
        :param surface: 绘制目标表面
        :param players: 玩家列表
        :param board_manager: 棋盘管理器
        :param dice_manager: 骰子管理器
        :param card_manager: 卡牌管理器
        :param current_player_idx: 当前玩家索引
        :param turn_number: 当前回合数
        """
        # 背景
        surface.fill((230, 230, 230))
        
        # 绘制棋盘
        board_manager.draw_board(surface, players, self.fonts)
        
        # 绘制玩家棋子
        self._draw_player_tokens(surface, players, board_manager)
        
        # 绘制侧边信息面板
        self._draw_sidebar(surface, players, current_player_idx, turn_number)
        
        # 绘制骰子
        self._draw_dice(surface, dice_manager)
        
        # 绘制按钮
        for button in self.buttons["gameplay"]:
            button.draw(surface, self.fonts["small"])
        
        # 绘制卡牌（如果有显示）
        if card_manager.is_showing_card:
            card_manager.draw_card_display(surface, self.fonts, self.screen_width, self.screen_height)
        
        # 绘制动画
        self.animation_manager.draw(surface)
        
        # 绘制临时消息
        self._draw_temporary_message(surface)
    
    def _draw_player_tokens(self, surface: pygame.Surface, players: List[Player],
                             board_manager: BoardManager) -> None:
        """
        绘制玩家棋子
        :param surface: 绘制目标表面
        :param players: 玩家列表
        :param board_manager: 棋盘管理器
        """
        token_radius = 15
        
        # 计算每个格子上的玩家偏移（避免重叠）
        players_at_position: Dict[int, List[Player]] = {}
        
        for player in players:
            if player.is_bankrupt:
                continue
            
            pos = player.position
            if pos not in players_at_position:
                players_at_position[pos] = []
            players_at_position[pos].append(player)
        
        # 绘制每个玩家
        for pos, pos_players in players_at_position.items():
            center_x, center_y = board_manager.get_property_position(pos)
            
            # 根据玩家数量计算偏移
            count = len(pos_players)
            for i, player in enumerate(pos_players):
                # 计算偏移（环绕中心）
                angle = (i / count) * 2 * 3.14159
                offset_x = int(math.cos(angle) * 12)
                offset_y = int(math.sin(angle) * 12)
                
                token_x = center_x + offset_x
                token_y = center_y + offset_y
                
                # 绘制棋子（圆形带边框）
                pygame.draw.circle(surface, player.color, (token_x, token_y), token_radius)
                pygame.draw.circle(surface, BLACK, (token_x, token_y), token_radius, width=2)
                
                # 绘制玩家编号
                number_text = str(player.player_id + 1)
                number_surface = self.fonts["small"].render(number_text, True, WHITE)
                number_rect = number_surface.get_rect(center=(token_x, token_y))
                surface.blit(number_surface, number_rect)
    
    def _draw_sidebar(self, surface: pygame.Surface, players: List[Player],
                       current_player_idx: int, turn_number: int) -> None:
        """
        绘制侧边信息面板
        :param surface: 绘制目标表面
        :param players: 玩家列表
        :param current_player_idx: 当前玩家索引
        :param turn_number: 当前回合数
        """
        sidebar_rect = pygame.Rect(self.sidebar_x, self.sidebar_y, 
                                   self.sidebar_width, self.sidebar_height)
        
        # 背景
        pygame.draw.rect(surface, (245, 245, 245), sidebar_rect)
        pygame.draw.rect(surface, BLACK, sidebar_rect, width=2)
        
        # 回合信息
        y = self.sidebar_y + 10
        turn_text = f"回合: {turn_number}"
        Helpers.draw_text(surface, turn_text, self.fonts["medium"], BLACK,
                         self.sidebar_x + 10, y)
        
        # 当前玩家
        if 0 <= current_player_idx < len(players):
            current_player = players[current_player_idx]
            y += 30
            status_text = f"当前: {current_player.name}"
            Helpers.draw_text(surface, status_text, self.fonts["medium"], current_player.color,
                             self.sidebar_x + 10, y)
        
        # 分隔线
        y += 40
        pygame.draw.line(surface, BLACK, 
                        (self.sidebar_x, y), 
                        (self.sidebar_x + self.sidebar_width, y), 2)
        
        # 玩家信息列表
        y += 15
        for player in players:
            if player.is_bankrupt:
                # 破产玩家显示灰色
                name_color = GRAY
            else:
                name_color = player.color
            
            # 玩家名称和状态
            status = " [破产]" if player.is_bankrupt else ""
            if player.is_in_jail:
                status += " [监狱]"
            if player.is_current_turn:
                status += " [当前]"
            
            name_text = f"{player.name}{status}"
            name_rect = Helpers.draw_text(surface, name_text, self.fonts["small"], name_color,
                                          self.sidebar_x + 10, y)
            
            # 资产信息
            y += 20
            cash_text = f"现金: ¥{player.cash:,}"
            Helpers.draw_text(surface, cash_text, self.fonts["small"], BLACK,
                             self.sidebar_x + 15, y)
            
            y += 15
            bank_text = f"存款: ¥{player.bank_deposit:,}"
            Helpers.draw_text(surface, bank_text, self.fonts["small"], BLACK,
                             self.sidebar_x + 15, y)
            
            y += 15
            assets_text = f"总资产: ¥{player.get_total_assets():,}"
            Helpers.draw_text(surface, assets_text, self.fonts["small"], DARK_GRAY,
                             self.sidebar_x + 15, y)
            
            y += 15
            prop_count = len(player.properties) + len(player.mortgaged_properties)
            prop_text = f"地产: {prop_count}处"
            Helpers.draw_text(surface, prop_text, self.fonts["small"], BLACK,
                             self.sidebar_x + 15, y)
            
            y += 30
            
            # 分隔线
            pygame.draw.line(surface, LIGHT_GRAY,
                            (self.sidebar_x + 5, y),
                            (self.sidebar_x + self.sidebar_width - 5, y), 1)
            y += 5
    
    def _draw_dice(self, surface: pygame.Surface, dice_manager: DiceManager) -> None:
        """
        绘制骰子
        :param surface: 绘制目标表面
        :param dice_manager: 骰子管理器
        """
        # 骰子背景框
        dice_bg_rect = pygame.Rect(self.dice_x, self.dice_y, 
                                   self.sidebar_width, 80)
        pygame.draw.rect(surface, (220, 220, 220), dice_bg_rect)
        pygame.draw.rect(surface, BLACK, dice_bg_rect, width=2)
        
        # 绘制两个骰子
        dice_manager.draw_both_dice(surface, 
                                     self.dice_x + 20, 
                                     self.dice_y + 15,
                                     spacing=10,
                                     size=self.dice_size)
        
        # 如果有结果，显示总点数
        if dice_manager.dice1_value > 0 and dice_manager.dice2_value > 0:
            total = dice_manager.dice1_value + dice_manager.dice2_value
            total_text = f"总计: {total}"
            Helpers.draw_text(surface, total_text, self.fonts["medium"], BLACK,
                             self.dice_x + self.dice_size * 2 + 50, 
                             self.dice_y + 25)
            
            if dice_manager.is_double():
                double_text = "双倍!"
                Helpers.draw_text(surface, double_text, self.fonts["medium"], RED,
                                 self.dice_x + self.dice_size * 2 + 50, 
                                 self.dice_y + 50)
    
    def _draw_temporary_message(self, surface: pygame.Surface) -> None:
        """
        绘制临时消息
        :param surface: 绘制目标表面
        """
        if not self.temporary_message:
            return
        
        current_time = pygame.time.get_ticks()
        start_time = self.temporary_message.get("start_time", 0)
        duration = self.temporary_message.get("duration", 2000)
        
        if current_time - start_time > duration:
            self.temporary_message = None
            return
        
        # 计算透明度
        progress = (current_time - start_time) / duration
        alpha = int(255 * (1 - progress))
        
        message = self.temporary_message.get("text", "")
        color = self.temporary_message.get("color", BLACK)
        
        # 绘制半透明背景
        msg_width = 400
        msg_height = 60
        msg_x = (self.screen_width - msg_width) // 2
        msg_y = self.screen_height - 150
        
        # 创建半透明表面
        temp_surface = pygame.Surface((msg_width, msg_height), pygame.SRCALPHA)
        pygame.draw.rect(temp_surface, (255, 255, 255, alpha), 
                        (0, 0, msg_width, msg_height), border_radius=10)
        pygame.draw.rect(temp_surface, (0, 0, 0, alpha), 
                        (0, 0, msg_width, msg_height), width=2, border_radius=10)
        
        surface.blit(temp_surface, (msg_x, msg_y))
        
        # 绘制文字
        text_surface = self.fonts["medium"].render(message, True, color)
        text_rect = text_surface.get_rect(center=(msg_x + msg_width // 2, msg_y + msg_height // 2))
        
        # 应用透明度
        if alpha < 255:
            text_surface = text_surface.convert_alpha()
            text_surface.fill((255, 255, 255, alpha), special_flags=pygame.BLEND_RGBA_MULT)
        
        surface.blit(text_surface, text_rect)
    
    # ==================== 暂停界面 ====================
    
    def create_pause_buttons(self) -> None:
        """创建暂停界面按钮"""
        center_x = self.screen_width // 2
        center_y = self.screen_height // 2
        
        button_width = 200
        button_height = 50
        spacing = 20
        
        start_y = center_y - 80
        
        self.buttons["pause"].append(Button(
            center_x - button_width // 2, start_y,
            button_width, button_height,
            "继续游戏",
            bg_color=GREEN,
            text_color=WHITE
        ))
        
        self.buttons["pause"].append(Button(
            center_x - button_width // 2, start_y + button_height + spacing,
            button_width, button_height,
            "保存游戏",
            bg_color=BLUE,
            text_color=WHITE
        ))
        
        self.buttons["pause"].append(Button(
            center_x - button_width // 2, start_y + (button_height + spacing) * 2,
            button_width, button_height,
            "返回主菜单",
            bg_color=RED,
            text_color=WHITE
        ))
    
    def draw_pause(self, surface: pygame.Surface) -> None:
        """
        绘制暂停界面
        :param surface: 绘制目标表面
        """
        # 半透明遮罩
        overlay = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        surface.blit(overlay, (0, 0))
        
        # 暂停面板
        panel_width = 400
        panel_height = 350
        panel_x = (self.screen_width - panel_width) // 2
        panel_y = (self.screen_height - panel_height) // 2
        
        panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
        Helpers.draw_rounded_rect(surface, WHITE, panel_rect, 20)
        pygame.draw.rect(surface, BLACK, panel_rect, width=3, border_radius=20)
        
        # 标题
        Helpers.draw_text(surface, "游戏暂停", self.fonts["large"], BLACK,
                         panel_x + panel_width // 2, panel_y + 40, center=True)
        
        # 绘制按钮
        for button in self.buttons["pause"]:
            button.draw(surface, self.fonts["medium"])
    
    # ==================== 胜利界面 ====================
    
    def draw_victory(self, surface: pygame.Surface, winner: Player, 
                     all_players: List[Player], total_turns: int) -> None:
        """
        绘制胜利界面
        :param surface: 绘制目标表面
        :param winner: 获胜玩家
        :param all_players: 所有玩家列表
        :param total_turns: 总回合数
        """
        # 背景渐变
        Helpers.create_gradient(surface, (100, 50, 150), (50, 20, 80))
        
        # 标题
        title_text = f"{winner.name} 获胜!"
        Helpers.draw_text(surface, title_text, self.fonts["title"], GOLD,
                         self.screen_width // 2, 100, center=True)
        
        # 统计信息
        info_y = 180
        info_texts = [
            f"总回合数: {total_turns}",
            f"最终资产: ¥{winner.get_total_assets():,}",
            f"购买地产: {winner.total_properties_bought}处",
            f"收取过路费: ¥{winner.total_rent_collected:,}",
        ]
        
        for text in info_texts:
            Helpers.draw_text(surface, text, self.fonts["medium"], WHITE,
                             self.screen_width // 2, info_y, center=True)
            info_y += 35
        
        # 资产排名
        info_y += 30
        Helpers.draw_text(surface, "--- 资产排名 ---", self.fonts["large"], GOLD,
                         self.screen_width // 2, info_y, center=True)
        info_y += 40
        
        # 按资产排序
        sorted_players = sorted(all_players, 
                                key=lambda p: p.get_total_assets(), 
                                reverse=True)
        
        for i, player in enumerate(sorted_players):
            rank = i + 1
            status = " [破产]" if player.is_bankrupt else ""
            text = f"第{rank}名: {player.name}{status} - ¥{player.get_total_assets():,}"
            
            if player == winner:
                color = GOLD
            elif player.is_bankrupt:
                color = GRAY
            else:
                color = WHITE
            
            Helpers.draw_text(surface, text, self.fonts["medium"], color,
                             self.screen_width // 2, info_y, center=True)
            info_y += 30
        
        # 返回按钮提示
        Helpers.draw_text(surface, "点击任意位置返回主菜单", self.fonts["medium"], LIGHT_GRAY,
                         self.screen_width // 2, self.screen_height - 80, center=True)
    
    # ==================== 事件处理 ====================
    
    def handle_event(self, event: pygame.event.Event) -> bool:
        """
        处理UI事件
        :param event: Pygame事件
        :return: 是否处理了事件
        """
        # 根据当前状态处理按钮事件
        buttons = []
        if self.current_state == UIState.MAIN_MENU:
            buttons = self.buttons.get("main_menu", [])
        elif self.current_state == UIState.GAMEPLAY:
            buttons = self.buttons.get("gameplay", [])
        elif self.current_state == UIState.PAUSE:
            buttons = self.buttons.get("pause", [])
        
        for button in buttons:
            if button.handle_event(event):
                return True
        
        return False
    
    # ==================== 辅助方法 ====================
    
    def show_message(self, text: str, color: Tuple[int, int, int] = BLACK, 
                     duration: int = 2000) -> None:
        """
        显示临时消息
        :param text: 消息文本
        :param color: 颜色
        :param duration: 持续时间（毫秒）
        """
        self.temporary_message = {
            "text": text,
            "color": color,
            "start_time": pygame.time.get_ticks(),
            "duration": duration,
        }
    
    def update_animations(self) -> None:
        """更新动画"""
        current_time = pygame.time.get_ticks()
        self.animation_manager.update(current_time)
    
    def set_button_enabled(self, state: str, button_text: str, enabled: bool) -> None:
        """
        设置按钮启用/禁用状态
        :param state: UI状态
        :param button_text: 按钮文本
        :param enabled: 是否启用
        """
        buttons = self.buttons.get(state, [])
        for button in buttons:
            if button.text == button_text:
                button.enabled = enabled
                break
