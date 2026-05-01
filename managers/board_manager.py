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
    
    def calculate_mortgage_amount(self, property_id: int) -> int:
        """
        计算抵押金额（半价）
        :param property_id: 地块ID
        :return: 抵押金额
        """
        property_data = self.get_property_data(property_id)
        base_price = property_data.get("price", 0)
        return int(base_price * 0.5)
    
    def calculate_redeem_amount(self, property_id: int) -> int:
        """
        计算赎回金额（抵押金额 + 10%利息）
        :param property_id: 地块ID
        :return: 赎回金额
        """
        mortgage_amount = self.calculate_mortgage_amount(property_id)
        return int(mortgage_amount * 1.1)
    
    def calculate_property_value(self, property_id: int, building_level: int) -> int:
        """
        计算单个地产的价值
        :param property_id: 地块ID
        :param building_level: 建筑等级
        :return: 地产价值
        """
        property_data = self.get_property_data(property_id)
        base_price = property_data.get("price", 0)
        
        building_value = 0
        for level in range(1, building_level + 1):
            building_value += int(base_price * BUILDING_COST_MULTIPLIER[level])
        
        return base_price + building_value
    
    def get_total_properties(self) -> int:
        """
        获取地图总格子数
        :return: 总格子数
        """
        return len(self.board_data)
    
    def calculate_player_total_assets(self, player: Player) -> int:
        """
        计算玩家的总资产（包含地产价值）
        :param player: 玩家
        :return: 总资产
        """
        total = player.get_total_assets()
        
        for prop_id, building_level in player.properties.items():
            property_value = self.calculate_property_value(prop_id, building_level)
            total += property_value
        
        for mortgage_amount in player.mortgaged_properties.values():
            total += mortgage_amount
        
        return max(0, total)
    
    def get_jail_position(self) -> int:
        """
        获取监狱位置
        :return: 监狱位置ID
        """
        for prop_id, prop_data in enumerate(self.board_data):
            prop_type = prop_data.get("type")
            if prop_type == PropertyType.JAIL or prop_type == SpacePropertyType.JAIL:
                return prop_id
        return 9
    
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
        
        # 更美观的中央区域背景
        pygame.draw.rect(surface, (248, 245, 240), center_rect)
        
        # 中央区域装饰边框
        inner_border_rect = pygame.Rect(center_rect.x + 8, center_rect.y + 8,
                                        center_rect.width - 16, center_rect.height - 16)
        pygame.draw.rect(surface, (220, 210, 195), inner_border_rect, width=2, border_radius=8)
        
        # 绘制装饰性角落图案
        corner_size = 25
        
        # 左上角装饰
        self._draw_decorative_corner(surface, center_rect.x + 10, center_rect.y + 10, 
                                      corner_size, (210, 180, 140))
        # 右上角装饰
        self._draw_decorative_corner(surface, center_rect.right - 10 - corner_size, center_rect.y + 10,
                                      corner_size, (210, 180, 140), flip_x=True)
        # 左下角装饰
        self._draw_decorative_corner(surface, center_rect.x + 10, center_rect.bottom - 10 - corner_size,
                                      corner_size, (210, 180, 140), flip_y=True)
        # 右下角装饰
        self._draw_decorative_corner(surface, center_rect.right - 10 - corner_size, center_rect.bottom - 10 - corner_size,
                                      corner_size, (210, 180, 140), flip_x=True, flip_y=True)
        
        # 绘制每个地块
        for prop_id in range(40):
            self._draw_property(surface, prop_id, players, fonts)
    
    def _draw_decorative_corner(self, surface: pygame.Surface, x: int, y: int, 
                                  size: int, color: Tuple[int, int, int],
                                  flip_x: bool = False, flip_y: bool = False) -> None:
        """
        绘制装饰性角落图案
        :param surface: 绘制目标表面
        :param x: 左上角x坐标
        :param y: 左上角y坐标
        :param size: 图案大小
        :param color: 颜色
        :param flip_x: 是否水平翻转
        :param flip_y: 是否垂直翻转
        """
        # 计算实际绘制位置
        draw_x = x
        draw_y = y
        
        # 绘制装饰性曲线/角图案
        # 简单优雅的角落装饰 - 两条弧线
        import math
        
        # 外层弧线
        for i in range(size // 2):
            ratio = i / (size // 2)
            arc_color = (
                int(color[0] * (0.7 + 0.3 * ratio)),
                int(color[1] * (0.7 + 0.3 * ratio)),
                int(color[2] * (0.7 + 0.3 * ratio))
            )
            
            # 根据翻转调整绘制位置
            cx = draw_x + (size if flip_x else 0)
            cy = draw_y + (size if flip_y else 0)
            radius = size - i
            
            # 绘制四分之一圆
            start_angle = 0
            if flip_x:
                start_angle += math.pi
            if flip_y:
                start_angle += math.pi / 2
            
            # 使用多边形模拟弧线
            num_points = 12
            points = []
            for j in range(num_points + 1):
                angle = start_angle + (math.pi / 2) * (j / num_points)
                px = cx + math.cos(angle) * radius
                py = cy + math.sin(angle) * radius
                points.append((px, py))
            
            if len(points) >= 3:
                pygame.draw.lines(surface, arc_color, False, points, 1)
    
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
            
            # 根据边的方向确定建筑位置
            side = pos_data["side"]
            is_vertical = side in ["left", "right"]
            
            if building_level == 4:
                # 豪华酒店 - 更形象的建筑设计
                hotel_width = 22
                hotel_height = 24
                
                # 确定酒店位置
                if is_vertical:
                    hotel_x = rect.centerx - hotel_width // 2
                    hotel_y = rect.centery - hotel_height // 2
                else:
                    hotel_x = rect.centerx - hotel_width // 2
                    hotel_y = rect.bottom - hotel_height - 5
                
                # 绘制酒店主体（金色/红色豪华风格）
                hotel_rect = pygame.Rect(hotel_x, hotel_y, hotel_width, hotel_height)
                pygame.draw.rect(surface, (220, 50, 50), hotel_rect, border_radius=2)
                pygame.draw.rect(surface, (150, 30, 30), hotel_rect, width=2, border_radius=2)
                
                # 绘制屋顶（装饰性）
                roof_height = 6
                roof_rect = pygame.Rect(hotel_x - 2, hotel_y - roof_height, hotel_width + 4, roof_height)
                pygame.draw.rect(surface, (180, 40, 40), roof_rect)
                pygame.draw.rect(surface, (120, 20, 20), roof_rect, width=1)
                
                # 绘制窗户（3层）
                window_color = (255, 255, 200)
                for row in range(3):
                    row_y = hotel_y + 6 + row * 6
                    pygame.draw.rect(surface, window_color, 
                                   (hotel_x + 3, row_y, 4, 3))
                    pygame.draw.rect(surface, window_color, 
                                   (hotel_x + 9, row_y, 4, 3))
                    pygame.draw.rect(surface, window_color, 
                                   (hotel_x + 15, row_y, 4, 3))
                
                # 绘制星星标志
                font = fonts.get("small", pygame.font.Font(None, 14))
                Helpers.draw_text(surface, "★", font, GOLD, 
                                 hotel_x + hotel_width // 2, hotel_y - 3, center=True)
                
            else:
                # 普通建筑 - 更形象的房子形状
                # 颜色配置
                building_configs = [
                    None,  # 0级
                    {"wall_color": (120, 200, 120), "roof_color": (80, 150, 80), 
                     "width": 16, "height": 14, "windows": 1},  # 1级 - 小屋
                    {"wall_color": (100, 160, 220), "roof_color": (70, 120, 180), 
                     "width": 14, "height": 16, "windows": 2},  # 2级 - 楼房
                    {"wall_color": (220, 140, 60), "roof_color": (180, 100, 30), 
                     "width": 14, "height": 18, "windows": 3},  # 3级 - 大厦
                ]
                
                config = building_configs[building_level]
                
                # 确定建筑排列
                house_width = config["width"]
                house_height = config["height"]
                spacing = 4
                
                if is_vertical:
                    # 垂直格子：横向排列
                    total_width = building_level * house_width + (building_level - 1) * spacing
                    start_x = rect.centerx - total_width // 2
                    base_y = rect.centery - house_height // 2
                else:
                    # 水平格子：横向排列
                    total_width = building_level * house_width + (building_level - 1) * spacing
                    start_x = rect.centerx - total_width // 2
                    base_y = rect.bottom - house_height - 6
                
                # 绘制每个建筑
                for i in range(building_level):
                    house_x = start_x + i * (house_width + spacing)
                    house_y = base_y
                    
                    # 绘制屋顶（三角形/梯形）
                    roof_height = 5
                    if building_level == 1:
                        # 小屋：三角形屋顶
                        roof_points = [
                            (house_x, house_y + roof_height),
                            (house_x + house_width // 2, house_y - 2),
                            (house_x + house_width, house_y + roof_height)
                        ]
                        pygame.draw.polygon(surface, config["roof_color"], roof_points)
                        pygame.draw.polygon(surface, (50, 50, 50), roof_points, width=1)
                    else:
                        # 楼房/大厦：平顶或小斜坡
                        roof_rect = pygame.Rect(house_x - 1, house_y - 2, house_width + 2, 3)
                        pygame.draw.rect(surface, config["roof_color"], roof_rect)
                    
                    # 绘制墙壁主体
                    wall_rect = pygame.Rect(house_x, house_y + roof_height, 
                                            house_width, house_height - roof_height)
                    pygame.draw.rect(surface, config["wall_color"], wall_rect)
                    pygame.draw.rect(surface, (50, 50, 50), wall_rect, width=1)
                    
                    # 绘制窗户
                    window_color = (255, 255, 200)
                    window_width = 3
                    window_height = 3
                    
                    if building_level == 1:
                        # 小屋：1个门+1个窗户
                        # 门
                        pygame.draw.rect(surface, (100, 60, 30), 
                                       (house_x + house_width // 2 - 2, 
                                        house_y + roof_height + 3, 4, house_height - roof_height - 3))
                        # 窗户
                        pygame.draw.rect(surface, window_color, 
                                       (house_x + 2, house_y + roof_height + 4, 3, 3))
                    else:
                        # 楼房/大厦：多层窗户
                        num_windows = config["windows"]
                        for row in range(num_windows):
                            row_y = house_y + roof_height + 2 + row * 5
                            # 左窗户
                            pygame.draw.rect(surface, window_color, 
                                           (house_x + 2, row_y, window_width, window_height))
                            # 右窗户
                            pygame.draw.rect(surface, window_color, 
                                           (house_x + house_width - 2 - window_width, row_y, 
                                            window_width, window_height))
                
                # 显示建筑等级数字（如果有空间）
                if building_level > 0 and not district_color:
                    font = fonts.get("small", pygame.font.Font(None, 9))
                    level_text = building_names[building_level]
                    if is_vertical:
                        text_y = rect.y + 12
                    else:
                        text_y = rect.y + 12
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
