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
from managers.weather_manager import WeatherManager
from managers.event_manager import EventManager
from utils.helpers import Helpers, AnimationManager


class UIState(Enum):
    """UI状态枚举"""
    MAIN_MENU = "main_menu"
    MAP_SELECT = "map_select"
    PLAYER_SELECT = "player_select"
    GAMEPLAY = "gameplay"
    PAUSE = "pause"
    VICTORY = "victory"
    BANKRUPTCY = "bankruptcy"
    STOCK_MARKET = "stock_market"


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
            "map_select": [],
            "player_select": [],
            "gameplay": [],
            "pause": [],
            "victory": [],
            "stock_market": [],
        }
        
        # 当前选择的地图类型
        self.selected_map_type = MapType.CITY
        
        # 股市界面数据
        self.stock_market_data: Dict[str, Any] = {
            "selected_stock_id": None,
            "action_mode": None,
            "trade_quantity": 0,
            "show_portfolio": True,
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
        import sys
        
        # 中文测试文本 - 用于验证字体是否支持中文
        test_text = "中国北京上海"
        
        # 按优先级排序的字体列表
        if sys.platform == "win32":
            # Windows系统中文字体
            font_candidates = [
                ("microsoftyahei", "微软雅黑"),
                ("msyh", "微软雅黑"),
                ("simhei", "黑体"),
                ("simsun", "宋体"),
                ("simkai", "楷体"),
                ("simfang", "仿宋"),
                ("stkaiti", "华文楷体"),
                ("stsong", "华文宋体"),
            ]
        elif sys.platform == "darwin":
            # macOS系统中文字体
            font_candidates = [
                ("pingfangsc", "苹方"),
                ("hiraginosansgb", "冬青黑体"),
                ("stheitisc-medium", "华文黑体"),
                ("songtisc", "宋体"),
            ]
        else:
            # Linux系统中文字体
            font_candidates = [
                ("wenquanyizenhei", "文泉驿正黑"),
                ("wenquanyimicrohei", "文泉驿微米黑"),
                ("notosanscjksc", "Noto Sans CJK SC"),
                ("ukai", "UKai"),
            ]
        
        # 尝试使用match_font查找字体
        font_loaded = False
        selected_font_name = None
        
        for font_name, display_name in font_candidates:
            try:
                # 使用match_font查找字体文件路径
                font_path = pygame.font.match_font(font_name)
                
                if font_path:
                    # 测试字体是否支持中文渲染
                    test_font = pygame.font.Font(font_path, FONT_SMALL)
                    test_surface = test_font.render(test_text, True, BLACK)
                    
                    # 如果渲染结果有效，使用这个字体
                    if test_surface.get_width() > 0:
                        selected_font_name = font_name
                        self.fonts["small"] = pygame.font.Font(font_path, FONT_SMALL)
                        self.fonts["medium"] = pygame.font.Font(font_path, FONT_MEDIUM)
                        self.fonts["large"] = pygame.font.Font(font_path, FONT_LARGE)
                        self.fonts["title"] = pygame.font.Font(font_path, FONT_TITLE)
                        font_loaded = True
                        print(f"字体加载成功: {display_name} ({font_name})")
                        break
                        
            except Exception as e:
                print(f"尝试加载字体 {font_name} 失败: {e}")
                continue
        
        # 如果match_font方法失败，尝试SysFont作为备选
        if not font_loaded:
            print("尝试使用SysFont加载...")
            for font_name, display_name in font_candidates:
                try:
                    test_font = pygame.font.SysFont(font_name, FONT_SMALL)
                    test_surface = test_font.render(test_text, True, BLACK)
                    
                    if test_surface.get_width() > len(test_text) * 5:  # 简单验证
                        selected_font_name = font_name
                        self.fonts["small"] = pygame.font.SysFont(font_name, FONT_SMALL)
                        self.fonts["medium"] = pygame.font.SysFont(font_name, FONT_MEDIUM)
                        self.fonts["large"] = pygame.font.SysFont(font_name, FONT_LARGE)
                        self.fonts["title"] = pygame.font.SysFont(font_name, FONT_TITLE)
                        font_loaded = True
                        print(f"SysFont加载成功: {display_name} ({font_name})")
                        break
                except:
                    continue
        
        # 最后的回退方案
        if not font_loaded:
            print("警告: 未找到合适的中文字体，中文可能显示为乱码或方框")
            print("尝试使用系统默认字体...")
            
            # 使用默认字体
            self.fonts["small"] = pygame.font.Font(None, FONT_SMALL)
            self.fonts["medium"] = pygame.font.Font(None, FONT_MEDIUM)
            self.fonts["large"] = pygame.font.Font(None, FONT_LARGE)
            self.fonts["title"] = pygame.font.Font(None, FONT_TITLE)
        else:
            print(f"中文本体验证通过，字体已成功加载！")
    
    def _calculate_ui_positions(self) -> None:
        """计算UI元素位置"""
        # 侧边信息面板
        self.sidebar_x = BOARD_X + BOARD_OUTER_WIDTH + 20
        self.sidebar_y = BOARD_Y
        self.sidebar_width = self.screen_width - self.sidebar_x - 20
        self.sidebar_height = BOARD_OUTER_HEIGHT
        
        # 各区域位置（从上到下）
        # 1. 顶部信息区 (回合 + 当前玩家)
        self.top_info_height = 80
        
        # 2. 骰子区域
        self.dice_area_height = 90
        self.dice_x = self.sidebar_x
        self.dice_y = self.sidebar_y + self.top_info_height
        self.dice_size = 50
        
        # 3. 按钮区域（5个按钮行）
        self.button_area_x = self.sidebar_x
        self.button_width = 150
        self.button_height = 40
        self.button_spacing = 12
        self.button_rows = 5
        self.button_area_height = self.button_rows * (self.button_height + self.button_spacing)
        self.button_area_y = self.dice_y + self.dice_area_height + 10
        
        # 4. 玩家信息区域（剩余空间）
        self.player_info_y = self.button_area_y + self.button_area_height + 10
        self.player_info_height = self.sidebar_y + self.sidebar_height - self.player_info_y
    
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
        background_rect = pygame.Rect(0, 0, self.screen_width, self.screen_height)
        Helpers.create_gradient(surface, (50, 100, 150), (20, 40, 80))
        
        title_font = self.fonts["title"]
        title_text = "大富翁"
        title_surface = title_font.render(title_text, True, GOLD)
        title_rect = title_surface.get_rect(center=(self.screen_width // 2, 120))
        surface.blit(title_surface, title_rect)
        
        subtitle_font = self.fonts["medium"]
        subtitle_text = "经典策略游戏"
        subtitle_surface = subtitle_font.render(subtitle_text, True, WHITE)
        subtitle_rect = subtitle_surface.get_rect(center=(self.screen_width // 2, 180))
        surface.blit(subtitle_surface, subtitle_rect)
        
        for button in self.buttons["main_menu"]:
            button.draw(surface, self.fonts["medium"])
    
    # ==================== 地图选择界面 ====================
    
    def create_map_select_buttons(self) -> None:
        """创建地图选择按钮"""
        self.buttons["map_select"] = []
        
        center_x = self.screen_width // 2
        center_y = self.screen_height // 2
        
        button_width = 250
        button_height = 80
        spacing = 40
        
        start_y = center_y - 80
        
        self.buttons["map_select"].append(Button(
            center_x - button_width // 2, start_y,
            button_width, button_height,
            "城市地图",
            bg_color=GREEN,
            text_color=WHITE
        ))
        
        self.buttons["map_select"].append(Button(
            center_x - button_width // 2, start_y + button_height + spacing,
            button_width, button_height,
            "星际地图",
            bg_color=PURPLE,
            text_color=WHITE
        ))
        
        self.buttons["map_select"].append(Button(
            center_x - 100, center_y + 150,
            200, 50,
            "返回主菜单",
            bg_color=GRAY,
            text_color=WHITE
        ))
        
        self.selected_map_type = MapType.CITY
    
    def draw_map_select(self, surface: pygame.Surface) -> None:
        """
        绘制地图选择界面
        :param surface: 绘制目标表面
        """
        background_rect = pygame.Rect(0, 0, self.screen_width, self.screen_height)
        Helpers.create_gradient(surface, (50, 100, 150), (20, 40, 80))
        
        center_x = self.screen_width // 2
        
        title_font = self.fonts["title"]
        title_text = "选择游戏地图"
        title_surface = title_font.render(title_text, True, GOLD)
        title_rect = title_surface.get_rect(center=(center_x, 120))
        surface.blit(title_surface, title_rect)
        
        subtitle_font = self.fonts["medium"]
        subtitle_text = "请选择你想体验的游戏世界"
        subtitle_surface = subtitle_font.render(subtitle_text, True, WHITE)
        subtitle_rect = subtitle_surface.get_rect(center=(center_x, 180))
        surface.blit(subtitle_surface, subtitle_rect)
        
        for i, button in enumerate(self.buttons["map_select"]):
            if button.text == "城市地图":
                city_desc = "经典城市主题"
                desc_surface = self.fonts["small"].render(city_desc, True, LIGHT_GRAY)
                desc_rect = desc_surface.get_rect(center=(center_x, button.rect.y + button.rect.height + 10))
                surface.blit(desc_surface, desc_rect)
                
                icon_surface = self.fonts["large"].render("🏙️", True, WHITE)
                icon_rect = icon_surface.get_rect(center=(button.rect.x + 40, button.rect.centery))
                surface.blit(icon_surface, icon_rect)
                
            elif button.text == "星际地图":
                space_desc = "科幻星际主题，三层轨道"
                desc_surface = self.fonts["small"].render(space_desc, True, LIGHT_GRAY)
                desc_rect = desc_surface.get_rect(center=(center_x, button.rect.y + button.rect.height + 10))
                surface.blit(desc_surface, desc_rect)
                
                icon_surface = self.fonts["large"].render("🚀", True, WHITE)
                icon_rect = icon_surface.get_rect(center=(button.rect.x + 40, button.rect.centery))
                surface.blit(icon_surface, icon_rect)
        
        for button in self.buttons["map_select"]:
            button.draw(surface, self.fonts["medium"])
    
    # ==================== 玩家选择界面 ====================
    
    def create_player_select_buttons(self) -> None:
        """创建玩家选择按钮"""
        self.buttons["player_select"] = []
        
        center_x = self.screen_width // 2
        center_y = self.screen_height // 2
        
        button_width = 120
        button_height = 50
        spacing = 30
        
        # 玩家人数选择标题位置
        start_y = center_y - 150
        
        # 玩家人数选择按钮
        for num_players in range(2, 5):
            x = center_x - (button_width * 3 + spacing * 2) // 2 + (num_players - 2) * (button_width + spacing)
            self.buttons["player_select"].append(Button(
                x, start_y,
                button_width, button_height,
                f"{num_players}人",
                bg_color=CYAN,
                text_color=BLACK
            ))
        
        # 玩家类型选择区域（初始隐藏）
        self.player_configs = []
        self.selected_num_players = 0
        
        # 开始游戏按钮
        self.buttons["player_select"].append(Button(
            center_x - 100, center_y + 200,
            200, 50,
            "开始游戏",
            bg_color=GREEN,
            text_color=WHITE
        ))
        
        # 返回按钮
        self.buttons["player_select"].append(Button(
            center_x - 100, center_y + 270,
            200, 50,
            "返回主菜单",
            bg_color=GRAY,
            text_color=WHITE
        ))
    
    def create_player_type_buttons(self, num_players: int) -> None:
        """
        创建玩家类型选择按钮（人/AI）
        :param num_players: 玩家数量
        """
        # 清除之前的玩家类型按钮，保留人数选择和开始/返回按钮
        self.buttons["player_select"] = [b for b in self.buttons["player_select"] 
                                         if b.text in ["开始游戏", "返回主菜单"] or b.text in ["2人", "3人", "4人"]]
        
        self.selected_num_players = num_players
        self.player_configs = []
        
        center_x = self.screen_width // 2
        button_width = 100
        button_height = 40
        spacing = 20
        
        start_y = self.screen_height // 2 - 50
        
        for i in range(num_players):
            # 玩家标签
            self.player_configs.append({
                "player_id": i,
                "is_ai": (i > 0),  # 默认第一个是人类玩家
                "ai_difficulty": "hard" if i > 0 else None
            })
            
            # 玩家类型切换按钮
            x = center_x - (button_width * 2 + spacing) // 2
            y = start_y + i * (button_height + 30)
            
            # 人类按钮
            human_btn = Button(
                x, y, button_width, button_height,
                "人类",
                bg_color=GREEN if i == 0 else LIGHT_GRAY,
                text_color=WHITE if i == 0 else BLACK
            )
            human_btn.player_index = i
            human_btn.is_ai_button = False
            self.buttons["player_select"].append(human_btn)
            
            # AI按钮
            ai_btn = Button(
                x + button_width + spacing, y, button_width, button_height,
                "AI电脑",
                bg_color=BLUE if i > 0 else LIGHT_GRAY,
                text_color=WHITE if i > 0 else BLACK
            )
            ai_btn.player_index = i
            ai_btn.is_ai_button = True
            self.buttons["player_select"].append(ai_btn)
    
    def draw_player_select(self, surface: pygame.Surface) -> None:
        """
        绘制玩家选择界面
        :param surface: 绘制目标表面
        """
        # 背景渐变
        Helpers.create_gradient(surface, (50, 100, 150), (20, 40, 80))
        
        center_x = self.screen_width // 2
        
        # 标题
        title_font = self.fonts["title"]
        title_text = "选择玩家人数"
        title_surface = title_font.render(title_text, True, GOLD)
        title_rect = title_surface.get_rect(center=(center_x, 120))
        surface.blit(title_surface, title_rect)
        
        # 副标题
        subtitle_font = self.fonts["medium"]
        subtitle_text = "请选择游戏人数（2-4人）"
        subtitle_surface = subtitle_font.render(subtitle_text, True, WHITE)
        subtitle_rect = subtitle_surface.get_rect(center=(center_x, 180))
        surface.blit(subtitle_surface, subtitle_rect)
        
        # 如果已选择人数，显示玩家类型选择
        if self.selected_num_players > 0:
            # 玩家类型选择标题
            type_title = "设置玩家类型"
            type_surface = self.fonts["large"].render(type_title, True, CYAN)
            type_rect = type_surface.get_rect(center=(center_x, 280))
            surface.blit(type_surface, type_rect)
            
            # 绘制玩家配置卡片
            start_y = self.screen_height // 2 - 50
            card_width = 280
            card_height = 50
            card_spacing = 20
            
            for i, config in enumerate(self.player_configs):
                card_x = center_x - card_width // 2
                card_y = start_y + i * (card_height + card_spacing)
                
                # 卡片背景
                card_rect = pygame.Rect(card_x, card_y, card_width, card_height)
                pygame.draw.rect(surface, (240, 240, 255), card_rect, border_radius=10)
                pygame.draw.rect(surface, PLAYER_COLORS[i], card_rect, width=3, border_radius=10)
                
                # 玩家名称
                name_text = f"玩家{i+1}"
                Helpers.draw_text(surface, name_text, self.fonts["medium"], PLAYER_COLORS[i],
                                 card_x + 30, card_y + card_height // 2)
        
        # 绘制按钮
        for button in self.buttons["player_select"]:
            button.draw(surface, self.fonts["medium"])
    
    # ==================== 游戏界面 ====================
    
    def create_gameplay_buttons(self) -> None:
        """创建游戏界面按钮"""
        x = self.button_area_x
        y = self.button_area_y
        
        self.button_rows = 7
        
        self.buttons["gameplay"].append(Button(
            x, y, self.button_width, self.button_height,
            "掷骰子",
            bg_color=GREEN,
            text_color=WHITE
        ))
        
        self.buttons["gameplay"].append(Button(
            x, y + self.button_height + self.button_spacing,
            self.button_width, self.button_height,
            "结束回合",
            bg_color=ORANGE,
            text_color=WHITE
        ))
        
        self.buttons["gameplay"].append(Button(
            x, y + (self.button_height + self.button_spacing) * 2,
            self.button_width, self.button_height,
            "发起交易",
            bg_color=(255, 140, 0),
            text_color=WHITE
        ))
        
        self.buttons["gameplay"].append(Button(
            x, y + (self.button_height + self.button_spacing) * 3,
            self.button_width, self.button_height,
            "股市",
            bg_color=(100, 149, 237),
            text_color=WHITE
        ))
        
        self.buttons["gameplay"].append(Button(
            x, y + (self.button_height + self.button_spacing) * 4,
            self.button_width // 2 - 5, self.button_height,
            "存款",
            bg_color=BLUE,
            text_color=WHITE
        ))
        
        self.buttons["gameplay"].append(Button(
            x + self.button_width // 2 + 5, y + (self.button_height + self.button_spacing) * 4,
            self.button_width // 2 - 5, self.button_height,
            "取款",
            bg_color=CYAN,
            text_color=BLACK
        ))
        
        self.buttons["gameplay"].append(Button(
            x, y + (self.button_height + self.button_spacing) * 5,
            self.button_width, self.button_height,
            "道具背包",
            bg_color=PURPLE,
            text_color=WHITE
        ))
        
        self.buttons["gameplay"].append(Button(
            x, y + (self.button_height + self.button_spacing) * 6,
            self.button_width // 2 - 5, self.button_height,
            "保存",
            bg_color=GOLD,
            text_color=BLACK
        ))
        
        self.buttons["gameplay"].append(Button(
            x + self.button_width // 2 + 5, y + (self.button_height + self.button_spacing) * 6,
            self.button_width // 2 - 5, self.button_height,
            "暂停",
            bg_color=GRAY,
            text_color=WHITE
        ))
    
    def draw_gameplay(self, surface: pygame.Surface, players: List[Player],
                      board_manager: BoardManager, dice_manager: DiceManager,
                      card_manager: CardManager, current_player_idx: int,
                      turn_number: int,
                      weather_manager: Optional[WeatherManager] = None,
                      event_manager: Optional[EventManager] = None,
                      buy_property_data: Optional[Dict[str, Any]] = None,
                      upgrade_property_data: Optional[Dict[str, Any]] = None) -> None:
        """
        绘制游戏界面
        :param surface: 绘制目标表面
        :param players: 玩家列表
        :param board_manager: 棋盘管理器
        :param dice_manager: 骰子管理器
        :param card_manager: 卡牌管理器
        :param current_player_idx: 当前玩家索引
        :param turn_number: 当前回合数
        :param weather_manager: 天气管理器
        :param event_manager: 事件管理器
        :param buy_property_data: 购买地产数据（如果有）
        :param upgrade_property_data: 升级地产数据（如果有）
        """
        # 背景
        surface.fill((230, 230, 230))
        
        # 绘制天气和事件状态栏
        self._draw_weather_event_status(surface, weather_manager, event_manager)
        
        # 绘制棋盘
        board_manager.draw_board(surface, players, self.fonts)
        
        # 绘制中间区域玩家信息
        self._draw_center_player_info(surface, players, current_player_idx, turn_number)
        
        # 绘制玩家棋子
        self._draw_player_tokens(surface, players, board_manager)
        
        # 绘制侧边信息面板
        self._draw_sidebar(surface, players, current_player_idx, turn_number, weather_manager, event_manager)
        
        # 绘制骰子
        self._draw_dice(surface, dice_manager)
        
        # 绘制按钮
        for button in self.buttons["gameplay"]:
            button.draw(surface, self.fonts["small"])
        
        # 绘制购买面板（如果有）
        if buy_property_data:
            self._draw_buy_property_panel(surface, buy_property_data)
        
        # 绘制升级面板（如果有）
        if upgrade_property_data:
            self._draw_upgrade_property_panel(surface, upgrade_property_data)
        
        # 绘制卡牌（如果有显示）
        if card_manager.is_showing_card:
            card_manager.draw_card_display(surface, self.fonts, self.screen_width, self.screen_height)
        
        # 绘制动画
        self.animation_manager.draw(surface)
        
        # 绘制临时消息
        self._draw_temporary_message(surface)
    
    def _draw_buy_property_panel(self, surface: pygame.Surface, 
                                   buy_data: Dict[str, Any]) -> None:
        """
        绘制购买地产面板
        :param surface: 绘制目标表面
        :param buy_data: 购买数据
        """
        property_name = buy_data.get("name", "未知地产")
        price = buy_data.get("price", 0)
        district = buy_data.get("district", "")
        player_cash = buy_data.get("player_cash", 0)
        player_bank = buy_data.get("player_bank", 0)
        total_available = player_cash + player_bank
        can_afford = total_available >= price
        
        # 面板尺寸
        panel_width = 350
        panel_height = 200
        panel_x = (self.screen_width - panel_width) // 2
        panel_y = (self.screen_height - panel_height) // 2
        
        # 绘制半透明遮罩
        overlay = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        surface.blit(overlay, (0, 0))
        
        # 绘制面板背景
        panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
        Helpers.draw_rounded_rect(surface, (255, 255, 240), panel_rect, 15)
        pygame.draw.rect(surface, (100, 100, 100), panel_rect, width=3, border_radius=15)
        
        # 标题
        title_font = self.fonts["large"]
        Helpers.draw_text(surface, "购买地产", title_font, (50, 50, 150),
                         panel_x + panel_width // 2, panel_y + 25, center=True)
        
        # 地产名称
        name_font = self.fonts["medium"]
        Helpers.draw_text(surface, property_name, name_font, BLACK,
                         panel_x + panel_width // 2, panel_y + 60, center=True)
        
        # 街区信息
        if district:
            Helpers.draw_text(surface, f"街区: {district}", self.fonts["small"], DARK_GRAY,
                             panel_x + panel_width // 2, panel_y + 85, center=True)
        
        # 价格
        price_color = GREEN if can_afford else RED
        Helpers.draw_text(surface, f"价格: {price:,}", name_font, price_color,
                         panel_x + panel_width // 2, panel_y + 110, center=True)
        
        # 玩家资金
        funds_text = f"你的资金: 现金{player_cash:,} + 存款{player_bank:,} = {total_available:,}"
        Helpers.draw_text(surface, funds_text, self.fonts["small"], DARK_GRAY,
                         panel_x + panel_width // 2, panel_y + 135, center=True)
        
        # 按钮区域
        button_width = 120
        button_height = 35
        button_y = panel_y + panel_height - 50
        
        # 购买按钮
        buy_button_x = panel_x + 40
        buy_rect = pygame.Rect(buy_button_x, button_y, button_width, button_height)
        
        if can_afford:
            Helpers.draw_button(surface, buy_rect, "购买 [Y]", self.fonts["medium"],
                               GREEN, WHITE, BLACK, 2, 8)
        else:
            Helpers.draw_button(surface, buy_rect, "资金不足", self.fonts["medium"],
                               GRAY, WHITE, DARK_GRAY, 2, 8)
        
        # 不购买按钮
        no_buy_button_x = panel_x + panel_width - button_width - 40
        no_buy_rect = pygame.Rect(no_buy_button_x, button_y, button_width, button_height)
        Helpers.draw_button(surface, no_buy_rect, "放弃 [N]", self.fonts["medium"],
                           (200, 100, 100), WHITE, BLACK, 2, 8)
        
        # 存储按钮位置用于点击检测
        self._buy_button_rect = buy_rect if can_afford else None
        self._no_buy_button_rect = no_buy_rect
    
    def check_buy_button_click(self, mouse_pos: Tuple[int, int]) -> Optional[str]:
        """
        检查购买面板按钮点击
        :param mouse_pos: 鼠标位置
        :return: "buy" 或 "no_buy" 或 None
        """
        if hasattr(self, '_no_buy_button_rect') and self._no_buy_button_rect:
            if self._no_buy_button_rect.collidepoint(mouse_pos):
                return "no_buy"
        
        if hasattr(self, '_buy_button_rect') and self._buy_button_rect:
            if self._buy_button_rect.collidepoint(mouse_pos):
                return "buy"
        
        return None
    
    def _draw_upgrade_property_panel(self, surface: pygame.Surface, 
                                       upgrade_data: Dict[str, Any]) -> None:
        """
        绘制升级建筑面板
        :param surface: 绘制目标表面
        :param upgrade_data: 升级数据
        """
        property_name = upgrade_data.get("name", "未知地产")
        district = upgrade_data.get("district", "")
        current_level = upgrade_data.get("current_level", 0)
        upgrade_cost = upgrade_data.get("upgrade_cost", 0)
        next_building_name = upgrade_data.get("next_building_name", "建筑")
        player_cash = upgrade_data.get("player_cash", 0)
        player_bank = upgrade_data.get("player_bank", 0)
        total_available = player_cash + player_bank
        can_afford = total_available >= upgrade_cost
        
        # 建筑等级名称
        building_names = ["空地", "小屋", "楼房", "大厦", "酒店"]
        current_building_name = building_names[current_level] if current_level < len(building_names) else "未知"
        
        # 面板尺寸
        panel_width = 380
        panel_height = 240
        panel_x = (self.screen_width - panel_width) // 2
        panel_y = (self.screen_height - panel_height) // 2
        
        # 绘制半透明遮罩
        overlay = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        surface.blit(overlay, (0, 0))
        
        # 绘制面板背景
        panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
        Helpers.draw_rounded_rect(surface, (240, 255, 240), panel_rect, 15)
        pygame.draw.rect(surface, (50, 100, 50), panel_rect, width=3, border_radius=15)
        
        # 标题
        title_font = self.fonts["large"]
        Helpers.draw_text(surface, "升级建筑", title_font, (50, 100, 50),
                         panel_x + panel_width // 2, panel_y + 25, center=True)
        
        # 地产名称和街区
        name_font = self.fonts["medium"]
        Helpers.draw_text(surface, property_name, name_font, BLACK,
                         panel_x + panel_width // 2, panel_y + 60, center=True)
        
        if district:
            Helpers.draw_text(surface, f"街区: {district}", self.fonts["small"], DARK_GRAY,
                             panel_x + panel_width // 2, panel_y + 85, center=True)
        
        # 当前建筑等级
        Helpers.draw_text(surface, f"当前: {current_building_name} → 升级为: {next_building_name}", 
                         self.fonts["small"], DARK_GRAY,
                         panel_x + panel_width // 2, panel_y + 108, center=True)
        
        # 升级费用
        cost_color = GREEN if can_afford else RED
        Helpers.draw_text(surface, f"升级费用: {upgrade_cost:,}", name_font, cost_color,
                         panel_x + panel_width // 2, panel_y + 135, center=True)
        
        # 玩家资金
        funds_text = f"你的资金: 现金{player_cash:,} + 存款{player_bank:,} = {total_available:,}"
        Helpers.draw_text(surface, funds_text, self.fonts["small"], DARK_GRAY,
                         panel_x + panel_width // 2, panel_y + 160, center=True)
        
        # 按钮区域
        button_width = 120
        button_height = 35
        button_y = panel_y + panel_height - 50
        
        # 升级按钮
        upgrade_button_x = panel_x + 40
        upgrade_rect = pygame.Rect(upgrade_button_x, button_y, button_width, button_height)
        
        if can_afford:
            Helpers.draw_button(surface, upgrade_rect, "升级 [Y]", self.fonts["medium"],
                               GREEN, WHITE, BLACK, 2, 8)
        else:
            Helpers.draw_button(surface, upgrade_rect, "资金不足", self.fonts["medium"],
                               GRAY, WHITE, DARK_GRAY, 2, 8)
        
        # 不升级按钮
        no_upgrade_button_x = panel_x + panel_width - button_width - 40
        no_upgrade_rect = pygame.Rect(no_upgrade_button_x, button_y, button_width, button_height)
        Helpers.draw_button(surface, no_upgrade_rect, "放弃 [N]", self.fonts["medium"],
                           (180, 180, 180), WHITE, BLACK, 2, 8)
        
        # 存储按钮位置用于点击检测
        self._upgrade_button_rect = upgrade_rect if can_afford else None
        self._no_upgrade_button_rect = no_upgrade_rect
    
    def check_upgrade_button_click(self, mouse_pos: Tuple[int, int]) -> Optional[str]:
        """
        检查升级面板按钮点击
        :param mouse_pos: 鼠标位置
        :return: "upgrade" 或 "no_upgrade" 或 None
        """
        if hasattr(self, '_no_upgrade_button_rect') and self._no_upgrade_button_rect:
            if self._no_upgrade_button_rect.collidepoint(mouse_pos):
                return "no_upgrade"
        
        if hasattr(self, '_upgrade_button_rect') and self._upgrade_button_rect:
            if self._upgrade_button_rect.collidepoint(mouse_pos):
                return "upgrade"
        
        return None
    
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
                       current_player_idx: int, turn_number: int,
                       weather_manager: Optional[WeatherManager] = None,
                       event_manager: Optional[EventManager] = None) -> None:
        """
        绘制侧边信息面板
        :param surface: 绘制目标表面
        :param players: 玩家列表
        :param current_player_idx: 当前玩家索引
        :param turn_number: 当前回合数
        :param weather_manager: 天气管理器
        :param event_manager: 事件管理器
        """
        sidebar_rect = pygame.Rect(self.sidebar_x, self.sidebar_y, 
                                   self.sidebar_width, self.sidebar_height)
        
        # 美化背景 - 渐变效果模拟
        pygame.draw.rect(surface, (250, 250, 255), sidebar_rect)
        pygame.draw.rect(surface, (100, 100, 150), sidebar_rect, width=2)
        
        # ===== 1. 顶部信息区 =====
        top_rect = pygame.Rect(self.sidebar_x, self.sidebar_y, 
                               self.sidebar_width, self.top_info_height)
        # 顶部渐变背景
        pygame.draw.rect(surface, (220, 230, 250), top_rect)
        pygame.draw.line(surface, (150, 150, 200),
                        (self.sidebar_x, self.sidebar_y + self.top_info_height),
                        (self.sidebar_x + self.sidebar_width, self.sidebar_y + self.top_info_height), 2)
        
        # 回合信息
        y = self.sidebar_y + 12
        turn_text = f"第 {turn_number} 回合"
        Helpers.draw_text(surface, turn_text, self.fonts["medium"], (50, 50, 100),
                         self.sidebar_x + self.sidebar_width // 2, y, center=True)
        
        # 当前玩家
        if 0 <= current_player_idx < len(players):
            current_player = players[current_player_idx]
            y += 30
            
            # 当前玩家高亮背景
            current_bg_rect = pygame.Rect(self.sidebar_x + 10, y - 5, 
                                          self.sidebar_width - 20, 28)
            pygame.draw.rect(surface, current_player.color, current_bg_rect, border_radius=5)
            pygame.draw.rect(surface, (50, 50, 50), current_bg_rect, width=2, border_radius=5)
            
            status_text = f"当前: {current_player.name}"
            # 使用对比色显示文字
            text_color = WHITE if sum(current_player.color) < 382 else BLACK
            Helpers.draw_text(surface, status_text, self.fonts["small"], text_color,
                             self.sidebar_x + self.sidebar_width // 2, y + 9, center=True)
    
    def _draw_weather_event_status(self, surface: pygame.Surface,
                                    weather_manager: Optional[WeatherManager] = None,
                                    event_manager: Optional[EventManager] = None) -> None:
        """
        绘制天气和事件状态栏（在界面顶部）
        :param surface: 绘制目标表面
        :param weather_manager: 天气管理器
        :param event_manager: 事件管理器
        """
        if weather_manager is None and event_manager is None:
            return
        
        # 状态栏高度
        status_bar_height = STATUS_BAR_HEIGHT
        status_bar_rect = pygame.Rect(0, 0, self.screen_width, status_bar_height)
        
        # 绘制状态栏背景
        pygame.draw.rect(surface, (245, 245, 250), status_bar_rect)
        pygame.draw.line(surface, (180, 180, 200),
                        (0, status_bar_height),
                        (self.screen_width, status_bar_height), 2)
        
        # 计算状态栏布局
        margin = 20
        current_x = margin
        
        # ===== 1. 绘制天气状态 =====
        if weather_manager:
            weather_config = weather_manager.get_weather_config()
            weather_name = weather_manager.get_weather_name()
            weather_icon = weather_manager.get_weather_icon()
            weather_remaining = weather_manager.get_remaining_turns()
            bg_color, text_color = weather_manager.get_weather_colors()
            
            # 天气状态框
            weather_width = 160
            weather_rect = pygame.Rect(current_x, 5, weather_width, status_bar_height - 10)
            
            # 绘制天气背景色（根据天气类型）
            pygame.draw.rect(surface, bg_color, weather_rect, border_radius=8)
            pygame.draw.rect(surface, (100, 100, 120), weather_rect, width=2, border_radius=8)
            
            # 天气图标
            icon_x = current_x + 15
            icon_y = status_bar_height // 2
            Helpers.draw_text(surface, weather_icon, self.fonts["large"], text_color,
                             icon_x, icon_y, center=True)
            
            # 天气名称
            name_x = current_x + 50
            name_y = 12
            Helpers.draw_text(surface, weather_name, self.fonts["medium"], text_color,
                             name_x, name_y)
            
            # 剩余回合
            remaining_y = 30
            remaining_text = f"剩余 {weather_remaining} 回合"
            Helpers.draw_text(surface, remaining_text, self.fonts["small"], text_color,
                             name_x, remaining_y)
            
            current_x += weather_width + 15
        
        # ===== 2. 绘制事件状态（节日等）=====
        if event_manager and event_manager.has_active_event():
            event_config = event_manager.get_event_config()
            event_name = event_config.get("name", "未知事件")
            event_icon = event_config.get("icon", "🎪")
            event_remaining = event_manager.get_event_remaining_turns()
            
            # 事件状态框
            event_width = 160
            event_rect = pygame.Rect(current_x, 5, event_width, status_bar_height - 10)
            
            # 绘制事件背景色（节日用金色）
            event_bg_color = (255, 248, 200)
            pygame.draw.rect(surface, event_bg_color, event_rect, border_radius=8)
            pygame.draw.rect(surface, GOLD, event_rect, width=2, border_radius=8)
            
            # 事件图标
            icon_x = current_x + 15
            icon_y = status_bar_height // 2
            Helpers.draw_text(surface, event_icon, self.fonts["large"], (180, 140, 0),
                             icon_x, icon_y, center=True)
            
            # 事件名称
            name_x = current_x + 50
            name_y = 12
            Helpers.draw_text(surface, event_name, self.fonts["medium"], (120, 90, 0),
                             name_x, name_y)
            
            # 剩余回合
            remaining_y = 30
            remaining_text = f"剩余 {event_remaining} 回合"
            Helpers.draw_text(surface, remaining_text, self.fonts["small"], (100, 80, 0),
                             name_x, remaining_y)
            
            current_x += event_width + 15
        
        # ===== 3. 显示效果提示 =====
        if weather_manager or event_manager:
            # 显示天气和事件的效果提示
            effect_x = current_x
            effect_y = 12
            
            effect_lines = []
            
            if weather_manager:
                weather_effects = weather_manager.get_weather_effects()
                rent_mult = weather_effects.get("rent_multiplier", 1.0)
                cost_mult = weather_effects.get("property_cost_multiplier", 1.0)
                skip_turn = weather_effects.get("skip_turn", False)
                
                if skip_turn:
                    effect_lines.append("⚠️ 全员暂停")
                else:
                    if rent_mult != 1.0:
                        rent_text = f"过路费×{rent_mult}"
                        effect_lines.append(rent_text)
                    if cost_mult != 1.0:
                        cost_text = f"购地费×{cost_mult}"
                        effect_lines.append(cost_text)
            
            if event_manager and event_manager.has_active_event():
                event_effects = event_manager.get_event_effects()
                rent_mult = event_effects.get("rent_multiplier", 1.0)
                item_discount = event_effects.get("item_discount", 1.0)
                
                if rent_mult != 1.0:
                    rent_text = f"节日过路费×{rent_mult}"
                    effect_lines.append(rent_text)
                if item_discount != 1.0:
                    discount = int((1 - item_discount) * 100)
                    discount_text = f"道具{discount}折"
                    effect_lines.append(discount_text)
            
            # 绘制效果提示
            if effect_lines:
                effect_text = " | ".join(effect_lines)
                Helpers.draw_text(surface, effect_text, self.fonts["small"], (80, 80, 100),
                                 effect_x, effect_y)
    
    def _draw_center_player_info(self, surface: pygame.Surface, players: List[Player],
                                  current_player_idx: int, turn_number: int) -> None:
        """
        在棋盘中间区域绘制玩家信息面板
        :param surface: 绘制目标表面
        :param players: 玩家列表
        :param current_player_idx: 当前玩家索引
        :param turn_number: 当前回合数
        """
        # 中间区域位置
        center_x = BOARD_X + BOARD_CORNER_SIZE
        center_y = BOARD_Y + BOARD_CORNER_SIZE
        center_width = BOARD_OUTER_WIDTH - 2 * BOARD_CORNER_SIZE
        center_height = BOARD_OUTER_HEIGHT - 2 * BOARD_CORNER_SIZE
        
        # 半透明背景
        overlay = pygame.Surface((center_width, center_height), pygame.SRCALPHA)
        overlay.fill((255, 255, 255, 30))
        surface.blit(overlay, (center_x, center_y))
        
        # 顶部：回合信息
        top_bar_height = 40
        top_bar_rect = pygame.Rect(center_x + 20, center_y + 15, center_width - 40, top_bar_height)
        
        # 装饰性顶部栏
        pygame.draw.rect(surface, (245, 240, 230), top_bar_rect, border_radius=10)
        pygame.draw.rect(surface, (200, 180, 150), top_bar_rect, width=2, border_radius=10)
        
        # 回合信息
        turn_text = f"第 {turn_number} 回合"
        Helpers.draw_text(surface, turn_text, self.fonts["medium"], (80, 60, 40),
                         top_bar_rect.centerx, top_bar_rect.centery - 2, center=True)
        
        # 计算玩家卡片布局
        num_players = len(players)
        if num_players <= 2:
            cols = 2
            rows = 1
        elif num_players == 3:
            cols = 3
            rows = 1
        else:
            cols = 2
            rows = 2
        
        # 卡片尺寸和间距
        card_width = (center_width - 80) // cols if cols > 0 else 200
        card_height = (center_height - top_bar_height - 80) // rows if rows > 0 else 120
        
        # 最小卡片尺寸
        card_width = max(card_width, 180)
        card_height = max(card_height, 100)
        
        # 计算起始位置
        start_x = center_x + (center_width - cols * card_width - (cols - 1) * 15) // 2
        start_y = center_y + top_bar_height + 35
        
        # 绘制每个玩家的卡片
        for i, player in enumerate(players):
            col = i % cols
            row = i // cols
            
            card_x = start_x + col * (card_width + 15)
            card_y = start_y + row * (card_height + 15)
            
            # 确定卡片状态
            is_current = i == current_player_idx
            is_bankrupt = player.is_bankrupt
            is_in_jail = player.is_in_jail
            
            # 卡片背景
            card_rect = pygame.Rect(card_x, card_y, card_width, card_height)
            
            if is_bankrupt:
                pygame.draw.rect(surface, (240, 240, 240), card_rect, border_radius=12)
                pygame.draw.rect(surface, (180, 180, 180), card_rect, width=1, border_radius=12)
            elif is_current:
                # 当前回合玩家：高亮显示
                pygame.draw.rect(surface, (250, 248, 240), card_rect, border_radius=12)
                pygame.draw.rect(surface, player.color, card_rect, width=3, border_radius=12)
                
                # 添加"当前回合"标记
                indicator_rect = pygame.Rect(card_x + card_width // 2 - 40, card_y - 8, 80, 16)
                pygame.draw.rect(surface, player.color, indicator_rect, border_radius=8)
                text_color = WHITE if sum(player.color) < 382 else BLACK
                Helpers.draw_text(surface, "当前回合", self.fonts["small"], text_color,
                                 indicator_rect.centerx, indicator_rect.centery - 1, center=True)
            else:
                pygame.draw.rect(surface, (248, 246, 242), card_rect, border_radius=12)
                pygame.draw.rect(surface, (200, 190, 180), card_rect, width=1, border_radius=12)
            
            # 玩家颜色条（左侧加宽，更醒目）
            color_bar_width = 10
            color_bar_rect = pygame.Rect(card_x, card_y, color_bar_width, card_height)
            if is_bankrupt:
                pygame.draw.rect(surface, (180, 180, 180), color_bar_rect, 
                                border_top_left_radius=12, border_bottom_left_radius=12)
            else:
                pygame.draw.rect(surface, player.color, color_bar_rect,
                                border_top_left_radius=12, border_bottom_left_radius=12)
            
            # 内容区域起始X
            content_x = card_x + color_bar_width + 12
            content_y = card_y + 8
            
            # 玩家名称区域：添加颜色圆点图标
            name_color = (120, 120, 120) if is_bankrupt else (60, 60, 60)
            
            # 绘制玩家颜色圆点（更形象的标识）
            dot_radius = 8
            dot_x = content_x + dot_radius
            dot_y = content_y + 4
            
            if is_bankrupt:
                pygame.draw.circle(surface, (180, 180, 180), (dot_x, dot_y), dot_radius)
                pygame.draw.circle(surface, (120, 120, 120), (dot_x, dot_y), dot_radius, width=2)
            else:
                pygame.draw.circle(surface, player.color, (dot_x, dot_y), dot_radius)
                pygame.draw.circle(surface, (50, 50, 50), (dot_x, dot_y), dot_radius, width=1)
            
            # 玩家名称（在圆点旁边）
            name_text = player.name
            
            # 添加状态标记
            status_marks = []
            if is_bankrupt:
                status_marks.append("破产")
            if is_in_jail:
                status_marks.append("监狱")
            
            if status_marks:
                name_text += f" [{','.join(status_marks)}]"
            
            Helpers.draw_text(surface, name_text, self.fonts["small"], name_color,
                             content_x + dot_radius * 2 + 6, content_y)
            
            content_y += 22
            
            # 资产信息 - 两列，带装饰图标
            col1_x = content_x
            col2_x = content_x + card_width // 2 - 20
            
            icon_size = 6
            
            # 现金 - 带金币图标
            cash_color = (0, 150, 0) if player.cash >= 0 else (200, 0, 0)
            # 绘制金币图标
            pygame.draw.circle(surface, (255, 200, 50), (col1_x + icon_size, content_y + 4), icon_size)
            pygame.draw.circle(surface, (200, 150, 0), (col1_x + icon_size, content_y + 4), icon_size, width=1)
            
            cash_text = f"现:{player.cash:,}"
            Helpers.draw_text(surface, cash_text, self.fonts["small"], cash_color, 
                             col1_x + icon_size * 2 + 4, content_y)
            
            # 存款 - 带银行图标
            # 绘制银行图标（小矩形）
            bank_icon_rect = pygame.Rect(col2_x, content_y, icon_size * 2, icon_size + 2)
            pygame.draw.rect(surface, (80, 150, 220), bank_icon_rect)
            pygame.draw.rect(surface, (50, 100, 180), bank_icon_rect, width=1)
            # 银行门
            pygame.draw.rect(surface, (50, 80, 150), 
                           (col2_x + 4, content_y + 5, 4, icon_size - 2))
            
            bank_text = f"存:{player.bank_deposit:,}"
            Helpers.draw_text(surface, bank_text, self.fonts["small"], (0, 100, 200), 
                             col2_x + icon_size * 2 + 6, content_y)
            
            content_y += 18
            
            # 总资产（高亮显示）- 带财富图标
            total_assets = player.get_total_assets()
            # 绘制财富图标（圆形加内部图案）
            pygame.draw.circle(surface, (255, 140, 0), (col1_x + icon_size, content_y + 4), icon_size + 1)
            pygame.draw.circle(surface, (200, 100, 0), (col1_x + icon_size, content_y + 4), icon_size + 1, width=1)
            
            assets_text = f"资产:{total_assets:,}"
            Helpers.draw_text(surface, assets_text, self.fonts["small"], (200, 100, 0),
                             col1_x + icon_size * 2 + 4, content_y)
            
            # 贷款信息 - 始终显示
            loan_text = f"贷:{player.loan_amount:,}"
            Helpers.draw_text(surface, loan_text, self.fonts["small"], RED if player.loan_amount > 0 else GRAY,
                             col2_x, content_y)
            
            content_y += 18
            
            # 股票信息 - 显示市值而不只是数量
            stocks_count = len(player.stocks) if hasattr(player, 'stocks') else 0
            if stocks_count > 0 and hasattr(self, 'stock_market') and self.stock_market:
                try:
                    stock_value = self.stock_market.get_player_portfolio_value(player)
                except:
                    stock_value = 0
                
                # 绘制股票图标
                pygame.draw.line(surface, GREEN, (col1_x, content_y + 2), (col1_x + 5, content_y - 2), 2)
                pygame.draw.line(surface, GREEN, (col1_x + 5, content_y - 2), (col1_x + 10, content_y + 4), 2)
                pygame.draw.line(surface, GREEN, (col1_x + 10, content_y + 4), (col1_x + 14, content_y), 2)
                
                stocks_text = f"股值:{stock_value:,}"
                Helpers.draw_text(surface, stocks_text, self.fonts["small"], (0, 150, 0),
                                 col1_x + 18, content_y)
            elif stocks_count > 0:
                # 没有stock_market时只显示数量
                pygame.draw.line(surface, GREEN, (col1_x, content_y + 2), (col1_x + 5, content_y - 2), 2)
                pygame.draw.line(surface, GREEN, (col1_x + 5, content_y - 2), (col1_x + 10, content_y + 4), 2)
                pygame.draw.line(surface, GREEN, (col1_x + 10, content_y + 4), (col1_x + 14, content_y), 2)
                
                stocks_text = f"股:{stocks_count}支"
                Helpers.draw_text(surface, stocks_text, self.fonts["small"], (0, 150, 0),
                                 col1_x + 18, content_y)
            else:
                # 地产数量 - 带房子图标
                prop_count = len(player.properties)
                mort_count = len(player.mortgaged_properties)
                
                # 绘制房子图标
                house_icon_y = content_y + 2
                # 屋顶
                house_roof = [
                    (col1_x, house_icon_y + 5),
                    (col1_x + 6, house_icon_y),
                    (col1_x + 12, house_icon_y + 5)
                ]
                pygame.draw.polygon(surface, (180, 120, 60), house_roof)
                # 墙
                house_wall = pygame.Rect(col1_x + 1, house_icon_y + 5, 10, 7)
                pygame.draw.rect(surface, (200, 160, 100), house_wall)
                
                prop_text = f"地产:{prop_count}处"
                if mort_count > 0:
                    prop_text += f"(抵{mort_count})"
                Helpers.draw_text(surface, prop_text, self.fonts["small"], (80, 80, 80),
                                 col1_x + 16, content_y)
            
            # 显示建筑等级预览（如果有地产）
            prop_count = len(player.properties)
            if prop_count > 0 and stocks_count == 0:
                # 统计建筑数量
                building_counts = {0: 0, 1: 0, 2: 0, 3: 0, 4: 0}
                for prop_id, level in player.properties.items():
                    building_counts[level] += 1
                
                total_buildings = building_counts[1] + building_counts[2] + building_counts[3]
                hotels = building_counts[4]
                
                build_text = ""
                if total_buildings > 0:
                    build_text += f"房{total_buildings}"
                if hotels > 0:
                    build_text += f" 店{hotels}"
                
                if build_text:
                    Helpers.draw_text(surface, build_text, self.fonts["small"], (100, 60, 0),
                                     col2_x, content_y)
    
    def _draw_dice(self, surface: pygame.Surface, dice_manager: DiceManager) -> None:
        """
        绘制骰子
        :param surface: 绘制目标表面
        :param dice_manager: 骰子管理器
        """
        # 骰子背景框 - 美化
        dice_bg_rect = pygame.Rect(self.dice_x, self.dice_y, 
                                   self.sidebar_width, 80)
        pygame.draw.rect(surface, (252, 248, 245), dice_bg_rect, border_radius=12)
        pygame.draw.rect(surface, (200, 160, 120), dice_bg_rect, width=2, border_radius=12)
        
        # 标题
        Helpers.draw_text(surface, "🎲 骰子", self.fonts["small"], (100, 70, 50),
                         self.dice_x + 12, self.dice_y + 8)
        
        # 绘制两个骰子
        dice_manager.draw_both_dice(surface, 
                                     self.dice_x + 20, 
                                     self.dice_y + 28,
                                     spacing=15,
                                     size=self.dice_size)
        
        # 如果有结果，显示总点数
        if dice_manager.dice1_value > 0 and dice_manager.dice2_value > 0:
            total = dice_manager.dice1_value + dice_manager.dice2_value
            total_text = f"点数: {total}"
            Helpers.draw_text(surface, total_text, self.fonts["medium"], (70, 50, 30),
                             self.dice_x + self.dice_size * 2 + 55, 
                             self.dice_y + 32)
            
            if dice_manager.is_double():
                # 双倍标记 - 美化
                double_bg = pygame.Rect(self.dice_x + self.dice_size * 2 + 50, 
                                       self.dice_y + 52, 60, 22)
                pygame.draw.rect(surface, (245, 80, 80), double_bg, border_radius=6)
                Helpers.draw_text(surface, "双倍!", self.fonts["small"], WHITE,
                                 self.dice_x + self.dice_size * 2 + 58, 
                                 self.dice_y + 56)
    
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
        buttons = []
        if self.current_state == UIState.MAIN_MENU:
            buttons = self.buttons.get("main_menu", [])
        elif self.current_state == UIState.MAP_SELECT:
            buttons = self.buttons.get("map_select", [])
            if event.type == pygame.MOUSEBUTTONDOWN:
                for button in buttons:
                    if button.rect.collidepoint(event.pos):
                        if button.text == "城市地图":
                            self.selected_map_type = MapType.CITY
                            return True
                        elif button.text == "星际地图":
                            self.selected_map_type = MapType.SPACE
                            return True
        elif self.current_state == UIState.PLAYER_SELECT:
            buttons = self.buttons.get("player_select", [])
            if event.type == pygame.MOUSEBUTTONDOWN:
                for button in buttons:
                    if button.rect.collidepoint(event.pos):
                        if button.text in ["2人", "3人", "4人"]:
                            num_players = int(button.text[0])
                            self.create_player_type_buttons(num_players)
                            return True
                        elif hasattr(button, 'is_ai_button'):
                            self._toggle_player_type(button.player_index, button.is_ai_button)
                            return True
        elif self.current_state == UIState.GAMEPLAY:
            buttons = self.buttons.get("gameplay", [])
        elif self.current_state == UIState.PAUSE:
            buttons = self.buttons.get("pause", [])
        
        for button in buttons:
            if button.handle_event(event):
                return True
        
        return False
    
    def _toggle_player_type(self, player_index: int, is_ai_button: bool) -> None:
        """
        切换玩家类型（人类/AI
        :param player_index: 玩家索引
        :param is_ai_button: 是否点击的是AI按钮
        """
        if 0 <= player_index < len(self.player_configs):
            config = self.player_configs[player_index]
            
            if is_ai_button:
                config["is_ai"] = True
                config["ai_difficulty"] = "hard"
            else:
                config["is_ai"] = False
                config["ai_difficulty"] = None
            
            # 更新对应按钮的颜色
            for button in self.buttons.get("player_select", []):
                if hasattr(button, 'player_index') and button.player_index == player_index:
                    if button.is_ai_button:
                        button.bg_color = BLUE if config["is_ai"] else LIGHT_GRAY
                        button.text_color = WHITE if config["is_ai"] else BLACK
                    else:
                        button.bg_color = GREEN if not config["is_ai"] else LIGHT_GRAY
                        button.text_color = WHITE if not config["is_ai"] else BLACK
    
    # ==================== 交易界面 ====================
    
    def init_trade_ui(self, players: List[Player], current_player_idx: int) -> None:
        """
        初始化交易界面
        :param players: 玩家列表
        :param current_player_idx: 当前玩家索引
        """
        self.trade_phase = "select_target"  # select_target, create_offer, waiting_response
        self.trade_target_idx = -1
        self.trade_offer = None
        self.trade_players = players
        self.trade_current_idx = current_player_idx
        
        # 选中的物品
        self.selected_offer_props: List[int] = []
        self.selected_offer_gold: int = 0
        self.selected_offer_items: Dict[str, int] = {}
        
        self.selected_request_props: List[int] = []
        self.selected_request_gold: int = 0
        self.selected_request_items: Dict[str, int] = {}
    
    def draw_trade_interface(self, surface: pygame.Surface) -> None:
        """
        绘制交易界面
        :param surface: 绘制目标表面
        """
        # 半透明遮罩
        overlay = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))
        
        if self.trade_phase == "select_target":
            self._draw_trade_target_select(surface)
        elif self.trade_phase == "create_offer":
            self._draw_trade_offer_create(surface)
        elif self.trade_phase == "waiting_response":
            self._draw_trade_waiting_response(surface)
        elif self.trade_phase == "incoming_trade":
            self._draw_trade_incoming(surface)
    
    def _draw_trade_target_select(self, surface: pygame.Surface) -> None:
        """
        绘制交易目标选择界面
        :param surface: 绘制目标表面
        """
        panel_width = 500
        panel_height = 400
        panel_x = (self.screen_width - panel_width) // 2
        panel_y = (self.screen_height - panel_height) // 2
        
        # 面板背景
        panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
        Helpers.draw_rounded_rect(surface, (250, 248, 245), panel_rect, 15)
        pygame.draw.rect(surface, (100, 80, 60), panel_rect, width=3, border_radius=15)
        
        # 标题
        Helpers.draw_text(surface, "选择交易对象", self.fonts["large"], (80, 60, 40),
                         panel_x + panel_width // 2, panel_y + 35, center=True)
        
        # 绘制可选玩家按钮
        button_width = 200
        button_height = 50
        spacing = 20
        
        current_player = self.trade_players[self.trade_current_idx]
        
        y = panel_y + 80
        
        # 存储目标按钮
        self.trade_target_buttons = []
        
        for i, player in enumerate(self.trade_players):
            if i == self.trade_current_idx or player.is_bankrupt:
                continue
            
            btn_rect = pygame.Rect(
                panel_x + (panel_width - button_width) // 2,
                y,
                button_width,
                button_height
            )
            
            # 按钮背景
            pygame.draw.rect(surface, player.color, btn_rect, border_radius=8)
            pygame.draw.rect(surface, (50, 50, 50), btn_rect, width=2, border_radius=8)
            
            # 玩家名称
            text_color = WHITE if sum(player.color) < 382 else BLACK
            Helpers.draw_text(surface, f"与 {player.name} 交易", self.fonts["medium"], text_color,
                             btn_rect.centerx, btn_rect.centery, center=True)
            
            # 存储按钮信息
            self.trade_target_buttons.append({
                "rect": btn_rect,
                "target_idx": i
            })
            
            y += button_height + spacing
        
        # 取消按钮
        cancel_rect = pygame.Rect(
            panel_x + (panel_width - button_width) // 2,
            panel_y + panel_height - 70,
            button_width,
            button_height
        )
        pygame.draw.rect(surface, (200, 100, 100), cancel_rect, border_radius=8)
        pygame.draw.rect(surface, (100, 50, 50), cancel_rect, width=2, border_radius=8)
        Helpers.draw_text(surface, "取消", self.fonts["medium"], WHITE,
                         cancel_rect.centerx, cancel_rect.centery, center=True)
        
        self.trade_cancel_button = cancel_rect
    
    def _draw_trade_offer_create(self, surface: pygame.Surface) -> None:
        """
        绘制交易报价创建界面
        :param surface: 绘制目标表面
        """
        panel_width = 700
        panel_height = 550
        panel_x = (self.screen_width - panel_width) // 2
        panel_y = (self.screen_height - panel_height) // 2
        
        # 面板背景
        panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
        Helpers.draw_rounded_rect(surface, (245, 250, 255), panel_rect, 15)
        pygame.draw.rect(surface, (80, 100, 150), panel_rect, width=3, border_radius=15)
        
        # 标题
        target_player = self.trade_players[self.trade_target_idx]
        current_player = self.trade_players[self.trade_current_idx]
        
        title_text = f"创建交易报价 - 与 {target_player.name}"
        Helpers.draw_text(surface, title_text, self.fonts["large"], (50, 60, 100),
                         panel_x + panel_width // 2, panel_y + 30, center=True)
        
        # 分隔线
        mid_x = panel_x + panel_width // 2
        pygame.draw.line(surface, (150, 150, 180),
                        (mid_x, panel_y + 60), (mid_x, panel_y + panel_height - 80), 2)
        
        # 左侧：我给出的
        left_x = panel_x + 20
        right_x = mid_x + 20
        col_width = panel_width // 2 - 40
        
        Helpers.draw_text(surface, "我给出的", self.fonts["medium"], (50, 100, 50),
                         left_x + col_width // 2, panel_y + 70, center=True)
        
        Helpers.draw_text(surface, "我想要的", self.fonts["medium"], (100, 50, 50),
                         right_x + col_width // 2, panel_y + 70, center=True)
        
        # 初始化点击区域列表（每次绘制都清空重建）
        self.trade_click_offer_props = []
        self.trade_click_request_props = []
        
        # 绘制地产列表
        base_y = panel_y + 100
        
        # 我给出的地产
        Helpers.draw_text(surface, "地产:", self.fonts["small"], DARK_GRAY,
                         left_x, base_y)
        
        y_left = base_y + 25
        
        for prop_id in current_player.properties:
            prop_data = BOARD_DATA[prop_id]
            prop_name = prop_data.get("name", "未知")
            building_level = current_player.properties.get(prop_id, 0)
            building_names = ["空地", "小屋", "楼房", "大厦", "酒店"]
            
            prop_rect = pygame.Rect(left_x, y_left, col_width - 10, 25)
            
            # 检查是否选中
            is_selected = prop_id in self.selected_offer_props
            
            if is_selected:
                pygame.draw.rect(surface, (180, 255, 180), prop_rect, border_radius=4)
                pygame.draw.rect(surface, (50, 150, 50), prop_rect, width=2, border_radius=4)
            else:
                pygame.draw.rect(surface, (240, 240, 240), prop_rect, border_radius=4)
                pygame.draw.rect(surface, (180, 180, 180), prop_rect, width=1, border_radius=4)
            
            display_text = f"{prop_name} ({building_names[building_level]})"
            Helpers.draw_text(surface, display_text, self.fonts["small"], BLACK,
                             left_x + 5, y_left + 4)
            
            # 存储可点击区域
            self.trade_click_offer_props.append({
                "rect": prop_rect,
                "prop_id": prop_id,
                "type": "offer_prop"
            })
            
            y_left += 30
        
        # 我想要的地产（目标玩家的地产）
        Helpers.draw_text(surface, "地产:", self.fonts["small"], DARK_GRAY,
                         right_x, base_y)
        
        y_right = base_y + 25
        
        for prop_id in target_player.properties:
            prop_data = BOARD_DATA[prop_id]
            prop_name = prop_data.get("name", "未知")
            building_level = target_player.properties.get(prop_id, 0)
            building_names = ["空地", "小屋", "楼房", "大厦", "酒店"]
            
            prop_rect = pygame.Rect(right_x, y_right, col_width - 10, 25)
            
            # 检查是否选中
            is_selected = prop_id in self.selected_request_props
            
            if is_selected:
                pygame.draw.rect(surface, (255, 180, 180), prop_rect, border_radius=4)
                pygame.draw.rect(surface, (150, 50, 50), prop_rect, width=2, border_radius=4)
            else:
                pygame.draw.rect(surface, (240, 240, 240), prop_rect, border_radius=4)
                pygame.draw.rect(surface, (180, 180, 180), prop_rect, width=1, border_radius=4)
            
            display_text = f"{prop_name} ({building_names[building_level]})"
            Helpers.draw_text(surface, display_text, self.fonts["small"], BLACK,
                             right_x + 5, y_right + 4)
            
            self.trade_click_request_props.append({
                "rect": prop_rect,
                "prop_id": prop_id,
                "type": "request_prop"
            })
            
            y_right += 30
        
        # 金币输入区域
        # 简化：固定金额选择
        gold_y = panel_y + panel_height - 150
        
        # 我给出的金币
        gold_btn_width = 60
        gold_btn_height = 30
        
        # 我给出的金币
        Helpers.draw_text(surface, f"金币: {self.selected_offer_gold:,}", self.fonts["small"], BLACK,
                         left_x + col_width // 2, gold_y, center=True)
        
        # 增减按钮
        offer_minus_rect = pygame.Rect(left_x + 30, gold_y - 15, gold_btn_width, gold_btn_height)
        offer_plus_rect = pygame.Rect(left_x + col_width - 90, gold_y - 15, gold_btn_width, gold_btn_height)
        
        pygame.draw.rect(surface, (200, 200, 200), offer_minus_rect, border_radius=4)
        pygame.draw.rect(surface, (200, 200, 200), offer_plus_rect, border_radius=4)
        
        Helpers.draw_text(surface, "-1000", self.fonts["small"], BLACK,
                         offer_minus_rect.centerx, offer_minus_rect.centery, center=True)
        Helpers.draw_text(surface, "+1000", self.fonts["small"], BLACK,
                         offer_plus_rect.centerx, offer_plus_rect.centery, center=True)
        
        # 我想要的金币
        Helpers.draw_text(surface, f"金币: {self.selected_request_gold:,}", self.fonts["small"], BLACK,
                         right_x + col_width // 2, gold_y, center=True)
        
        request_minus_rect = pygame.Rect(right_x + 30, gold_y - 15, gold_btn_width, gold_btn_height)
        request_plus_rect = pygame.Rect(right_x + col_width - 90, gold_y - 15, gold_btn_width, gold_btn_height)
        
        pygame.draw.rect(surface, (200, 200, 200), request_minus_rect, border_radius=4)
        pygame.draw.rect(surface, (200, 200, 200), request_plus_rect, border_radius=4)
        
        Helpers.draw_text(surface, "-1000", self.fonts["small"], BLACK,
                         request_minus_rect.centerx, request_minus_rect.centery, center=True)
        Helpers.draw_text(surface, "+1000", self.fonts["small"], BLACK,
                         request_plus_rect.centerx, request_plus_rect.centery, center=True)
        
        # 存储金币按钮
        self.trade_gold_buttons = [
            {"rect": offer_minus_rect, "type": "offer_minus"},
            {"rect": offer_plus_rect, "type": "offer_plus"},
            {"rect": request_minus_rect, "type": "request_minus"},
            {"rect": request_plus_rect, "type": "request_plus"},
        ]
        
        # 底部按钮
        btn_width = 120
        btn_height = 40
        btn_y = panel_y + panel_height - 60
        btn_spacing = 20
        
        # 发送报价按钮
        send_rect = pygame.Rect(
            panel_x + panel_width // 2 - btn_width - btn_spacing // 2,
            btn_y,
            btn_width,
            btn_height
        )
        pygame.draw.rect(surface, GREEN, send_rect, border_radius=8)
        pygame.draw.rect(surface, (0, 100, 0), send_rect, width=2, border_radius=8)
        Helpers.draw_text(surface, "发送报价", self.fonts["medium"], WHITE,
                         send_rect.centerx, send_rect.centery, center=True)
        
        # 取消按钮
        cancel_rect = pygame.Rect(
            panel_x + panel_width // 2 + btn_spacing // 2,
            btn_y,
            btn_width,
            btn_height
        )
        pygame.draw.rect(surface, (200, 100, 100), cancel_rect, border_radius=8)
        pygame.draw.rect(surface, (100, 50, 50), cancel_rect, width=2, border_radius=8)
        Helpers.draw_text(surface, "取消", self.fonts["medium"], WHITE,
                         cancel_rect.centerx, cancel_rect.centery, center=True)
        
        self.trade_send_button = send_rect
        self.trade_cancel_button = cancel_rect
    
    def _draw_trade_waiting_response(self, surface: pygame.Surface) -> None:
        """
        绘制等待对方回应的界面
        :param surface: 绘制目标表面
        """
        panel_width = 450
        panel_height = 300
        panel_x = (self.screen_width - panel_width) // 2
        panel_y = (self.screen_height - panel_height) // 2
        
        # 面板背景
        panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
        Helpers.draw_rounded_rect(surface, (250, 248, 245), panel_rect, 15)
        pygame.draw.rect(surface, (100, 80, 60), panel_rect, width=3, border_radius=15)
        
        # 标题
        target_player = self.trade_players[self.trade_target_idx]
        Helpers.draw_text(surface, "等待对方回应...", self.fonts["large"], (80, 60, 40),
                         panel_x + panel_width // 2, panel_y + 40, center=True)
        
        Helpers.draw_text(surface, f"交易对象: {target_player.name}", self.fonts["medium"], DARK_GRAY,
                         panel_x + panel_width // 2, panel_y + 80, center=True)
        
        # 交易内容
        if self.trade_offer:
            desc = self.trade_offer.get_description()
            # 分行显示
            y = panel_y + 120
            for line in desc.split(" | "):
                Helpers.draw_text(surface, line, self.fonts["small"], BLACK,
                                 panel_x + panel_width // 2, y, center=True)
                y += 25
        
        # 如果是AI玩家，显示思考提示
        if target_player.is_ai():
            Helpers.draw_text(surface, "AI正在思考...", self.fonts["medium"], ORANGE,
                             panel_x + panel_width // 2, panel_y + panel_height - 60, center=True)
        
        # 取消按钮
        btn_width = 120
        btn_height = 40
        
        cancel_rect = pygame.Rect(
            panel_x + (panel_width - btn_width) // 2,
            panel_y + panel_height - 50,
            btn_width,
            btn_height
        )
        pygame.draw.rect(surface, (200, 100, 100), cancel_rect, border_radius=8)
        pygame.draw.rect(surface, (100, 50, 50), cancel_rect, width=2, border_radius=8)
        Helpers.draw_text(surface, "取消交易", self.fonts["medium"], WHITE,
                         cancel_rect.centerx, cancel_rect.centery, center=True)
        
        self.trade_cancel_button = cancel_rect
    
    def _draw_trade_incoming(self, surface: pygame.Surface) -> None:
        """
        绘制收到交易报价的界面
        :param surface: 绘制目标表面
        """
        panel_width = 550
        panel_height = 400
        panel_x = (self.screen_width - panel_width) // 2
        panel_y = (self.screen_height - panel_height) // 2
        
        # 面板背景
        panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
        Helpers.draw_rounded_rect(surface, (245, 250, 255), panel_rect, 15)
        pygame.draw.rect(surface, (255, 140, 0), panel_rect, width=3, border_radius=15)
        
        # 标题
        initiator_player = self.trade_players[self.trade_initiator_idx]
        
        Helpers.draw_text(surface, "收到交易报价！", self.fonts["large"], (255, 100, 0),
                         panel_x + panel_width // 2, panel_y + 40, center=True)
        
        Helpers.draw_text(surface, f"来自: {initiator_player.name}", self.fonts["medium"], DARK_GRAY,
                         panel_x + panel_width // 2, panel_y + 80, center=True)
        
        # 交易内容
        if self.trade_offer:
            desc = self.trade_offer.get_description()
            
            y = panel_y + 120
            
            # 分隔线
            mid_x = panel_x + panel_width // 2
            pygame.draw.line(surface, (180, 180, 200),
                            (panel_x + 30, y - 10), (panel_x + panel_width - 30, y - 10), 1)
            
            # 显示内容
            for line in desc.split(" | "):
                Helpers.draw_text(surface, line, self.fonts["small"], BLACK,
                                 panel_x + panel_width // 2, y, center=True)
                y += 25
        
        # 底部按钮
        btn_width = 120
        btn_height = 45
        btn_y = panel_y + panel_height - 70
        btn_spacing = 30
        
        # 接受按钮
        accept_rect = pygame.Rect(
            panel_x + panel_width // 2 - btn_width * 1.5 - btn_spacing,
            btn_y,
            btn_width,
            btn_height
        )
        pygame.draw.rect(surface, GREEN, accept_rect, border_radius=8)
        pygame.draw.rect(surface, (0, 100, 0), accept_rect, width=2, border_radius=8)
        Helpers.draw_text(surface, "接受", self.fonts["medium"], WHITE,
                         accept_rect.centerx, accept_rect.centery, center=True)
        
        # 拒绝按钮
        reject_rect = pygame.Rect(
            panel_x + panel_width // 2 - btn_width // 2,
            btn_y,
            btn_width,
            btn_height
        )
        pygame.draw.rect(surface, (200, 100, 100), reject_rect, border_radius=8)
        pygame.draw.rect(surface, (100, 50, 50), reject_rect, width=2, border_radius=8)
        Helpers.draw_text(surface, "拒绝", self.fonts["medium"], WHITE,
                         reject_rect.centerx, reject_rect.centery, center=True)
        
        # 还价按钮
        counter_rect = pygame.Rect(
            panel_x + panel_width // 2 + btn_width // 2 + btn_spacing,
            btn_y,
            btn_width,
            btn_height
        )
        pygame.draw.rect(surface, ORANGE, counter_rect, border_radius=8)
        pygame.draw.rect(surface, (150, 100, 0), counter_rect, width=2, border_radius=8)
        Helpers.draw_text(surface, "还价", self.fonts["medium"], WHITE,
                         counter_rect.centerx, counter_rect.centery, center=True)
        
        self.trade_accept_button = accept_rect
        self.trade_reject_button = reject_rect
        self.trade_counter_button = counter_rect
    
    def handle_trade_click(self, mouse_pos: Tuple[int, int]) -> Optional[str]:
        """
        处理交易界面的点击
        :param mouse_pos: 鼠标位置
        :return: 操作结果描述
        """
        if self.trade_phase == "select_target":
            # 检查目标按钮
            if hasattr(self, 'trade_target_buttons'):
                for btn_info in self.trade_target_buttons:
                    if btn_info["rect"].collidepoint(mouse_pos):
                        self.trade_target_idx = btn_info["target_idx"]
                        self.trade_phase = "create_offer"
                        # 重置选择
                        self.selected_offer_props = []
                        self.selected_offer_gold = 0
                        self.selected_request_props = []
                        self.selected_request_gold = 0
                        return "target_selected"
            
            # 取消按钮
            if hasattr(self, 'trade_cancel_button') and self.trade_cancel_button.collidepoint(mouse_pos):
                return "cancel"
        
        elif self.trade_phase == "create_offer":
            # 检查地产选择
            if hasattr(self, 'trade_click_offer_props'):
                for item in self.trade_click_offer_props:
                    if item["rect"].collidepoint(mouse_pos):
                        prop_id = item["prop_id"]
                        if prop_id in self.selected_offer_props:
                            self.selected_offer_props.remove(prop_id)
                        else:
                            self.selected_offer_props.append(prop_id)
                        return "prop_toggle"
            
            if hasattr(self, 'trade_click_request_props'):
                for item in self.trade_click_request_props:
                    if item["rect"].collidepoint(mouse_pos):
                        prop_id = item["prop_id"]
                        if prop_id in self.selected_request_props:
                            self.selected_request_props.remove(prop_id)
                        else:
                            self.selected_request_props.append(prop_id)
                        return "prop_toggle"
            
            # 检查金币按钮
            if hasattr(self, 'trade_gold_buttons'):
                for btn in self.trade_gold_buttons:
                    if btn["rect"].collidepoint(mouse_pos):
                        btn_type = btn["type"]
                        if btn_type == "offer_minus":
                            self.selected_offer_gold = max(0, self.selected_offer_gold - 1000)
                        elif btn_type == "offer_plus":
                            self.selected_offer_gold += 1000
                        elif btn_type == "request_minus":
                            self.selected_request_gold = max(0, self.selected_request_gold - 1000)
                        elif btn_type == "request_plus":
                            self.selected_request_gold += 1000
                        return "gold_adjust"
            
            # 发送按钮
            if hasattr(self, 'trade_send_button') and self.trade_send_button.collidepoint(mouse_pos):
                return "send_offer"
            
            # 取消按钮
            if hasattr(self, 'trade_cancel_button') and self.trade_cancel_button.collidepoint(mouse_pos):
                return "cancel"
        
        elif self.trade_phase == "waiting_response":
            if hasattr(self, 'trade_cancel_button') and self.trade_cancel_button.collidepoint(mouse_pos):
                return "cancel"
        
        elif self.trade_phase == "incoming_trade":
            if hasattr(self, 'trade_accept_button') and self.trade_accept_button.collidepoint(mouse_pos):
                return "accept"
            
            if hasattr(self, 'trade_reject_button') and self.trade_reject_button.collidepoint(mouse_pos):
                return "reject"
            
            if hasattr(self, 'trade_counter_button') and self.trade_counter_button.collidepoint(mouse_pos):
                return "counter"
        
        return None
    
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
    
    # ==================== 股市界面 ====================
    
    def init_stock_market_ui(self, player, stock_market) -> None:
        """
        初始化股市界面
        :param player: 当前玩家
        :param stock_market: 股市管理器
        """
        self.stock_market_player = player
        self.stock_market = stock_market
        
        self.stock_market_data = {
            "selected_stock_id": None,
            "action_mode": None,
            "trade_quantity": 1,
            "show_portfolio": False,
        }
        
        self.stock_click_areas = []
        self.stock_action_buttons = []
    
    def draw_stock_market(self, surface: pygame.Surface) -> None:
        """
        绘制股市界面
        :param surface: 绘制目标表面
        """
        surface.fill((245, 247, 250))
        
        panel_width = 1200
        panel_height = 800
        panel_x = (self.screen_width - panel_width) // 2
        panel_y = (self.screen_height - panel_height) // 2
        
        panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
        Helpers.draw_rounded_rect(surface, (250, 252, 255), panel_rect, 15)
        pygame.draw.rect(surface, (80, 100, 150), panel_rect, width=3, border_radius=15)
        
        title_y = panel_y + 25
        Helpers.draw_text(surface, "📈 股票市场", self.fonts["large"], (50, 80, 120),
                         panel_x + panel_width // 2, title_y, center=True)
        
        player = self.stock_market_player
        if player:
            info_y = panel_y + 65
            cash_text = f"现金: ¥{player.cash:,}"
            bank_text = f"存款: ¥{player.bank_deposit:,}"
            loan_text = f"贷款: ¥{player.loan_amount:,}"
            
            portfolio_value = self.stock_market.get_player_portfolio_value(player)
            stock_text = f"股票市值: ¥{portfolio_value:,}"
            
            total_assets = player.get_total_assets()
            assets_text = f"总资产: ¥{total_assets:,}"
            
            info_x_start = panel_x + 50
            info_spacing = 180
            
            Helpers.draw_text(surface, cash_text, self.fonts["small"], (0, 150, 0),
                             info_x_start, info_y)
            Helpers.draw_text(surface, bank_text, self.fonts["small"], (0, 100, 200),
                             info_x_start + info_spacing, info_y)
            Helpers.draw_text(surface, loan_text, self.fonts["small"], (200, 50, 50),
                             info_x_start + info_spacing * 2, info_y)
            Helpers.draw_text(surface, stock_text, self.fonts["small"], (100, 100, 200),
                             info_x_start + info_spacing * 3, info_y)
            Helpers.draw_text(surface, assets_text, self.fonts["small"], (200, 100, 0),
                             info_x_start + info_spacing * 4, info_y)
        
        mid_y = panel_y + 100
        pygame.draw.line(surface, (180, 180, 200),
                        (panel_x + 30, mid_y), (panel_x + panel_width - 30, mid_y), 2)
        
        left_width = 700
        left_x = panel_x + 30
        left_y = mid_y + 20
        
        right_x = left_x + left_width + 30
        right_width = panel_width - left_width - 90
        
        portfolio_toggle_rect = pygame.Rect(right_x, left_y, 120, 30)
        if self.stock_market_data["show_portfolio"]:
            pygame.draw.rect(surface, (100, 149, 237), portfolio_toggle_rect, border_radius=5)
            Helpers.draw_text(surface, "持仓", self.fonts["small"], WHITE,
                             portfolio_toggle_rect.centerx, portfolio_toggle_rect.centery, center=True)
        else:
            pygame.draw.rect(surface, (200, 200, 200), portfolio_toggle_rect, border_radius=5)
            Helpers.draw_text(surface, "行情", self.fonts["small"], BLACK,
                             portfolio_toggle_rect.centerx, portfolio_toggle_rect.centery, center=True)
        
        self.stock_toggle_button = portfolio_toggle_rect
        
        if self.stock_market_data["show_portfolio"]:
            self._draw_portfolio_panel(surface, left_x, left_y, left_width, panel_height - mid_y - 50)
        else:
            self._draw_market_panel(surface, left_x, left_y, left_width, panel_height - mid_y - 50)
        
        self._draw_stock_detail_panel(surface, right_x, left_y + 40, right_width, 400)
        
        close_rect = pygame.Rect(
            panel_x + panel_width - 140,
            panel_y + panel_height - 55,
            120,
            35
        )
        pygame.draw.rect(surface, (200, 80, 80), close_rect, border_radius=8)
        pygame.draw.rect(surface, (150, 50, 50), close_rect, width=2, border_radius=8)
        Helpers.draw_text(surface, "关闭 [ESC]", self.fonts["small"], WHITE,
                         close_rect.centerx, close_rect.centery, center=True)
        
        self.stock_close_button = close_rect
    
    def _draw_market_panel(self, surface: pygame.Surface, x: int, y: int, 
                            width: int, height: int) -> None:
        """
        绘制市场行情面板
        :param surface: 绘制目标表面
        :param x: X坐标
        :param y: Y坐标
        :param width: 宽度
        :param height: 高度
        """
        panel_rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(surface, (255, 255, 255), panel_rect, border_radius=8)
        pygame.draw.rect(surface, (200, 200, 220), panel_rect, width=2, border_radius=8)
        
        Helpers.draw_text(surface, "市场行情", self.fonts["medium"], (50, 80, 120),
                         x + width // 2, y + 15, center=True)
        
        header_y = y + 50
        col_xs = [x + 30, x + 150, x + 280, x + 400, x + 500, x + 600]
        headers = ["图标", "名称", "价格", "涨跌幅", "风险", "操作"]
        
        for i, header in enumerate(headers):
            Helpers.draw_text(surface, header, self.fonts["small"], DARK_GRAY,
                             col_xs[i], header_y)
        
        self.stock_click_areas = []
        
        stocks = self.stock_market.get_all_stocks()
        row_height = 35
        start_y = header_y + 25
        
        for i, stock in enumerate(stocks):
            row_y = start_y + i * row_height
            if row_y + row_height > y + height - 10:
                break
            
            is_selected = self.stock_market_data["selected_stock_id"] == stock["id"]
            
            row_rect = pygame.Rect(x + 5, row_y - 5, width - 10, row_height)
            
            if is_selected:
                pygame.draw.rect(surface, (220, 240, 255), row_rect, border_radius=5)
                pygame.draw.rect(surface, (100, 149, 237), row_rect, width=2, border_radius=5)
            
            sector_color = STOCK_SECTOR_COLORS.get(stock["sector"], GRAY)
            icon_text = stock["icon"]
            Helpers.draw_text(surface, icon_text, self.fonts["medium"], sector_color,
                             col_xs[0] + 10, row_y)
            
            name_text = stock["name"]
            Helpers.draw_text(surface, name_text, self.fonts["small"], BLACK,
                             col_xs[1], row_y)
            
            price_text = f"¥{stock['current_price']:,}"
            Helpers.draw_text(surface, price_text, self.fonts["small"], BLACK,
                             col_xs[2], row_y)
            
            change_pct = stock["change_percent"] * 100
            if stock["trend"].value == "up":
                change_text = f"+{change_pct:.1f}%"
                change_color = GREEN
            elif stock["trend"].value == "down":
                change_text = f"{change_pct:.1f}%"
                change_color = RED
            else:
                change_text = "0.0%"
                change_color = DARK_GRAY
            
            Helpers.draw_text(surface, change_text, self.fonts["small"], change_color,
                             col_xs[3], row_y)
            
            risk_color = STOCK_RISK_COLORS.get(stock["risk_level"], GRAY)
            risk_text = stock["risk_level"]
            if risk_text == "low":
                risk_text = "低"
            elif risk_text == "medium":
                risk_text = "中"
            elif risk_text == "high":
                risk_text = "高"
            
            Helpers.draw_text(surface, risk_text, self.fonts["small"], risk_color,
                             col_xs[4], row_y)
            
            buy_btn_rect = pygame.Rect(col_xs[5] - 10, row_y - 3, 50, 25)
            pygame.draw.rect(surface, GREEN, buy_btn_rect, border_radius=4)
            Helpers.draw_text(surface, "买入", self.fonts["small"], WHITE,
                             buy_btn_rect.centerx, buy_btn_rect.centery, center=True)
            
            self.stock_click_areas.append({
                "rect": row_rect,
                "stock_id": stock["id"],
                "type": "select",
            })
            self.stock_click_areas.append({
                "rect": buy_btn_rect,
                "stock_id": stock["id"],
                "type": "buy",
            })
    
    def _draw_portfolio_panel(self, surface: pygame.Surface, x: int, y: int,
                               width: int, height: int) -> None:
        """
        绘制持仓面板
        :param surface: 绘制目标表面
        :param x: X坐标
        :param y: Y坐标
        :param width: 宽度
        :param height: 高度
        """
        panel_rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(surface, (255, 255, 255), panel_rect, border_radius=8)
        pygame.draw.rect(surface, (200, 200, 220), panel_rect, width=2, border_radius=8)
        
        portfolio_value = self.stock_market.get_player_portfolio_value(self.stock_market_player)
        title_text = f"我的持仓 (市值: ¥{portfolio_value:,})"
        Helpers.draw_text(surface, title_text, self.fonts["medium"], (50, 150, 50),
                         x + width // 2, y + 15, center=True)
        
        header_y = y + 50
        col_xs = [x + 30, x + 120, x + 220, x + 320, x + 420, x + 520, x + 620]
        headers = ["图标", "名称", "数量", "成本", "现价", "盈亏", "操作"]
        
        for i, header in enumerate(headers):
            Helpers.draw_text(surface, header, self.fonts["small"], DARK_GRAY,
                             col_xs[i], header_y)
        
        self.stock_click_areas = []
        
        holdings = self.stock_market.get_player_stocks_summary(self.stock_market_player)
        
        if not holdings:
            empty_y = header_y + 50
            Helpers.draw_text(surface, "暂无持仓，点击'行情'查看可购买股票", 
                             self.fonts["medium"], GRAY,
                             x + width // 2, empty_y, center=True)
            return
        
        row_height = 35
        start_y = header_y + 25
        
        for i, holding in enumerate(holdings):
            row_y = start_y + i * row_height
            if row_y + row_height > y + height - 10:
                break
            
            is_selected = self.stock_market_data["selected_stock_id"] == holding["stock_id"]
            
            row_rect = pygame.Rect(x + 5, row_y - 5, width - 10, row_height)
            
            if is_selected:
                pygame.draw.rect(surface, (220, 255, 220), row_rect, border_radius=5)
                pygame.draw.rect(surface, GREEN, row_rect, width=2, border_radius=5)
            
            icon_text = holding["icon"]
            Helpers.draw_text(surface, icon_text, self.fonts["medium"], 
                             STOCK_SECTOR_COLORS.get(holding["sector"], GRAY),
                             col_xs[0] + 10, row_y)
            
            name_text = holding["name"]
            Helpers.draw_text(surface, name_text, self.fonts["small"], BLACK,
                             col_xs[1], row_y)
            
            quantity_text = f"{holding['quantity']}股"
            Helpers.draw_text(surface, quantity_text, self.fonts["small"], BLACK,
                             col_xs[2], row_y)
            
            cost_text = f"¥{holding['cost_price']:,}"
            Helpers.draw_text(surface, cost_text, self.fonts["small"], BLACK,
                             col_xs[3], row_y)
            
            current_text = f"¥{holding['current_price']:,}"
            Helpers.draw_text(surface, current_text, self.fonts["small"], BLACK,
                             col_xs[4], row_y)
            
            pl = holding["profit_loss"]
            pl_pct = holding["profit_loss_percent"] * 100
            
            if pl >= 0:
                pl_text = f"+¥{pl:,} (+{pl_pct:.1f}%)"
                pl_color = GREEN
            else:
                pl_text = f"¥{pl:,} ({pl_pct:.1f}%)"
                pl_color = RED
            
            Helpers.draw_text(surface, pl_text, self.fonts["small"], pl_color,
                             col_xs[5], row_y)
            
            sell_btn_rect = pygame.Rect(col_xs[6] - 10, row_y - 3, 50, 25)
            pygame.draw.rect(surface, RED, sell_btn_rect, border_radius=4)
            Helpers.draw_text(surface, "卖出", self.fonts["small"], WHITE,
                             sell_btn_rect.centerx, sell_btn_rect.centery, center=True)
            
            self.stock_click_areas.append({
                "rect": row_rect,
                "stock_id": holding["stock_id"],
                "type": "select",
            })
            self.stock_click_areas.append({
                "rect": sell_btn_rect,
                "stock_id": holding["stock_id"],
                "type": "sell",
            })
    
    def _draw_stock_detail_panel(self, surface: pygame.Surface, x: int, y: int,
                                   width: int, height: int) -> None:
        """
        绘制股票详情面板
        :param surface: 绘制目标表面
        :param x: X坐标
        :param y: Y坐标
        :param width: 宽度
        :param height: 高度
        """
        panel_rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(surface, (250, 252, 255), panel_rect, border_radius=8)
        pygame.draw.rect(surface, (180, 180, 200), panel_rect, width=2, border_radius=8)
        
        selected_id = self.stock_market_data["selected_stock_id"]
        
        if not selected_id:
            Helpers.draw_text(surface, "请选择一只股票", self.fonts["medium"], GRAY,
                             x + width // 2, y + height // 2, center=True)
            return
        
        stock = self.stock_market.get_stock(selected_id)
        if not stock:
            return
        
        icon_text = stock["icon"]
        name_text = stock["name"]
        
        icon_y = y + 25
        Helpers.draw_text(surface, icon_text, self.fonts["large"], 
                         STOCK_SECTOR_COLORS.get(stock["sector"], GRAY),
                         x + 30, icon_y)
        Helpers.draw_text(surface, name_text, self.fonts["medium"], BLACK,
                         x + 70, icon_y + 5)
        
        sector_names = {
            StockSector.TECH: "科技",
            StockSector.FINANCE: "金融",
            StockSector.REAL_ESTATE: "地产",
            StockSector.CONSUMER: "消费",
            StockSector.ENERGY: "能源",
            StockSector.HEALTH: "医疗",
        }
        sector_text = f"板块: {sector_names.get(stock['sector'], '未知')}"
        Helpers.draw_text(surface, sector_text, self.fonts["small"], DARK_GRAY,
                         x + 30, icon_y + 35)
        
        price_y = y + 90
        price_text = f"¥{stock['current_price']:,}"
        
        change_pct = stock["change_percent"] * 100
        if stock["trend"].value == "up":
            change_text = f"+{change_pct:.1f}%"
            change_color = GREEN
            trend_icon = "📈"
        elif stock["trend"].value == "down":
            change_text = f"{change_pct:.1f}%"
            change_color = RED
            trend_icon = "📉"
        else:
            change_text = "0.0%"
            change_color = DARK_GRAY
            trend_icon = "➡️"
        
        Helpers.draw_text(surface, price_text, self.fonts["large"], BLACK,
                         x + 30, price_y)
        Helpers.draw_text(surface, f"{trend_icon} {change_text}", 
                         self.fonts["medium"], change_color,
                         x + 150, price_y + 5)
        
        info_y = price_y + 45
        info_items = [
            f"波动率: {stock['volatility']*100:.0f}%",
            f"历史最高: ¥{stock['all_time_high']:,}",
            f"历史最低: ¥{stock['all_time_low']:,}",
        ]
        
        for item in info_items:
            Helpers.draw_text(surface, item, self.fonts["small"], DARK_GRAY,
                             x + 30, info_y)
            info_y += 25
        
        player = self.stock_market_player
        if player and hasattr(player, 'stocks') and selected_id in player.stocks:
            holding = player.stocks[selected_id]
            holding_y = info_y + 10
            
            Helpers.draw_text(surface, "--- 我的持仓 ---", self.fonts["small"], (50, 100, 150),
                             x + 30, holding_y)
            holding_y += 20
            
            Helpers.draw_text(surface, f"持有数量: {holding['quantity']}股", 
                             self.fonts["small"], BLACK,
                             x + 30, holding_y)
            holding_y += 20
            
            Helpers.draw_text(surface, f"成本价: ¥{holding['avg_cost_price']:,}", 
                             self.fonts["small"], BLACK,
                             x + 30, holding_y)
            holding_y += 20
            
            current_value = stock['current_price'] * holding['quantity']
            cost_value = holding['avg_cost_price'] * holding['quantity']
            pl = current_value - cost_value
            
            if pl >= 0:
                pl_text = f"浮动盈亏: +¥{pl:,}"
                pl_color = GREEN
            else:
                pl_text = f"浮动盈亏: ¥{pl:,}"
                pl_color = RED
            
            Helpers.draw_text(surface, pl_text, self.fonts["small"], pl_color,
                             x + 30, holding_y)
        
        mode = self.stock_market_data.get("action_mode")
        if mode in ["buy", "sell"]:
            trade_y = y + height - 120
            
            if mode == "buy":
                trade_title = "买入确认"
                btn_text = "确认买入"
                btn_color = GREEN
            else:
                trade_title = "卖出确认"
                btn_text = "确认卖出"
                btn_color = RED
            
            Helpers.draw_text(surface, trade_title, self.fonts["medium"], BLACK,
                             x + width // 2, trade_y, center=True)
            trade_y += 30
            
            quantity = self.stock_market_data.get("trade_quantity", 1)
            price = stock["current_price"]
            total = price * quantity
            
            Helpers.draw_text(surface, f"数量: {quantity}股", self.fonts["small"], BLACK,
                             x + 30, trade_y)
            Helpers.draw_text(surface, f"单价: ¥{price:,}", self.fonts["small"], BLACK,
                             x + 30, trade_y + 20)
            Helpers.draw_text(surface, f"总额: ¥{total:,}", self.fonts["medium"], 
                             (200, 100, 0),
                             x + 30, trade_y + 45)
            
            minus_rect = pygame.Rect(x + 140, trade_y, 30, 25)
            plus_rect = pygame.Rect(x + 220, trade_y, 30, 25)
            
            pygame.draw.rect(surface, (200, 200, 200), minus_rect, border_radius=4)
            pygame.draw.rect(surface, (200, 200, 200), plus_rect, border_radius=4)
            
            Helpers.draw_text(surface, "-", self.fonts["medium"], BLACK,
                             minus_rect.centerx, minus_rect.centery, center=True)
            Helpers.draw_text(surface, "+", self.fonts["medium"], BLACK,
                             plus_rect.centerx, plus_rect.centery, center=True)
            
            self.stock_quantity_buttons = [
                {"rect": minus_rect, "type": "minus"},
                {"rect": plus_rect, "type": "plus"},
            ]
            
            confirm_rect = pygame.Rect(x + 30, trade_y + 75, 100, 30)
            cancel_rect = pygame.Rect(x + 150, trade_y + 75, 100, 30)
            
            pygame.draw.rect(surface, btn_color, confirm_rect, border_radius=5)
            pygame.draw.rect(surface, GRAY, cancel_rect, border_radius=5)
            
            Helpers.draw_text(surface, btn_text, self.fonts["small"], WHITE,
                             confirm_rect.centerx, confirm_rect.centery, center=True)
            Helpers.draw_text(surface, "取消", self.fonts["small"], WHITE,
                             cancel_rect.centerx, cancel_rect.centery, center=True)
            
            self.stock_action_buttons = [
                {"rect": confirm_rect, "type": "confirm"},
                {"rect": cancel_rect, "type": "cancel"},
            ]
    
    def handle_stock_market_click(self, mouse_pos: Tuple[int, int]) -> Optional[Dict[str, Any]]:
        """
        处理股市界面的点击
        :param mouse_pos: 鼠标位置
        :return: 操作结果字典或None
        """
        if hasattr(self, 'stock_close_button') and self.stock_close_button.collidepoint(mouse_pos):
            return {"action": "close"}
        
        if hasattr(self, 'stock_toggle_button') and self.stock_toggle_button.collidepoint(mouse_pos):
            self.stock_market_data["show_portfolio"] = not self.stock_market_data["show_portfolio"]
            return {"action": "toggle_view"}
        
        mode = self.stock_market_data.get("action_mode")
        
        if mode in ["buy", "sell"]:
            if hasattr(self, 'stock_quantity_buttons'):
                for btn in self.stock_quantity_buttons:
                    if btn["rect"].collidepoint(mouse_pos):
                        qty = self.stock_market_data.get("trade_quantity", 1)
                        if btn["type"] == "minus":
                            self.stock_market_data["trade_quantity"] = max(1, qty - 1)
                        else:
                            self.stock_market_data["trade_quantity"] = qty + 1
                        return {"action": "adjust_quantity"}
            
            if hasattr(self, 'stock_action_buttons'):
                for btn in self.stock_action_buttons:
                    if btn["rect"].collidepoint(mouse_pos):
                        if btn["type"] == "confirm":
                            return {
                                "action": "confirm_trade",
                                "mode": mode,
                                "stock_id": self.stock_market_data.get("selected_stock_id"),
                                "quantity": self.stock_market_data.get("trade_quantity", 1),
                            }
                        else:
                            self.stock_market_data["action_mode"] = None
                            return {"action": "cancel_trade"}
        
        button_area = None
        select_area = None
        
        for area in self.stock_click_areas:
            if area["rect"].collidepoint(mouse_pos):
                if area["type"] in ["buy", "sell"]:
                    button_area = area
                elif area["type"] == "select":
                    select_area = area
        
        if button_area:
            stock_id = button_area["stock_id"]
            area_type = button_area["type"]
            
            if area_type == "buy":
                self.stock_market_data["selected_stock_id"] = stock_id
                self.stock_market_data["action_mode"] = "buy"
                self.stock_market_data["trade_quantity"] = 1
                return {"action": "start_buy", "stock_id": stock_id}
            elif area_type == "sell":
                self.stock_market_data["selected_stock_id"] = stock_id
                self.stock_market_data["action_mode"] = "sell"
                self.stock_market_data["trade_quantity"] = 1
                return {"action": "start_sell", "stock_id": stock_id}
        
        if select_area:
            stock_id = select_area["stock_id"]
            self.stock_market_data["selected_stock_id"] = stock_id
            return {"action": "select", "stock_id": stock_id}
        
        return None
