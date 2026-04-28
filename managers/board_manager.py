import pygame
from typing import List, Dict, Any, Optional, Tuple
from enum import Enum

from config.constants import *
from config.board_data import BOARD_DATA, get_district_properties, get_all_districts
from models.player import Player
from utils.helpers import Helpers


class BoardManager:
    """
    棋盘管理器：管理棋盘布局、地块状态、位置计算、渲染等
    负责：棋盘绘制、地块归属查询、街区垄断检测、位置坐标计算
    """
    
    def __init__(self):
        """初始化棋盘管理器"""
        # 棋盘数据
        self.board_data = BOARD_DATA.copy()
        
        # 地块状态（归属、建筑等级等）
        # key: 地块id, value: {owner_id: int, building_level: int, is_mortgaged: bool}
        self.property_states: Dict[int, Dict[str, Any]] = {}
        
        # 初始化所有地块状态
        for i in range(40):
            self.property_states[i] = {
                "owner_id": None,        # 所有者玩家ID
                "building_level": 0,     # 建筑等级（0-4）
                "is_mortgaged": False,   # 是否抵押
            }
        
        # 预计算每个地块的屏幕坐标
        self.property_positions: Dict[int, Dict[str, Any]] = {}
        self._calculate_positions()
        
        # 街区信息缓存
        self.districts = get_all_districts()
    
    def _calculate_positions(self) -> None:
        """
        预计算每个地块在屏幕上的位置和尺寸
        棋盘布局：
        - 四个角：特殊大小
        - 四条边：普通大小
        """
        board_x = BOARD_X
        board_y = BOARD_Y
        corner_size = BOARD_CORNER_SIZE
        side_width = BOARD_SIDE_WIDTH
        side_height = BOARD_SIDE_HEIGHT
        
        # 位置0：起点（左下角）
        self.property_positions[0] = {
            "rect": pygame.Rect(board_x, board_y + BOARD_OUTER_HEIGHT - corner_size, 
                                corner_size, corner_size),
            "side": "bottom_left",
            "is_corner": True,
        }
        
        # 底部街道（位置1-8）
        for i in range(1, 9):
            x = board_x + corner_size + (i - 1) * side_width
            y = board_y + BOARD_OUTER_HEIGHT - side_height
            self.property_positions[i] = {
                "rect": pygame.Rect(x, y, side_width, side_height),
                "side": "bottom",
                "is_corner": False,
            }
        
        # 位置9：监狱（右下角）
        self.property_positions[9] = {
            "rect": pygame.Rect(board_x + BOARD_OUTER_WIDTH - corner_size, 
                                board_y + BOARD_OUTER_HEIGHT - corner_size,
                                corner_size, corner_size),
            "side": "bottom_right",
            "is_corner": True,
        }
        
        # 右侧街道（位置10-18）
        for i in range(10, 19):
            x = board_x + BOARD_OUTER_WIDTH - side_height
            y = board_y + BOARD_OUTER_HEIGHT - corner_size - (i - 9) * side_width
            # 注意：右侧格子是竖排的，所以交换宽高
            self.property_positions[i] = {
                "rect": pygame.Rect(x, y, side_height, side_width),
                "side": "right",
                "is_corner": False,
            }
        
        # 位置19：免费休息（右上角）
        self.property_positions[19] = {
            "rect": pygame.Rect(board_x + BOARD_OUTER_WIDTH - corner_size, 
                                board_y, corner_size, corner_size),
            "side": "top_right",
            "is_corner": True,
        }
        
        # 顶部街道（位置20-28）
        for i in range(20, 29):
            x = board_x + BOARD_OUTER_WIDTH - corner_size - (i - 19) * side_width
            y = board_y
            self.property_positions[i] = {
                "rect": pygame.Rect(x, y, side_width, side_height),
                "side": "top",
                "is_corner": False,
            }
        
        # 位置29：去监狱（左上角）
        self.property_positions[29] = {
            "rect": pygame.Rect(board_x, board_y, corner_size, corner_size),
            "side": "top_left",
            "is_corner": True,
        }
        
        # 左侧街道（位置30-39）
        for i in range(30, 40):
            x = board_x
            y = board_y + corner_size + (i - 30) * side_width
            # 注意：左侧格子是竖排的，所以交换宽高
            self.property_positions[i] = {
                "rect": pygame.Rect(x, y, side_height, side_width),
                "side": "left",
                "is_corner": False,
            }
    
    # ==================== 地块状态查询 ====================
    
    def get_property_data(self, property_id: int) -> Dict[str, Any]:
        """
        获取地块数据
        :param property_id: 地块ID
        :return: 地块数据字典
        """
        if 0 <= property_id < 40:
            return self.board_data[property_id].copy()
        return {}
    
    def get_property_state(self, property_id: int) -> Dict[str, Any]:
        """
        获取地块状态
        :param property_id: 地块ID
        :return: 状态字典
        """
        return self.property_states.get(property_id, {})
    
    def get_owner_id(self, property_id: int) -> Optional[int]:
        """
        获取地块所有者ID
        :param property_id: 地块ID
        :return: 所有者ID，无所有者返回None
        """
        state = self.get_property_state(property_id)
        return state.get("owner_id")
    
    def get_building_level(self, property_id: int) -> int:
        """
        获取地块建筑等级
        :param property_id: 地块ID
        :return: 建筑等级（0-4）
        """
        state = self.get_property_state(property_id)
        return state.get("building_level", 0)
    
    def is_mortgaged(self, property_id: int) -> bool:
        """
        检查地块是否被抵押
        :param property_id: 地块ID
        :return: 是否抵押
        """
        state = self.get_property_state(property_id)
        return state.get("is_mortgaged", False)
    
    def is_owned(self, property_id: int) -> bool:
        """
        检查地块是否有所有者
        :param property_id: 地块ID
        :return: 是否有所有者
        """
        return self.get_owner_id(property_id) is not None
    
    # ==================== 地块状态修改 ====================
    
    def set_owner(self, property_id: int, player_id: Optional[int]) -> None:
        """
        设置地块所有者
        :param property_id: 地块ID
        :param player_id: 玩家ID（None表示无所有者）
        """
        if property_id in self.property_states:
            self.property_states[property_id]["owner_id"] = player_id
            if player_id is None:
                self.property_states[property_id]["building_level"] = 0
                self.property_states[property_id]["is_mortgaged"] = False
    
    def set_building_level(self, property_id: int, level: int) -> None:
        """
        设置建筑等级
        :param property_id: 地块ID
        :param level: 建筑等级（0-4）
        """
        if property_id in self.property_states:
            self.property_states[property_id]["building_level"] = max(0, min(4, level))
    
    def set_mortgaged(self, property_id: int, is_mortgaged: bool) -> None:
        """
        设置抵押状态
        :param property_id: 地块ID
        :param is_mortgaged: 是否抵押
        """
        if property_id in self.property_states:
            self.property_states[property_id]["is_mortgaged"] = is_mortgaged
    
    # ==================== 街区垄断检测 ====================
    
    def get_district_properties(self, district: str) -> List[int]:
        """
        获取指定街区的所有地块ID
        :param district: 街区名称
        :return: 地块ID列表
        """
        properties = get_district_properties(district)
        return [p["id"] for p in properties]
    
    def is_district_monopolized(self, district: str, player_id: int) -> bool:
        """
        检查玩家是否垄断了指定街区
        :param district: 街区名称
        :param player_id: 玩家ID
        :return: 是否垄断
        """
        district_prop_ids = self.get_district_properties(district)
        
        for prop_id in district_prop_ids:
            owner = self.get_owner_id(prop_id)
            if owner != player_id:
                return False
        
        return True
    
    def get_player_monopolized_districts(self, player_id: int) -> List[str]:
        """
        获取玩家垄断的所有街区
        :param player_id: 玩家ID
        :return: 垄断街区名称列表
        """
        monopolized = []
        for district in self.districts:
            if self.is_district_monopolized(district, player_id):
                monopolized.append(district)
        return monopolized
    
    # ==================== 经济计算 ====================
    
    def calculate_rent(self, property_id: int, visitor_player_id: int, 
                       players: List[Player]) -> int:
        """
        计算过路费
        :param property_id: 地块ID
        :param visitor_player_id: 到访者玩家ID
        :param players: 所有玩家列表
        :return: 过路费金额
        """
        owner_id = self.get_owner_id(property_id)
        
        # 无所有者或所有者是自己
        if owner_id is None or owner_id == visitor_player_id:
            return 0
        
        # 地块被抵押
        if self.is_mortgaged(property_id):
            return 0
        
        property_data = self.get_property_data(property_id)
        base_price = property_data.get("price", 0)
        base_rent = property_data.get("base_rent", 0)
        building_level = self.get_building_level(property_id)
        district = property_data.get("district")
        
        # 基础过路费
        rent = int(base_price * RENT_MULTIPLIER[building_level])
        
        # 垄断加成
        if district:
            if self.is_district_monopolized(district, owner_id):
                if building_level == 0:
                    # 空地垄断：过路费翻倍
                    rent = int(rent * MONOPOLY_RENT_MULTIPLIER)
                else:
                    # 有建筑时，垄断额外加成（建筑等级越高，加成越多）
                    # 小屋: +20%, 楼房: +40%, 大厦: +60%, 酒店: +80%
                    building_bonus = 0.2 * building_level
                    rent = int(rent * (1 + building_bonus))
        
        # 检查双倍收费卡效果
        owner = None
        for p in players:
            if p.player_id == owner_id:
                owner = p
                break
        
        if owner and owner.has_item(ItemType.DOUBLE_RENT):
            # 注意：这里需要在实际收费时才消耗道具
            pass
        
        return rent
    
    def calculate_upgrade_cost(self, property_id: int) -> int:
        """
        计算升级费用
        :param property_id: 地块ID
        :return: 升级费用
        """
        property_data = self.get_property_data(property_id)
        base_price = property_data.get("price", 0)
        current_level = self.get_building_level(property_id)
        
        if current_level >= 4:
            return 0
        
        next_level = current_level + 1
        return int(base_price * BUILDING_COST_MULTIPLIER[next_level])
    
    def calculate_sell_price(self, property_id: int) -> int:
        """
        计算出售价格（半价）
        :param property_id: 地块ID
        :return: 出售价格
        """
        property_data = self.get_property_data(property_id)
        base_price = property_data.get("price", 0)
        building_level = self.get_building_level(property_id)
        
        sell_price = int(base_price * 0.5)
        
        # 建筑费用也半价退还
        for level in range(1, building_level + 1):
            sell_price += int(base_price * BUILDING_COST_MULTIPLIER[level] * 0.5)
        
        return sell_price
    
    # ==================== 位置查询 ====================
    
    def get_property_rect(self, property_id: int) -> Optional[pygame.Rect]:
        """
        获取地块的矩形区域
        :param property_id: 地块ID
        :return: pygame.Rect对象
        """
        pos_data = self.property_positions.get(property_id)
        if pos_data:
            return pos_data["rect"].copy()
        return None
    
    def get_property_position(self, property_id: int) -> Tuple[int, int]:
        """
        获取地块的中心位置（用于玩家棋子定位）
        :param property_id: 地块ID
        :return: (x, y) 中心坐标
        """
        rect = self.get_property_rect(property_id)
        if rect:
            return (rect.centerx, rect.centery)
        return (0, 0)
    
    def get_clicked_property(self, mouse_pos: Tuple[int, int]) -> Optional[int]:
        """
        获取鼠标点击的地块ID
        :param mouse_pos: 鼠标位置 (x, y)
        :return: 地块ID，未点击返回None
        """
        for prop_id, pos_data in self.property_positions.items():
            rect = pos_data["rect"]
            if rect.collidepoint(mouse_pos):
                return prop_id
        return None
    
    # ==================== 渲染 ====================
    
    def draw_board(self, surface: pygame.Surface, players: List[Player], 
                   fonts: Dict[str, pygame.font.Font]) -> None:
        """
        绘制整个棋盘
        :param surface: 绘制目标表面
        :param players: 玩家列表（用于显示所有者颜色）
        :param fonts: 字典型（包含small, medium, large等字体）
        """
        # 绘制棋盘背景 - 美化
        board_rect = pygame.Rect(BOARD_X, BOARD_Y, BOARD_OUTER_WIDTH, BOARD_OUTER_HEIGHT)
        
        # 外层深色边框
        outer_border = pygame.Rect(BOARD_X - 3, BOARD_Y - 3, 
                                   BOARD_OUTER_WIDTH + 6, BOARD_OUTER_HEIGHT + 6)
        pygame.draw.rect(surface, (80, 60, 40), outer_border)
        
        # 中层木色边框
        inner_border = pygame.Rect(BOARD_X - 1, BOARD_Y - 1, 
                                   BOARD_OUTER_WIDTH + 2, BOARD_OUTER_HEIGHT + 2)
        pygame.draw.rect(surface, (180, 140, 100), inner_border)
        
        # 棋盘内部区域
        inner_rect = pygame.Rect(BOARD_X + 2, BOARD_Y + 2, 
                                 BOARD_OUTER_WIDTH - 4, BOARD_OUTER_HEIGHT - 4)
        pygame.draw.rect(surface, (250, 248, 245), inner_rect)
        
        # 中央区域（留白区域）- 使用角落大小作为边界
        center_rect = pygame.Rect(BOARD_X + BOARD_CORNER_SIZE + 2,
                                   BOARD_Y + BOARD_CORNER_SIZE + 2,
                                   BOARD_OUTER_WIDTH - 2 * BOARD_CORNER_SIZE - 4,
                                   BOARD_OUTER_HEIGHT - 2 * BOARD_CORNER_SIZE - 4)
        pygame.draw.rect(surface, (245, 240, 235), center_rect)
        
        # 绘制每个地块
        for prop_id in range(40):
            self._draw_property(surface, prop_id, players, fonts)
    
    def _draw_property(self, surface: pygame.Surface, property_id: int, 
                       players: List[Player], fonts: Dict[str, pygame.font.Font]) -> None:
        """
        绘制单个地块
        :param surface: 绘制目标表面
        :param property_id: 地块ID
        :param players: 玩家列表
        :param fonts: 字体字典
        """
        pos_data = self.property_positions[property_id]
        rect = pos_data["rect"]
        prop_data = self.board_data[property_id]
        prop_state = self.property_states[property_id]
        
        prop_type = prop_data["type"]
        name = prop_data["name"]
        district_color = prop_data.get("district_color")
        
        # 确定背景色 - 美化颜色
        bg_color = (255, 252, 248)
        border_color = (100, 80, 60)
        if prop_type == PropertyType.START:
            bg_color = (255, 235, 150)
            border_color = (200, 160, 50)
        elif prop_type == PropertyType.JAIL:
            bg_color = (235, 200, 200)
            border_color = (150, 100, 100)
        elif prop_type == PropertyType.FREE_PARKING:
            bg_color = (200, 235, 200)
            border_color = (80, 150, 80)
        elif prop_type == PropertyType.GO_TO_JAIL:
            bg_color = (255, 160, 160)
            border_color = (180, 60, 60)
        elif prop_type == PropertyType.CHANCE:
            bg_color = (210, 220, 255)
            border_color = (80, 100, 180)
        elif prop_type == PropertyType.FATE:
            bg_color = (255, 210, 210)
            border_color = (180, 100, 100)
        elif prop_type == PropertyType.TAX:
            bg_color = (220, 220, 220)
            border_color = (120, 120, 120)
        elif prop_type == PropertyType.WELFARE:
            bg_color = (210, 255, 210)
            border_color = (80, 160, 80)
        elif prop_type == PropertyType.RANDOM_EVENT:
            bg_color = (255, 235, 200)
            border_color = (180, 140, 80)
        
        # 绘制背景 - 圆角
        pygame.draw.rect(surface, bg_color, rect, border_radius=4)
        pygame.draw.rect(surface, border_color, rect, width=1, border_radius=4)
        
        # 如果是地产且有街区颜色，绘制顶部颜色条
        if prop_type == PropertyType.PROPERTY and district_color:
            # 根据不同边确定颜色条位置
            side = pos_data["side"]
            if side in ["bottom", "top"]:
                # 横向格子，颜色条在顶部
                color_bar_height = 10
                if side == "top":
                    color_bar_rect = pygame.Rect(rect.x, rect.y, rect.width, color_bar_height)
                else:
                    color_bar_rect = pygame.Rect(rect.x, rect.y, rect.width, color_bar_height)
            else:
                # 纵向格子，颜色条在侧边
                color_bar_width = 10
                if side == "right":
                    color_bar_rect = pygame.Rect(rect.x + rect.width - color_bar_width, rect.y, 
                                                  color_bar_width, rect.height)
                else:  # left
                    color_bar_rect = pygame.Rect(rect.x, rect.y, color_bar_width, rect.height)
            
            pygame.draw.rect(surface, district_color, color_bar_rect)
        
        # 如果有所有者，绘制所有者颜色标记
        owner_id = prop_state.get("owner_id")
        is_mortgaged = prop_state.get("is_mortgaged", False)
        
        if owner_id is not None:
            # 找到对应玩家
            owner_color = GRAY
            for player in players:
                if player.player_id == owner_id:
                    owner_color = player.color
                    break
            
            # 绘制更明显的所有者边框 - 加粗的彩色边框
            border_width = 3
            pygame.draw.rect(surface, owner_color, rect, width=border_width)
            
            # 如果是抵押状态，绘制红色斜纹覆盖
            if is_mortgaged:
                # 绘制半透明红色覆盖层表示抵押
                overlay = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
                overlay.fill((255, 0, 0, 100))
                surface.blit(overlay, (rect.x, rect.y))
                
                # 绘制"抵押"文字
                font = fonts.get("small", pygame.font.Font(None, 12))
                Helpers.draw_text(surface, "抵押", font, RED, 
                                 rect.centerx, rect.centery - 5, center=True)
        
        # 绘制建筑等级图标
        building_level = prop_state.get("building_level", 0)
        if building_level > 0 and prop_type == PropertyType.PROPERTY:
            # 建筑等级名称
            building_names = ["", "小屋", "楼房", "大厦", "酒店"]
            
            if building_level == 4:
                # 豪华酒店 - 大型红色正方形带"★"
                hotel_size = 18
                hotel_rect = pygame.Rect(rect.centerx - hotel_size//2, 
                                         rect.centery - hotel_size//2,
                                         hotel_size, hotel_size)
                pygame.draw.rect(surface, RED, hotel_rect)
                pygame.draw.rect(surface, (150, 0, 0), hotel_rect, width=2)
                
                # 绘制星号或"H"
                font = fonts.get("medium", pygame.font.Font(None, 16))
                Helpers.draw_text(surface, "★", font, WHITE, 
                                 rect.centerx, rect.centery, center=True)
            else:
                # 普通建筑 - 用不同颜色和形状区分
                colors = [
                    None,                    # 0级 - 无建筑
                    (0, 180, 0),             # 1级 - 小屋：绿色圆形
                    (0, 140, 200),           # 2级 - 楼房：蓝色方形
                    (200, 100, 0),           # 3级 - 大厦：橙色方形
                ]
                
                color = colors[building_level]
                
                # 根据边的方向确定建筑位置
                side = pos_data["side"]
                is_vertical = side in ["left", "right"]
                
                # 每个建筑的大小
                house_size = 14
                
                # 根据建筑等级排列
                if is_vertical:
                    # 垂直格子：横向排列
                    total_width = building_level * house_size + (building_level - 1) * 3
                    start_x = rect.centerx - total_width // 2
                    
                    for i in range(building_level):
                        x = start_x + i * (house_size + 3)
                        y = rect.centery - house_size // 2
                        
                        if building_level == 1:
                            # 小屋：圆形
                            pygame.draw.circle(surface, color, (x + house_size//2, y + house_size//2), house_size//2)
                            pygame.draw.circle(surface, BLACK, (x + house_size//2, y + house_size//2), house_size//2, width=1)
                        else:
                            # 楼房/大厦：方形
                            house_rect = pygame.Rect(x, y, house_size, house_size)
                            pygame.draw.rect(surface, color, house_rect)
                            pygame.draw.rect(surface, BLACK, house_rect, width=1)
                else:
                    # 水平格子：横向排列
                    total_width = building_level * house_size + (building_level - 1) * 3
                    start_x = rect.centerx - total_width // 2
                    
                    for i in range(building_level):
                        x = start_x + i * (house_size + 3)
                        y = rect.bottom - house_size - 8
                        
                        if building_level == 1:
                            # 小屋：圆形
                            pygame.draw.circle(surface, color, (x + house_size//2, y + house_size//2), house_size//2)
                            pygame.draw.circle(surface, BLACK, (x + house_size//2, y + house_size//2), house_size//2, width=1)
                        else:
                            # 楼房/大厦：方形
                            house_rect = pygame.Rect(x, y, house_size, house_size)
                            pygame.draw.rect(surface, color, house_rect)
                            pygame.draw.rect(surface, BLACK, house_rect, width=1)
                
                # 显示建筑等级数字
                if building_level > 0:
                    font = fonts.get("small", pygame.font.Font(None, 10))
                    level_text = building_names[building_level]
                    # 在颜色条附近显示建筑等级
                    if is_vertical:
                        text_y = rect.y + 15 if side == "right" else rect.y + 15
                    else:
                        text_y = rect.y + 15
                    
                    # 只在空白处显示
                    if not district_color:
                        Helpers.draw_text(surface, level_text, font, DARK_GRAY,
                                         rect.centerx, text_y, center=True)
        
        # 绘制地块名称
        font = fonts.get("small", pygame.font.Font(None, 14))
        
        # 特殊处理角落地块的文本绘制
        if pos_data["is_corner"]:
            # 角落地块文字居中
            text_y = rect.centery
            if prop_type == PropertyType.START:
                text_y -= 10
            Helpers.draw_text(surface, name, font, BLACK, rect.centerx, text_y, center=True)
            
            # 起点显示额外文字
            if prop_type == PropertyType.START:
                Helpers.draw_text(surface, "Go!", font, RED, rect.centerx, text_y + 15, center=True)
        else:
            # 普通地块
            # 根据边调整文字位置和方向
            side = pos_data["side"]
            
            if side in ["bottom", "top"]:
                # 横向格子
                text_y = rect.y + 15 if district_color else rect.y + 5
                Helpers.draw_text(surface, name, font, BLACK, rect.centerx, text_y, center=True)
                
                # 显示价格（如果是地产）
                if prop_type == PropertyType.PROPERTY:
                    price = prop_data.get("price", 0)
                    if price > 0:
                        price_text = f"¥{price}"
                        Helpers.draw_text(surface, price_text, font, BLACK, 
                                         rect.centerx, rect.bottom - 10, center=True)
            else:
                # 纵向格子（右侧和左侧）
                # 简化处理：垂直居中显示
                text_x = rect.centerx
                text_y = rect.centery - 10
                Helpers.draw_text(surface, name, font, BLACK, text_x, text_y, center=True)
                
                # 显示价格
                if prop_type == PropertyType.PROPERTY:
                    price = prop_data.get("price", 0)
                    if price > 0:
                        price_text = f"¥{price}"
                        Helpers.draw_text(surface, price_text, font, BLACK, 
                                         text_x, text_y + 15, center=True)
    
    # ==================== 存档支持 ====================
    
    def to_dict(self) -> Dict[str, Any]:
        """
        序列化为字典（用于存档）
        :return: 字典表示
        """
        return {
            "property_states": self.property_states.copy()
        }
    
    def from_dict(self, data: Dict[str, Any]) -> None:
        """
        从字典反序列化（用于读档）
        :param data: 字典数据
        """
        if "property_states" in data:
            # JSON会把整数键转换为字符串，需要转换回来
            loaded_states = data["property_states"]
            for key, value in loaded_states.items():
                try:
                    int_key = int(key)
                    self.property_states[int_key] = value
                except (ValueError, TypeError):
                    # 如果已经是整数键，直接使用
                    if isinstance(key, int):
                        self.property_states[key] = value
