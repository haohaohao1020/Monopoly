import pygame
import math
from typing import List, Dict, Any, Optional, Tuple
from enum import Enum

from config.constants import *
from config.space_map_data import (
    SPACE_BOARD_DATA, 
    get_space_district_properties, 
    get_all_space_districts,
    get_orbit_range,
    OrbitType
)
from models.player import Player
from utils.helpers import Helpers


class SpaceBoardManager:
    """
    星际地图棋盘管理器：管理三层轨道路线、星球状态、位置计算、渲染等
    负责：棋盘绘制、星球归属查询、星系垄断检测、位置坐标计算
    """
    
    def __init__(self):
        """初始化星际地图棋盘管理器"""
        self.board_data = SPACE_BOARD_DATA.copy()
        
        self.property_states: Dict[int, Dict[str, Any]] = {}
        
        for i in range(len(self.board_data)):
            self.property_states[i] = {
                "owner_id": None,
                "building_level": 0,
                "is_mortgaged": False,
            }
        
        self.property_positions: Dict[int, Dict[str, Any]] = {}
        self._calculate_positions()
        
        self.districts = get_all_space_districts()
        
        self.orbit_ranges = {
            OrbitType.INNER: get_orbit_range(OrbitType.INNER),
            OrbitType.MIDDLE: get_orbit_range(OrbitType.MIDDLE),
            OrbitType.OUTER: get_orbit_range(OrbitType.OUTER),
        }
    
    def _calculate_positions(self) -> None:
        """
        预计算每个格子在屏幕上的位置和尺寸
        星际地图布局：三层环形轨道
        - 外环：最外层，最大的环
        - 中环：中间层
        - 内环：最内层
        """
        board_x = BOARD_X
        board_y = BOARD_Y
        corner_size = BOARD_CORNER_SIZE
        
        inner_props = [p for p in self.board_data if p.get("orbit") == OrbitType.INNER]
        middle_props = [p for p in self.board_data if p.get("orbit") == OrbitType.MIDDLE]
        outer_props = [p for p in self.board_data if p.get("orbit") == OrbitType.OUTER]
        
        self._calculate_ring_positions(outer_props, board_x, board_y, 
                                        BOARD_OUTER_WIDTH, BOARD_OUTER_HEIGHT, 
                                        corner_size, OrbitType.OUTER)
        
        middle_offset = 80
        middle_width = BOARD_OUTER_WIDTH - 2 * middle_offset
        middle_height = BOARD_OUTER_HEIGHT - 2 * middle_offset
        middle_corner = 70
        self._calculate_ring_positions(middle_props, 
                                        board_x + middle_offset, 
                                        board_y + middle_offset,
                                        middle_width, middle_height,
                                        middle_corner, OrbitType.MIDDLE)
        
        inner_offset = 160
        inner_width = BOARD_OUTER_WIDTH - 2 * inner_offset
        inner_height = BOARD_OUTER_HEIGHT - 2 * inner_offset
        inner_corner = 50
        self._calculate_ring_positions(inner_props, 
                                        board_x + inner_offset, 
                                        board_y + inner_offset,
                                        inner_width, inner_height,
                                        inner_corner, OrbitType.INNER)
    
    def _calculate_ring_positions(self, properties: List[Dict], 
                                    x: int, y: int, width: int, height: int,
                                    corner_size: int, orbit: str) -> None:
        """
        计算单个环形轨道的格子位置
        :param properties: 该轨道的所有格子列表
        :param x: 轨道左上角X坐标
        :param y: 轨道左上角Y坐标
        :param width: 轨道宽度
        :param height: 轨道高度
        :param corner_size: 角落地块大小
        """
        if not properties:
            return
        
        num_props = len(properties)
        
        side_count = (num_props - 4) // 4
        
        side_width = (width - 2 * corner_size) // max(1, side_count) if side_count > 0 else 0
        side_height = (height - 2 * corner_size) // max(1, side_count) if side_count > 0 else 0
        
        prop_idx = 0
        
        if prop_idx < len(properties):
            prop_id = properties[prop_idx]["id"]
            self.property_positions[prop_id] = {
                "rect": pygame.Rect(x, y + height - corner_size, corner_size, corner_size),
                "side": "bottom_left",
                "is_corner": True,
                "orbit": orbit,
            }
            prop_idx += 1
        
        for i in range(side_count):
            if prop_idx >= len(properties):
                break
            prop_x = x + corner_size + i * side_width
            prop_y = y + height - side_height
            prop_id = properties[prop_idx]["id"]
            self.property_positions[prop_id] = {
                "rect": pygame.Rect(prop_x, prop_y, side_width, side_height),
                "side": "bottom",
                "is_corner": False,
                "orbit": orbit,
            }
            prop_idx += 1
        
        if prop_idx < len(properties):
            prop_id = properties[prop_idx]["id"]
            self.property_positions[prop_id] = {
                "rect": pygame.Rect(x + width - corner_size, y + height - corner_size,
                                     corner_size, corner_size),
                "side": "bottom_right",
                "is_corner": True,
                "orbit": orbit,
            }
            prop_idx += 1
        
        for i in range(side_count):
            if prop_idx >= len(properties):
                break
            prop_x = x + width - side_height
            prop_y = y + height - corner_size - (i + 1) * side_width
            prop_id = properties[prop_idx]["id"]
            self.property_positions[prop_id] = {
                "rect": pygame.Rect(prop_x, prop_y, side_height, side_width),
                "side": "right",
                "is_corner": False,
                "orbit": orbit,
            }
            prop_idx += 1
        
        if prop_idx < len(properties):
            prop_id = properties[prop_idx]["id"]
            self.property_positions[prop_id] = {
                "rect": pygame.Rect(x + width - corner_size, y, corner_size, corner_size),
                "side": "top_right",
                "is_corner": True,
                "orbit": orbit,
            }
            prop_idx += 1
        
        for i in range(side_count):
            if prop_idx >= len(properties):
                break
            prop_x = x + width - corner_size - (i + 1) * side_width
            prop_y = y
            prop_id = properties[prop_idx]["id"]
            self.property_positions[prop_id] = {
                "rect": pygame.Rect(prop_x, prop_y, side_width, side_height),
                "side": "top",
                "is_corner": False,
                "orbit": orbit,
            }
            prop_idx += 1
        
        if prop_idx < len(properties):
            prop_id = properties[prop_idx]["id"]
            self.property_positions[prop_id] = {
                "rect": pygame.Rect(x, y, corner_size, corner_size),
                "side": "top_left",
                "is_corner": True,
                "orbit": orbit,
            }
            prop_idx += 1
        
        for i in range(side_count):
            if prop_idx >= len(properties):
                break
            prop_x = x
            prop_y = y + corner_size + i * side_width
            prop_id = properties[prop_idx]["id"]
            self.property_positions[prop_id] = {
                "rect": pygame.Rect(prop_x, prop_y, side_height, side_width),
                "side": "left",
                "is_corner": False,
                "orbit": orbit,
            }
            prop_idx += 1
    
    def get_property_data(self, property_id: int) -> Dict[str, Any]:
        """获取地块数据"""
        if 0 <= property_id < len(self.board_data):
            return self.board_data[property_id].copy()
        return {}
    
    def get_property_state(self, property_id: int) -> Dict[str, Any]:
        """获取地块状态"""
        return self.property_states.get(property_id, {})
    
    def get_owner_id(self, property_id: int) -> Optional[int]:
        """获取地块所有者ID"""
        state = self.get_property_state(property_id)
        return state.get("owner_id")
    
    def get_building_level(self, property_id: int) -> int:
        """获取地块建筑等级"""
        state = self.get_property_state(property_id)
        return state.get("building_level", 0)
    
    def is_mortgaged(self, property_id: int) -> bool:
        """检查地块是否被抵押"""
        state = self.get_property_state(property_id)
        return state.get("is_mortgaged", False)
    
    def is_owned(self, property_id: int) -> bool:
        """检查地块是否有所有者"""
        return self.get_owner_id(property_id) is not None
    
    def set_owner(self, property_id: int, player_id: Optional[int]) -> None:
        """设置地块所有者"""
        if property_id in self.property_states:
            self.property_states[property_id]["owner_id"] = player_id
            if player_id is None:
                self.property_states[property_id]["building_level"] = 0
                self.property_states[property_id]["is_mortgaged"] = False
    
    def set_building_level(self, property_id: int, level: int) -> None:
        """设置建筑等级"""
        if property_id in self.property_states:
            self.property_states[property_id]["building_level"] = max(0, min(4, level))
    
    def set_mortgaged(self, property_id: int, is_mortgaged: bool) -> None:
        """设置抵押状态"""
        if property_id in self.property_states:
            self.property_states[property_id]["is_mortgaged"] = is_mortgaged
    
    def get_district_properties(self, district: str) -> List[int]:
        """获取指定星系的所有星球ID"""
        properties = get_space_district_properties(district)
        return [p["id"] for p in properties]
    
    def is_district_monopolized(self, district: str, player_id: int) -> bool:
        """检查玩家是否垄断了指定星系"""
        district_prop_ids = self.get_district_properties(district)
        
        for prop_id in district_prop_ids:
            owner = self.get_owner_id(prop_id)
            if owner != player_id:
                return False
        
        return True
    
    def get_player_monopolized_districts(self, player_id: int) -> List[str]:
        """获取玩家垄断的所有星系"""
        monopolized = []
        for district in self.districts:
            if self.is_district_monopolized(district, player_id):
                monopolized.append(district)
        return monopolized
    
    def calculate_rent(self, property_id: int, visitor_player_id: int, 
                       players: List[Player]) -> int:
        """计算过路费"""
        owner_id = self.get_owner_id(property_id)
        
        if owner_id is None or owner_id == visitor_player_id:
            return 0
        
        if self.is_mortgaged(property_id):
            return 0
        
        property_data = self.get_property_data(property_id)
        base_price = property_data.get("price", 0)
        building_level = self.get_building_level(property_id)
        district = property_data.get("district")
        orbit = property_data.get("orbit")
        
        rent = int(base_price * RENT_MULTIPLIER[building_level])
        
        orbit_config = SPACE_MAP_CONFIG["orbits"].get(orbit, {})
        orbit_multiplier = orbit_config.get("rent_multiplier", 1.0)
        rent = int(rent * orbit_multiplier)
        
        if district:
            if self.is_district_monopolized(district, owner_id):
                if building_level == 0:
                    rent = int(rent * MONOPOLY_RENT_MULTIPLIER)
                else:
                    building_bonus = 0.2 * building_level
                    rent = int(rent * (1 + building_bonus))
        
        return rent
    
    def calculate_upgrade_cost(self, property_id: int) -> int:
        """计算升级费用"""
        property_data = self.get_property_data(property_id)
        base_price = property_data.get("price", 0)
        current_level = self.get_building_level(property_id)
        
        if current_level >= 4:
            return 0
        
        next_level = current_level + 1
        return int(base_price * BUILDING_COST_MULTIPLIER[next_level])
    
    def calculate_sell_price(self, property_id: int) -> int:
        """计算出售价格（半价）"""
        property_data = self.get_property_data(property_id)
        base_price = property_data.get("price", 0)
        building_level = self.get_building_level(property_id)
        
        sell_price = int(base_price * 0.5)
        
        for level in range(1, building_level + 1):
            sell_price += int(base_price * BUILDING_COST_MULTIPLIER[level] * 0.5)
        
        return sell_price
    
    def get_total_properties(self) -> int:
        """获取地图总格子数"""
        return len(self.board_data)
    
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
        return 4
    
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
    
    def get_property_rect(self, property_id: int) -> Optional[pygame.Rect]:
        """获取地块的矩形区域"""
        pos_data = self.property_positions.get(property_id)
        if pos_data:
            return pos_data["rect"].copy()
        return None
    
    def get_property_position(self, property_id: int) -> Tuple[int, int]:
        """获取地块的中心位置"""
        rect = self.get_property_rect(property_id)
        if rect:
            return (rect.centerx, rect.centery)
        return (0, 0)
    
    def get_clicked_property(self, mouse_pos: Tuple[int, int]) -> Optional[int]:
        """获取鼠标点击的地块ID"""
        for prop_id, pos_data in self.property_positions.items():
            rect = pos_data["rect"]
            if rect.collidepoint(mouse_pos):
                return prop_id
        return None
    
    def draw_board(self, surface: pygame.Surface, players: List[Player], 
                   fonts: Dict[str, pygame.font.Font]) -> None:
        """绘制整个星际地图棋盘"""
        board_rect = pygame.Rect(BOARD_X, BOARD_Y, BOARD_OUTER_WIDTH, BOARD_OUTER_HEIGHT)
        
        self._draw_space_background(surface, board_rect)
        
        self._draw_orbits(surface)
        
        for prop_id in range(len(self.board_data)):
            self._draw_property(surface, prop_id, players, fonts)
    
    def _draw_space_background(self, surface: pygame.Surface, board_rect: pygame.Rect) -> None:
        """绘制深空背景"""
        import random
        
        bg_color = SPACE_COLORS["background"]
        pygame.draw.rect(surface, bg_color, board_rect)
        
        star_color = SPACE_COLORS["star"]
        for _ in range(100):
            x = board_rect.x + random.randint(0, board_rect.width)
            y = board_rect.y + random.randint(0, board_rect.height)
            size = random.randint(1, 3)
            alpha = random.randint(100, 255)
            
            star_surface = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(star_surface, (*star_color, alpha), (size, size), size)
            surface.blit(star_surface, (x - size, y - size))
        
        self._draw_nebula(surface, board_rect.x + 100, board_rect.y + 100, 
                          200, SPACE_COLORS["nebula_blue"])
        self._draw_nebula(surface, board_rect.x + 500, board_rect.y + 400, 
                          180, SPACE_COLORS["nebula_purple"])
        self._draw_nebula(surface, board_rect.x + 200, board_rect.y + 600, 
                          150, SPACE_COLORS["nebula_pink"])
    
    def _draw_nebula(self, surface: pygame.Surface, x: int, y: int, 
                     radius: int, color: Tuple[int, int, int]) -> None:
        """绘制星云效果"""
        for i in range(20):
            offset_x = int((i - 10) * radius / 15)
            offset_y = int(math.sin(i * 0.5) * radius / 3)
            
            nebula_surface = pygame.Surface((radius, radius), pygame.SRCALPHA)
            pygame.draw.ellipse(nebula_surface, (*color, 20), 
                               (0, 0, radius, radius // 2))
            surface.blit(nebula_surface, (x + offset_x, y + offset_y))
    
    def _draw_orbits(self, surface: pygame.Surface) -> None:
        """绘制三层轨道线"""
        center_x = BOARD_X + BOARD_OUTER_WIDTH // 2
        center_y = BOARD_Y + BOARD_OUTER_HEIGHT // 2
        
        orbits = [
            (380, SPACE_COLORS["orbit_outer"], 2),
            (300, SPACE_COLORS["orbit_middle"], 2),
            (220, SPACE_COLORS["orbit_inner"], 2),
        ]
        
        for radius, color, width in orbits:
            for i in range(360):
                angle = math.radians(i)
                x = center_x + int(math.cos(angle) * radius)
                y = center_y + int(math.sin(angle) * radius)
                
                if i % 30 < 15:
                    pygame.draw.circle(surface, (*color, 100), (x, y), width)
    
    def _draw_property(self, surface: pygame.Surface, property_id: int, 
                       players: List[Player], fonts: Dict[str, pygame.font.Font]) -> None:
        """绘制单个格子"""
        if property_id not in self.property_positions:
            return
        
        pos_data = self.property_positions[property_id]
        rect = pos_data["rect"]
        prop_data = self.board_data[property_id]
        prop_state = self.property_states[property_id]
        
        prop_type = prop_data["type"]
        name = prop_data["name"]
        district_color = prop_data.get("district_color")
        orbit = prop_data.get("orbit")
        
        bg_color = self._get_space_bg_color(prop_type, orbit)
        border_color = self._get_space_border_color(prop_type, orbit)
        
        pygame.draw.rect(surface, bg_color, rect, border_radius=4)
        pygame.draw.rect(surface, border_color, rect, width=1, border_radius=4)
        
        if prop_type == PropertyType.PROPERTY and district_color:
            side = pos_data["side"]
            if side in ["bottom", "top"]:
                color_bar_height = 8
                if side == "top":
                    color_bar_rect = pygame.Rect(rect.x, rect.y, rect.width, color_bar_height)
                else:
                    color_bar_rect = pygame.Rect(rect.x, rect.y, rect.width, color_bar_height)
            else:
                color_bar_width = 8
                if side == "right":
                    color_bar_rect = pygame.Rect(rect.x + rect.width - color_bar_width, rect.y, 
                                                  color_bar_width, rect.height)
                else:
                    color_bar_rect = pygame.Rect(rect.x, rect.y, color_bar_width, rect.height)
            
            pygame.draw.rect(surface, district_color, color_bar_rect)
        
        owner_id = prop_state.get("owner_id")
        is_mortgaged = prop_state.get("is_mortgaged", False)
        
        if owner_id is not None:
            owner_color = GRAY
            for player in players:
                if player.player_id == owner_id:
                    owner_color = player.color
                    break
            
            border_width = 3
            pygame.draw.rect(surface, owner_color, rect, width=border_width)
            
            if is_mortgaged:
                overlay = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
                overlay.fill((255, 0, 0, 100))
                surface.blit(overlay, (rect.x, rect.y))
                
                font = fonts.get("small", pygame.font.Font(None, 12))
                Helpers.draw_text(surface, "抵押", font, RED, 
                                 rect.centerx, rect.centery - 5, center=True)
        
        building_level = prop_state.get("building_level", 0)
        if building_level > 0 and prop_type == PropertyType.PROPERTY:
            self._draw_space_buildings(surface, rect, building_level, pos_data["side"], orbit)
        
        font = fonts.get("small", pygame.font.Font(None, 14))
        
        if pos_data["is_corner"]:
            text_y = rect.centery
            if prop_type == PropertyType.START:
                text_y -= 10
            Helpers.draw_text(surface, name, font, WHITE, rect.centerx, text_y, center=True)
            
            if prop_type == PropertyType.START:
                Helpers.draw_text(surface, "补给站", font, CYAN, rect.centerx, text_y + 15, center=True)
        else:
            side = pos_data["side"]
            
            if side in ["bottom", "top"]:
                text_y = rect.y + 12 if district_color else rect.y + 5
                Helpers.draw_text(surface, name, font, WHITE, rect.centerx, text_y, center=True)
                
                if prop_type == PropertyType.PROPERTY:
                    price = prop_data.get("price", 0)
                    if price > 0:
                        price_text = f"¥{price}"
                        Helpers.draw_text(surface, price_text, font, WHITE, 
                                         rect.centerx, rect.bottom - 10, center=True)
            else:
                text_x = rect.centerx
                text_y = rect.centery - 10
                Helpers.draw_text(surface, name, font, WHITE, text_x, text_y, center=True)
                
                if prop_type == PropertyType.PROPERTY:
                    price = prop_data.get("price", 0)
                    if price > 0:
                        price_text = f"¥{price}"
                        Helpers.draw_text(surface, price_text, font, WHITE, 
                                         text_x, text_y + 15, center=True)
    
    def _get_space_bg_color(self, prop_type: str, orbit: str) -> Tuple[int, int, int]:
        """获取星际地图格子背景色"""
        orbit_color = SPACE_COLORS.get(f"orbit_{orbit}", (100, 100, 150))
        
        if prop_type == PropertyType.START:
            return (255, 215, 0)
        elif prop_type == PropertyType.JAIL:
            return (80, 40, 80)
        elif prop_type == PropertyType.FREE_PARKING:
            return (40, 80, 60)
        elif prop_type == PropertyType.GO_TO_JAIL:
            return (100, 30, 30)
        elif prop_type == PropertyType.CHANCE:
            return (60, 100, 160)
        elif prop_type == PropertyType.FATE:
            return (120, 60, 60)
        elif prop_type == PropertyType.TAX:
            return (80, 80, 80)
        elif prop_type == PropertyType.WELFARE:
            return (40, 100, 60)
        elif prop_type == PropertyType.RANDOM_EVENT:
            return (120, 100, 60)
        elif prop_type == SpacePropertyType.BLACK_HOLE:
            return (20, 0, 40)
        elif prop_type == SpacePropertyType.SPACE_STATION:
            return (100, 100, 180)
        
        return tuple(max(30, c - 20) for c in orbit_color)
    
    def _get_space_border_color(self, prop_type: str, orbit: str) -> Tuple[int, int, int]:
        """获取星际地图格子边框色"""
        orbit_color = SPACE_COLORS.get(f"orbit_{orbit}", (150, 150, 200))
        
        if prop_type == PropertyType.START:
            return (200, 170, 0)
        elif prop_type == PropertyType.JAIL:
            return (120, 80, 120)
        elif prop_type == PropertyType.FREE_PARKING:
            return (80, 140, 100)
        elif prop_type == PropertyType.GO_TO_JAIL:
            return (150, 50, 50)
        elif prop_type == PropertyType.CHANCE:
            return (100, 150, 200)
        elif prop_type == PropertyType.FATE:
            return (180, 100, 100)
        elif prop_type == PropertyType.TAX:
            return (120, 120, 120)
        elif prop_type == SpacePropertyType.BLACK_HOLE:
            return (60, 20, 100)
        elif prop_type == SpacePropertyType.SPACE_STATION:
            return (150, 150, 220)
        
        return orbit_color
    
    def _draw_space_buildings(self, surface: pygame.Surface, rect: pygame.Rect, 
                               building_level: int, side: str, orbit: str) -> None:
        """绘制星际建筑（星球前哨、空间站等）"""
        building_names = SPACE_BUILDING_LEVELS
        is_vertical = side in ["left", "right"]
        
        orbit_color = SPACE_COLORS.get(f"orbit_{orbit}", (150, 150, 200))
        
        if building_level == 4:
            fortress_width = 22
            fortress_height = 24
            
            if is_vertical:
                fortress_x = rect.centerx - fortress_width // 2
                fortress_y = rect.centery - fortress_height // 2
            else:
                fortress_x = rect.centerx - fortress_width // 2
                fortress_y = rect.bottom - fortress_height - 5
            
            fortress_rect = pygame.Rect(fortress_x, fortress_y, fortress_width, fortress_height)
            pygame.draw.rect(surface, orbit_color, fortress_rect, border_radius=2)
            pygame.draw.rect(surface, tuple(max(0, c - 50) for c in orbit_color), 
                            fortress_rect, width=2, border_radius=2)
            
            dome_height = 8
            dome_rect = pygame.Rect(fortress_x - 2, fortress_y - dome_height, 
                                    fortress_width + 4, dome_height)
            pygame.draw.ellipse(surface, tuple(min(255, c + 30) for c in orbit_color), dome_rect)
            
            window_color = (255, 255, 200)
            for row in range(3):
                row_y = fortress_y + 6 + row * 6
                pygame.draw.rect(surface, window_color, 
                               (fortress_x + 3, row_y, 4, 3))
                pygame.draw.rect(surface, window_color, 
                               (fortress_x + 9, row_y, 4, 3))
                pygame.draw.rect(surface, window_color, 
                               (fortress_x + 15, row_y, 4, 3))
        else:
            building_configs = [
                None,
                {"wall_color": tuple(max(50, c - 30) for c in orbit_color), 
                 "roof_color": tuple(max(30, c - 50) for c in orbit_color),
                 "width": 16, "height": 14, "windows": 1},
                {"wall_color": tuple(max(60, c - 20) for c in orbit_color),
                 "roof_color": tuple(max(40, c - 40) for c in orbit_color),
                 "width": 14, "height": 16, "windows": 2},
                {"wall_color": orbit_color,
                 "roof_color": tuple(max(50, c - 30) for c in orbit_color),
                 "width": 14, "height": 18, "windows": 3},
            ]
            
            if building_level >= len(building_configs):
                return
            
            config = building_configs[building_level]
            if not config:
                return
            
            house_width = config["width"]
            house_height = config["height"]
            spacing = 4
            
            if is_vertical:
                total_width = building_level * house_width + (building_level - 1) * spacing
                start_x = rect.centerx - total_width // 2
                base_y = rect.centery - house_height // 2
            else:
                total_width = building_level * house_width + (building_level - 1) * spacing
                start_x = rect.centerx - total_width // 2
                base_y = rect.bottom - house_height - 6
            
            for i in range(building_level):
                house_x = start_x + i * (house_width + spacing)
                house_y = base_y
                
                roof_height = 5
                if building_level == 1:
                    roof_points = [
                        (house_x, house_y + roof_height),
                        (house_x + house_width // 2, house_y - 2),
                        (house_x + house_width, house_y + roof_height)
                    ]
                    pygame.draw.polygon(surface, config["roof_color"], roof_points)
                    pygame.draw.polygon(surface, (30, 30, 30), roof_points, width=1)
                else:
                    roof_rect = pygame.Rect(house_x - 1, house_y - 2, house_width + 2, 3)
                    pygame.draw.rect(surface, config["roof_color"], roof_rect)
                
                wall_rect = pygame.Rect(house_x, house_y + roof_height, 
                                        house_width, house_height - roof_height)
                pygame.draw.rect(surface, config["wall_color"], wall_rect)
                pygame.draw.rect(surface, (50, 50, 50), wall_rect, width=1)
                
                window_color = (255, 255, 200)
                window_width = 3
                window_height = 3
                
                if building_level == 1:
                    pygame.draw.rect(surface, (80, 50, 20), 
                                   (house_x + house_width // 2 - 2, 
                                    house_y + roof_height + 3, 4, house_height - roof_height - 3))
                    pygame.draw.rect(surface, window_color, 
                                   (house_x + 2, house_y + roof_height + 4, 3, 3))
                else:
                    num_windows = config["windows"]
                    for row in range(num_windows):
                        row_y = house_y + roof_height + 2 + row * 5
                        pygame.draw.rect(surface, window_color, 
                                       (house_x + 2, row_y, window_width, window_height))
                        pygame.draw.rect(surface, window_color, 
                                       (house_x + house_width - 2 - window_width, row_y, 
                                        window_width, window_height))
    
    def to_dict(self) -> Dict[str, Any]:
        """序列化为字典（用于存档）"""
        return {
            "property_states": self.property_states.copy()
        }
    
    def from_dict(self, data: Dict[str, Any]) -> None:
        """从字典反序列化（用于读档）"""
        if "property_states" in data:
            loaded_states = data["property_states"]
            for key, value in loaded_states.items():
                try:
                    int_key = int(key)
                    self.property_states[int_key] = value
                except (ValueError, TypeError):
                    if isinstance(key, int):
                        self.property_states[key] = value
