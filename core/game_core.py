import pygame
import json
import os
import random
from typing import List, Dict, Any, Optional, Tuple, Callable
from enum import Enum

from config.constants import *
from config.board_data import BOARD_DATA, get_district_properties
from config.space_map_data import SPACE_BOARD_DATA, get_space_district_properties
from models.player import Player, PlayerType
from managers import (
    BoardManager, DiceManager, CardManager, 
    BankSystem, ItemManager, AIController,
    CardType, AIActionType, TradeManager, TradeOffer, TradeStatus,
    WeatherManager, EventManager, StockMarket, StockTrend
)
from managers.space_board_manager import SpaceBoardManager
from managers.space_card_manager import SpaceCardManager, SpaceCardType
from managers.space_item_manager import SpaceItemManager
from ui import UIManager, UIState
from utils.helpers import Helpers


class GamePhase(Enum):
    """游戏阶段枚举"""
    WAITING = "waiting"              # 等待中
    ROLL_DICE = "roll_dice"          # 掷骰子阶段
    MOVING = "moving"                # 移动中
    LANDING = "landing"              # 到达格子
    BUYING = "buying"                # 购买决策
    UPGRADING = "upgrading"          # 升级建筑决策
    EVENT = "event"                  # 处理事件
    CARD_DISPLAY = "card_display"    # 显示卡牌
    BANKRUPTCY = "bankruptcy"        # 破产处理
    VICTORY = "victory"              # 胜利
    TRADE_INITIATING = "trade_initiating"    # 发起交易中
    TRADE_WAITING = "trade_waiting"          # 等待交易回应
    TRADE_INCOMING = "trade_incoming"        # 收到交易报价


class GameCore:
    """
    游戏核心类：协调所有模块，管理游戏流程和规则
    """
    
    def __init__(self, screen_width: int, screen_height: int):
        """
        初始化游戏核心
        :param screen_width: 屏幕宽度
        :param screen_height: 屏幕高度
        """
        self.screen_width = screen_width
        self.screen_height = screen_height
        
        # 游戏状态
        self.current_phase = GamePhase.WAITING
        self.game_started = False
        self.game_paused = False
        self.turn_number = 0
        
        # 玩家配置
        self.num_players = 2
        self.player_configs: List[Dict[str, Any]] = []
        
        # 地图类型
        self.map_type = MapType.CITY
        
        # 玩家列表
        self.players: List[Player] = []
        self.current_player_idx = 0
        
        # 管理器
        self.board_manager = BoardManager()
        self.dice_manager = DiceManager()
        self.card_manager = CardManager()
        self.bank_system = BankSystem()
        self.item_manager = ItemManager()
        self.trade_manager = TradeManager()
        self.ai_controller: Optional[AIController] = None
        
        # 星际地图专用管理器（仅在星际地图时使用）
        self.space_board_manager: Optional[SpaceBoardManager] = None
        self.space_card_manager: Optional[SpaceCardManager] = None
        self.space_item_manager: Optional[SpaceItemManager] = None
        
        # 天气和事件管理器
        self.weather_manager = WeatherManager()
        self.event_manager = EventManager()
        
        # 股市管理器
        self.stock_market = StockMarket()
        
        # UI管理器
        self.ui_manager = UIManager(screen_width, screen_height)
        self._setup_ui_buttons()
        
        # 当前事件数据
        self.current_event_data: Dict[str, Any] = {}
        
        # 消息队列
        self.message_queue: List[Dict[str, Any]] = []
        
        # 移动动画数据
        self.move_animation_data: Dict[str, Any] = {}
        
        # 存档目录 - 使用绝对路径
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.save_dir = os.path.join(base_dir, SAVE_DIR)
        os.makedirs(self.save_dir, exist_ok=True)
        print(f"存档目录: {self.save_dir}")
    
    def _setup_ui_buttons(self) -> None:
        """设置UI按钮回调"""
        # 创建按钮
        self.ui_manager.create_main_menu_buttons()
        self.ui_manager.create_gameplay_buttons()
        self.ui_manager.create_pause_buttons()
        
        # 设置主菜单按钮回调
        for button in self.ui_manager.buttons["main_menu"]:
            if button.text == "开始游戏":
                button.callback = self._start_new_game
            elif button.text == "读取存档":
                button.callback = self._load_game
            elif button.text == "退出游戏":
                button.callback = self._quit_game
        
        # 设置游戏界面按钮回调
        for button in self.ui_manager.buttons["gameplay"]:
            if button.text == "掷骰子":
                button.callback = self._roll_dice_action
            elif button.text == "结束回合":
                button.callback = self._end_turn_action
            elif button.text == "发起交易":
                button.callback = self._start_trade_action
            elif button.text == "股市":
                button.callback = self._open_stock_market_action
            elif button.text == "存款":
                button.callback = self._deposit_action
            elif button.text == "取款":
                button.callback = self._withdraw_action
            elif button.text == "道具背包":
                button.callback = self._show_items_action
            elif button.text == "保存":
                button.callback = self._save_game_action
            elif button.text == "暂停":
                button.callback = self._pause_action
        
        # 设置暂停界面按钮回调
        for button in self.ui_manager.buttons["pause"]:
            if button.text == "继续游戏":
                button.callback = self._resume_action
            elif button.text == "保存游戏":
                button.callback = self._save_game_action
            elif button.text == "返回主菜单":
                button.callback = self._return_to_menu_action
    
    # ==================== 游戏初始化 ====================
    
    def setup_players(self, num_players: int, player_types: List[PlayerType]) -> None:
        """
        设置玩家
        :param num_players: 玩家数量（2-4）
        :param player_types: 玩家类型列表
        """
        self.num_players = min(4, max(2, num_players))
        self.players = []
        
        for i in range(self.num_players):
            player = Player(
                player_id=i,
                name=PLAYER_NAMES[i],
                color=PLAYER_COLORS[i],
                player_type=player_types[i] if i < len(player_types) else PlayerType.HUMAN
            )
            self.players.append(player)
        
        # 初始化AI控制器
        self.ai_controller = AIController(
            self.board_manager,
            self.bank_system,
            self.item_manager
        )
    
    def start_game(self, num_players: int = 2, 
                   player_types: Optional[List[PlayerType]] = None) -> None:
        """
        开始新游戏
        :param num_players: 玩家数量
        :param player_types: 玩家类型列表
        """
        if player_types is None:
            player_types = [PlayerType.HUMAN] * num_players
        
        # 设置玩家
        self.setup_players(num_players, player_types)
        
        # 重置回合
        self.turn_number = 1
        self.current_player_idx = 0
        
        # 重置游戏状态
        self.current_phase = GamePhase.ROLL_DICE
        self.game_started = True
        self.game_paused = False
        
        # 根据地图类型初始化管理器
        if self.map_type == MapType.SPACE:
            # 星际地图
            self.space_board_manager = SpaceBoardManager()
            self.space_card_manager = SpaceCardManager()
            self.space_item_manager = SpaceItemManager()
            
            # 基础管理器（用于兼容现有代码）
            self.board_manager = self.space_board_manager
            self.card_manager = self.space_card_manager
            self.item_manager = self.space_item_manager
            
            self.ai_controller = AIController(
                self.space_board_manager,
                self.bank_system,
                self.space_item_manager
            )
        else:
            # 城市地图（默认）
            self.space_board_manager = None
            self.space_card_manager = None
            self.space_item_manager = None
            
            self.board_manager = BoardManager()
            self.card_manager = CardManager()
            self.item_manager = ItemManager()
            
            self.ai_controller = AIController(
                self.board_manager,
                self.bank_system,
                self.item_manager
            )
        
        # 其他公共管理器
        self.dice_manager = DiceManager()
        self.bank_system = BankSystem()
        self.trade_manager = TradeManager()
        self.weather_manager = WeatherManager()
        self.event_manager = EventManager()
        self.stock_market = StockMarket()
        
        # 设置UI状态
        self.ui_manager.current_state = UIState.GAMEPLAY
        
        # 开始第一个玩家的回合
        self._start_turn()
        
        map_name = "星际地图" if self.map_type == MapType.SPACE else "城市地图"
        self._add_message(f"游戏开始！{map_name}模式", GOLD)
    
    # ==================== 回合管理 ====================
    
    def _start_turn(self) -> None:
        """开始当前玩家的回合"""
        current_player = self.players[self.current_player_idx]
        
        # 跳过破产玩家
        while current_player.is_bankrupt:
            self.current_player_idx = (self.current_player_idx + 1) % len(self.players)
            if self.current_player_idx == 0:
                self.turn_number += 1
            current_player = self.players[self.current_player_idx]
        
        # 检查暴风雪天气 - 全员跳过回合
        if self.weather_manager.should_skip_turn():
            self._add_message(f"暴风雪来袭！所有玩家本回合无法行动", RED)
            # 直接结束回合
            current_player.has_rolled = True
            self.current_phase = GamePhase.WAITING
            self._end_turn()
            return
        
        current_player.start_turn()
        
        # 结算存款利息
        has_interest, interest_msg = self.bank_system.pay_deposit_interest(current_player)
        if has_interest:
            self._add_message(f"{current_player.name}: {interest_msg}", GREEN)
        
        # 更新贷款状态
        has_loan_update, loan_msg = self.bank_system.update_loan_turn(current_player)
        if has_loan_update:
            self._add_message(f"{current_player.name}: {loan_msg}", RED)
        
        # 检查是否在监狱中
        if current_player.is_in_jail:
            self._add_message(f"{current_player.name} 在监狱中，剩余 {current_player.jail_turns_left} 回合", ORANGE)
            
            # AI自动决定
            if current_player.is_ai():
                self._handle_ai_jail_decision(current_player)
        
        # 检查是否有待处理交易
        pending_trades = self.trade_manager.get_pending_trades(current_player.player_id)
        
        if pending_trades:
            if current_player.is_ai():
                # AI自动处理交易
                for trade in pending_trades:
                    initiator = self.players[trade.initiator_id]
                    if initiator:
                        accept, reason = self.trade_manager.ai_evaluate_trade(
                            current_player, trade, self.players
                        )
                        
                        if accept:
                            success, message = trade.execute(initiator, current_player)
                            if success:
                                for prop_id in trade.offer_properties:
                                    self.board_manager.set_owner(prop_id, current_player.player_id)
                                for prop_id in trade.request_properties:
                                    self.board_manager.set_owner(prop_id, initiator.player_id)
                                
                                self._add_message(f"交易成功！{trade.get_description()}", GREEN)
                        else:
                            self._add_message(f"{current_player.name} 拒绝了交易: {reason}", ORANGE)
                        
                        self.trade_manager.remove_pending_trade(current_player.player_id, trade)
            else:
                # 人类玩家，显示待处理交易
                first_trade = pending_trades[0]
                self.trade_manager.active_trade = first_trade
                
                # 初始化UI交易界面
                self.ui_manager.init_trade_ui(self.players, self.current_player_idx)
                self.ui_manager.trade_offer = first_trade
                self.ui_manager.trade_initiator_idx = first_trade.initiator_id
                self.ui_manager.trade_phase = "incoming_trade"
                
                self.current_phase = GamePhase.TRADE_INCOMING
                self._add_message(f"{current_player.name}，你有待处理的交易报价！", ORANGE)
                self._update_button_states()
                return
        
        self.current_phase = GamePhase.ROLL_DICE
        
        # 更新按钮状态
        self._update_button_states()
    
    def _end_turn(self) -> None:
        """结束当前回合"""
        current_player = self.players[self.current_player_idx]
        current_player.end_turn()
        
        # 检查天气变化（在回合结束时）
        self._check_weather_change()
        
        # 检查是否是最后一个玩家，如果是，更新股票价格和事件
        is_last_player = (self.current_player_idx == len(self.players) - 1)
        
        # 切换到下一个玩家
        self.current_player_idx = (self.current_player_idx + 1) % len(self.players)
        
        # 如果是最后一个玩家，一轮结束，更新股票价格
        if is_last_player:
            self.turn_number += 1
            self._update_stock_prices()
            self._check_event_trigger()
        
        # 检查胜利条件
        if self._check_victory():
            return
        
        # 开始新回合
        self._start_turn()
    
    def _update_stock_prices(self) -> None:
        """更新股票价格（每回合结束后调用）"""
        is_festival = self.event_manager.is_festival()
        current_weather = self.weather_manager.get_current_weather()
        is_bad_event = (current_weather == WeatherType.BLIZZARD)
        
        if is_festival:
            self._add_message("🎊 节日利好！优质股票大涨！", GOLD)
        elif is_bad_event:
            self._add_message("❄️ 暴风雪来袭！市场恐慌，部分股票崩盘！", RED)
        
        changes = self.stock_market.update_stock_prices(
            self.turn_number,
            is_bad_event=is_bad_event,
            is_festival=is_festival
        )
        
        up_count = sum(1 for c in changes.values() if c["trend"] == "up")
        down_count = sum(1 for c in changes.values() if c["trend"] == "down")
        flat_count = sum(1 for c in changes.values() if c["trend"] == "flat")
        
        self._add_message(f"股市更新：{up_count}涨 / {down_count}跌 / {flat_count}平", CYAN)
    
    def _check_weather_change(self) -> None:
        """检查天气变化"""
        changed, old_weather, new_weather = self.weather_manager.check_weather_change()
        
        if changed:
            old_name = WEATHER_CONFIG.get(old_weather, {}).get("name", "未知")
            new_config = WEATHER_CONFIG.get(new_weather, {})
            new_name = new_config.get("name", "未知")
            new_desc = new_config.get("description", "")
            
            self._add_message(f"天气变化: {old_name} → {new_name}", CYAN)
            if new_desc:
                self._add_message(new_desc, YELLOW)
    
    def _check_event_trigger(self) -> None:
        """检查事件触发（节日等）"""
        triggered, event_type = self.event_manager.check_event_trigger(self.weather_manager)
        
        if triggered and event_type is not None:
            # 新事件触发
            event_config = self.event_manager.get_event_config()
            event_name = event_config.get("name", "未知事件")
            event_desc = event_config.get("description", "")
            
            self._add_message(f"🎉 {event_name} 开始了！", GOLD)
            if event_desc:
                self._add_message(event_desc, YELLOW)
        elif not triggered and event_type is not None:
            # 事件结束
            event_config = FESTIVAL_CONFIG
            event_name = event_config.get("name", "未知事件")
            self._add_message(f"{event_name} 结束了", ORANGE)
    
    # ==================== 骰子和移动 ====================
    
    def _roll_dice_action(self) -> None:
        """掷骰子动作"""
        current_player = self.players[self.current_player_idx]
        
        if current_player.has_rolled:
            self._add_message("你已经掷过骰子了", RED)
            return
        
        if current_player.is_in_jail:
            # 在监狱中尝试摇出双倍出狱
            dice1, dice2, is_double = self.dice_manager.roll()
            
            if is_double:
                # 摇出双倍，出狱
                current_player.try_leave_jail(rolled_double=True)
                self._add_message(f"{current_player.name} 摇出双倍，出狱了！", GREEN)
                
                # 移动
                total = dice1 + dice2
                self._move_player(current_player, total)
            else:
                # 没摇出双倍，在监狱中等待
                current_player.try_leave_jail()
                self._add_message(f"{current_player.name} 没摇出双倍，继续在监狱中", ORANGE)
                
                if not current_player.is_in_jail:
                    # 回合数到了出狱
                    self._add_message(f"{current_player.name} 服刑期满出狱", GREEN)
                
                current_player.has_rolled = True
                self.current_phase = GamePhase.WAITING
        else:
            # 检查遥控骰子
            remote_target = self.item_manager.check_remote_dice(current_player)
            if remote_target is not None:
                # 使用遥控骰子
                dice1 = min(6, remote_target - 1) if remote_target > 1 else 1
                dice2 = remote_target - dice1
                is_double = (dice1 == dice2)
                self.dice_manager.dice1_value = dice1
                self.dice_manager.dice2_value = dice2
                self._add_message(f"{current_player.name} 使用遥控骰子: {dice1} + {dice2} = {remote_target}", CYAN)
            else:
                # 获取天气偏差
                dice_bias = self.weather_manager.get_dice_bias()
                
                # 掷骰子（考虑天气影响）
                if dice_bias == "low":
                    # 雨天：低点数模式
                    dice1, dice2, is_double = self.dice_manager.roll(dice_bias="low")
                    self._add_message(f"{current_player.name} 掷出: {dice1} + {dice2} = {dice1 + dice2} (雨天影响)", 
                                     GOLD if is_double else WHITE)
                else:
                    # 正常掷骰子
                    dice1, dice2, is_double = self.dice_manager.roll()
                    self._add_message(f"{current_player.name} 掷出: {dice1} + {dice2} = {dice1 + dice2}", 
                                     GOLD if is_double else WHITE)
            
            total = self.dice_manager.get_total()
            is_double = self.dice_manager.is_double()
            
            # 大雾天气：随机偏移±1格
            if self.weather_manager.is_foggy():
                original_total = total
                total = self.dice_manager.apply_random_offset(total)
                if total != original_total:
                    offset = total - original_total
                    offset_text = f"+{offset}" if offset > 0 else f"{offset}"
                    self._add_message(f"大雾影响，步数{offset_text}: {original_total} → {total}", CYAN)
            
            # 处理双倍骰子
            if is_double:
                current_player.double_dice_count += 1
                self._add_message(f"双倍！获得额外回合", YELLOW)
                
                # 连续三次双倍入狱
                if current_player.double_dice_count >= 3:
                    jail_position = self.board_manager.get_jail_position()
                    current_player.go_to_jail(jail_position)
                    self._add_message(f"连续三次双倍！{current_player.name} 被送入监狱", RED)
                    current_player.has_rolled = True
                    self.current_phase = GamePhase.WAITING
                    return
            else:
                current_player.double_dice_count = 0
            
            current_player.has_rolled = True
            
            # 移动玩家
            self._move_player(current_player, total)
    
    def _move_player(self, player: Player, steps: int) -> None:
        """
        移动玩家
        :param player: 玩家
        :param steps: 移动步数
        """
        total_properties = self.board_manager.get_total_properties()
        old_position = player.position
        passed_start, new_position = player.move_forward(steps, total_properties)
        
        # 路过起点奖励
        if passed_start:
            player.add_cash(PASS_START_REWARD)
            self._add_message(f"{player.name} 路过起点，获得 ¥{PASS_START_REWARD}", GREEN)
        
        # 检查是否停在起点
        if new_position == 0:
            player.add_cash(STAY_START_REWARD)
            self._add_message(f"{player.name} 停在起点，额外获得 ¥{STAY_START_REWARD}", GOLD)
        
        # 处理到达的格子
        self._handle_landing(player, new_position)
    
    # ==================== 格子事件处理 ====================
    
    def _handle_landing(self, player: Player, position: int) -> None:
        """
        处理玩家到达格子
        :param player: 玩家
        :param position: 位置
        """
        self.current_phase = GamePhase.LANDING
        
        property_data = self.board_manager.get_property_data(position)
        prop_type = property_data.get("type")
        
        self.current_event_data = {
            "player": player,
            "position": position,
            "property_data": property_data,
        }
        
        if prop_type == PropertyType.PROPERTY:
            # 普通地产
            owner_id = self.board_manager.get_owner_id(position)
            
            if owner_id is None:
                # 空地，可以购买
                self._handle_buy_property(player, position)
            elif owner_id == player.player_id:
                # 自己的地，检查是否可以升级建筑
                self._handle_upgrade_opportunity(player, position)
            else:
                # 别人的地，付过路费
                self._handle_pay_rent(player, position, owner_id)
        
        elif prop_type == PropertyType.CHANCE:
            # 机会卡
            self._handle_chance_card(player)
        
        elif prop_type == PropertyType.FATE:
            # 命运卡
            self._handle_fate_card(player)
        
        elif prop_type == PropertyType.TAX:
            # 税务格
            self._handle_tax(player, property_data)
        
        elif prop_type == PropertyType.GO_TO_JAIL:
            # 去监狱
            jail_position = self.board_manager.get_jail_position()
            player.go_to_jail(jail_position)
            self._add_message(f"{player.name} 被送入监狱！", RED)
            self.current_phase = GamePhase.WAITING
        
        elif prop_type == PropertyType.WELFARE:
            # 福利广场
            welfare_amount = random.randint(500, 2000)
            player.add_cash(welfare_amount)
            self._add_message(f"{player.name} 从福利广场领取 ¥{welfare_amount}", GREEN)
            self.current_phase = GamePhase.WAITING
        
        elif prop_type == PropertyType.RANDOM_EVENT:
            # 随机事件
            self._handle_random_event(player)
        
        elif prop_type == PropertyType.JAIL:
            # 路过监狱
            self._add_message(f"{player.name} 路过监狱，安全", CYAN)
            self.current_phase = GamePhase.WAITING
        
        elif prop_type == PropertyType.FREE_PARKING:
            # 免费休息
            self._add_message(f"{player.name} 在免费休息区休息", CYAN)
            self.current_phase = GamePhase.WAITING
        
        elif prop_type == PropertyType.START:
            # 起点（已处理过奖励）
            self.current_phase = GamePhase.WAITING
        
        elif prop_type == SpacePropertyType.BLACK_HOLE:
            # 时空黑洞格
            self._handle_black_hole(player)
        
        elif prop_type == SpacePropertyType.SPACE_STATION:
            # 星际金融空间站
            self._handle_space_station(player)
    
    def _handle_black_hole(self, player: Player) -> None:
        """
        处理时空黑洞格
        :param player: 玩家
        """
        self._add_message(f"{player.name} 进入了时空黑洞！", PURPLE)
        
        events = SPACE_BLACK_HOLE_EVENTS
        roll = random.random()
        cumulative = 0.0
        
        event_type = None
        for key, event_data in events.items():
            cumulative += event_data.get("chance", 0)
            if roll <= cumulative:
                event_type = key
                break
        
        if event_type is None:
            event_type = "teleport"
        
        event_data = events[event_type]
        
        if event_type == "teleport":
            # 随机传送
            total_properties = len(self.board_manager.board_data) if hasattr(self.board_manager, 'board_data') else 60
            new_position = random.randint(0, total_properties - 1)
            
            player.position = new_position
            self._add_message(f"时空扭曲！{player.name} 被传送到位置 {new_position}", CYAN)
            
            self._handle_landing(player, new_position)
            return
            
        elif event_type == "lose_gold":
            # 金币丢失
            min_loss = event_data.get("min_loss", 500)
            max_loss = event_data.get("max_loss", 3000)
            loss = random.randint(min_loss, max_loss)
            
            actual_loss = min(player.cash, loss)
            player.deduct_cash(actual_loss)
            
            self._add_message(f"黑洞吞噬了 {player.name} 的 ¥{actual_loss}！", RED)
            
        elif event_type == "treasure":
            # 发现星际宝藏
            min_gain = event_data.get("min_gain", 2000)
            max_gain = event_data.get("max_gain", 10000)
            gain = random.randint(min_gain, max_gain)
            
            player.add_cash(gain)
            self._add_message(f"{player.name} 发现了星际宝藏！获得 ¥{gain}", GOLD)
        
        self.current_phase = GamePhase.WAITING
    
    def _handle_space_station(self, player: Player) -> None:
        """
        处理星际金融空间站
        :param player: 玩家
        """
        self._add_message(f"{player.name} 到达星际金融空间站", CYAN)
        self._add_message("可以进行存款、取款、贷款、抵押资产等操作", WHITE)
        self.current_phase = GamePhase.WAITING
    
    def _handle_buy_property(self, player: Player, position: int) -> None:
        """
        处理购买地产
        :param player: 玩家
        :param position: 位置
        """
        property_data = self.board_manager.get_property_data(position)
        base_price = property_data.get("price", 0)
        name = property_data.get("name", "")
        
        # 应用天气的购买费用倍数
        cost_multiplier = self.weather_manager.get_property_cost_multiplier()
        price = int(base_price * cost_multiplier)
        
        # 显示价格调整信息
        if cost_multiplier != 1.0:
            multiplier_info = f"购买价格调整 ×{cost_multiplier}: ¥{base_price} → ¥{price}"
            if cost_multiplier > 1.0:
                self._add_message(multiplier_info, ORANGE)
            else:
                self._add_message(multiplier_info, GREEN)
        
        # 保存当前事件数据（供confirm_buy_property使用）
        self.current_event_data = {
            "player": player,
            "position": position,
            "property_data": property_data,
            "price": price,
            "base_price": base_price,
            "cost_multiplier": cost_multiplier,
        }
        
        if player.is_ai():
            # AI决策
            if self.ai_controller.decide_buy_property(player, position):
                # 传递调整后的价格给 buy_property 方法
                if player.buy_property(position, price):
                    self.board_manager.set_owner(position, player.player_id)
                    self._add_message(f"{player.name} 购买了 {name}，花费 ¥{price}", GREEN)
                else:
                    self._add_message(f"{player.name} 资金不足，无法购买 {name}", RED)
            else:
                self._add_message(f"{player.name} 决定不购买 {name}", ORANGE)
            self.current_phase = GamePhase.WAITING
        else:
            # 人类玩家，显示购买选项
            self.current_phase = GamePhase.BUYING
            self._add_message(f"{name} 售价 ¥{price}，是否购买？", YELLOW)
    
    def confirm_buy_property(self, buy: bool) -> None:
        """
        确认是否购买地产
        :param buy: 是否购买
        """
        if self.current_phase != GamePhase.BUYING:
            return
        
        player = self.current_event_data.get("player")
        position = self.current_event_data.get("position")
        property_data = self.current_event_data.get("property_data", {})
        
        if not player or position is None:
            return
        
        name = property_data.get("name", "")
        # 从 current_event_data 获取调整后的价格（包含天气影响）
        price = self.current_event_data.get("price", 0)
        
        if buy:
            # 传递调整后的价格给 buy_property 方法
            if player.buy_property(position, price):
                self.board_manager.set_owner(position, player.player_id)
                self._add_message(f"{player.name} 购买了 {name}，花费 ¥{price}", GREEN)
            else:
                self._add_message(f"资金不足，无法购买 {name}", RED)
        else:
            self._add_message(f"{player.name} 放弃购买 {name}", ORANGE)
        
        self.current_phase = GamePhase.WAITING
    
    def _handle_upgrade_opportunity(self, player: Player, position: int) -> None:
        """
        处理升级建筑的机会
        :param player: 玩家
        :param position: 位置
        """
        property_data = self.board_manager.get_property_data(position)
        district = property_data.get("district", "")
        building_level = self.board_manager.get_building_level(position)
        name = property_data.get("name", "")
        base_price = property_data.get("price", 0)
        
        # 检查是否已达最高等级
        if building_level >= 4:
            self._add_message(f"{name} 已达最高建筑等级", CYAN)
            self.current_phase = GamePhase.WAITING
            return
        
        # 计算升级费用
        next_level = building_level + 1
        base_upgrade_cost = int(base_price * BUILDING_COST_MULTIPLIER[next_level])
        
        # 应用天气的升级费用倍数
        cost_multiplier = self.weather_manager.get_property_cost_multiplier()
        upgrade_cost = int(base_upgrade_cost * cost_multiplier)
        
        # 显示价格调整信息
        if cost_multiplier != 1.0:
            multiplier_info = f"升级费用调整 ×{cost_multiplier}: ¥{base_upgrade_cost} → ¥{upgrade_cost}"
            if cost_multiplier > 1.0:
                self._add_message(multiplier_info, ORANGE)
            else:
                self._add_message(multiplier_info, GREEN)
        
        # 建筑等级名称
        building_names = ["", "小屋", "楼房", "大厦", "酒店"]
        next_building_name = building_names[next_level]
        
        # 检查是否是AI
        if player.is_ai():
            # AI决策
            if self.ai_controller.decide_upgrade_property(player, position):
                # 传递调整后的升级费用给 upgrade_property 方法
                if player.upgrade_property(position, upgrade_cost):
                    new_level = player.properties.get(position, 0)
                    self.board_manager.set_building_level(position, new_level)
                    self._add_message(f"{player.name} 在 {name} 建造了{next_building_name}，花费 ¥{upgrade_cost}", GREEN)
                else:
                    self._add_message(f"{player.name} 资金不足，无法升级 {name}", RED)
            else:
                self._add_message(f"{player.name} 决定暂不升级 {name}", ORANGE)
            self.current_phase = GamePhase.WAITING
        else:
            # 人类玩家，显示升级选项
            self.current_phase = GamePhase.UPGRADING
            # 更新事件数据用于UI显示
            self.current_event_data = {
                "player": player,
                "position": position,
                "property_data": property_data,
                "building_level": building_level,
                "upgrade_cost": upgrade_cost,
                "base_upgrade_cost": base_upgrade_cost,
                "next_building_name": next_building_name,
                "cost_multiplier": cost_multiplier,
            }
            self._add_message(f"{name} 可升级为{next_building_name}，费用 ¥{upgrade_cost}，是否升级？", YELLOW)
    
    def confirm_upgrade(self, upgrade: bool) -> None:
        """
        确认是否升级建筑
        :param upgrade: 是否升级
        """
        if self.current_phase != GamePhase.UPGRADING:
            return
        
        player = self.current_event_data.get("player")
        position = self.current_event_data.get("position")
        property_data = self.current_event_data.get("property_data", {})
        upgrade_cost = self.current_event_data.get("upgrade_cost", 0)
        next_building_name = self.current_event_data.get("next_building_name", "")
        
        if not player or position is None:
            return
        
        name = property_data.get("name", "")
        
        if upgrade:
            # 传递调整后的升级费用给 upgrade_property 方法
            if player.upgrade_property(position, upgrade_cost):
                new_level = player.properties.get(position, 0)
                self.board_manager.set_building_level(position, new_level)
                self._add_message(f"{player.name} 在 {name} 建造了{next_building_name}，花费 ¥{upgrade_cost}", GREEN)
            else:
                self._add_message(f"资金不足，无法升级 {name}", RED)
        else:
            self._add_message(f"{player.name} 放弃升级 {name}", ORANGE)
        
        self.current_phase = GamePhase.WAITING
    
    def _handle_pay_rent(self, player: Player, position: int, owner_id: int) -> None:
        """
        处理支付过路费
        :param player: 玩家（到访者）
        :param position: 位置
        :param owner_id: 所有者ID
        """
        # 找到所有者
        owner = None
        for p in self.players:
            if p.player_id == owner_id:
                owner = p
                break
        
        if not owner:
            self.current_phase = GamePhase.WAITING
            return
        
        # 计算基础过路费
        base_rent = self.board_manager.calculate_rent(position, player.player_id, self.players)
        
        # 应用天气和事件的过路费倍数
        rent_multiplier = self.event_manager.get_combined_rent_multiplier(self.weather_manager)
        rent = int(base_rent * rent_multiplier)
        
        # 显示倍数信息
        if rent_multiplier != 1.0:
            multiplier_info = f"过路费调整 ×{rent_multiplier}: ¥{base_rent} → ¥{rent}"
            if rent_multiplier > 1.0:
                self._add_message(multiplier_info, ORANGE)
            else:
                self._add_message(multiplier_info, GREEN)
        
        # 检查双倍收费卡
        if self.item_manager.check_double_rent(owner):
            rent *= 2
            self._add_message(f"双倍收费卡生效！过路费翻倍", YELLOW)
        
        # 检查护盾
        if player.has_shield:
            player.has_shield = False
            self._add_message(f"{player.name} 的护盾抵挡了过路费 ¥{rent}", CYAN)
            self.current_phase = GamePhase.WAITING
            return
        
        # 支付过路费
        if player.subtract_cash(rent):
            owner.add_cash(rent)
            player.total_rent_paid += rent
            owner.total_rent_collected += rent
            self._add_message(f"{player.name} 向 {owner.name} 支付过路费 ¥{rent}", RED)
            self.current_phase = GamePhase.WAITING
        else:
            # 资金不足，需要变卖资产
            self._handle_insufficient_funds(player, rent, "支付过路费")
    
    def _handle_chance_card(self, player: Player) -> None:
        """
        处理机会卡
        :param player: 玩家
        """
        card = self.card_manager.draw_chance_card()
        self.current_phase = GamePhase.CARD_DISPLAY
        
        self._add_message(f"{player.name} 抽取机会卡", BLUE)
    
    def _handle_fate_card(self, player: Player) -> None:
        """
        处理命运卡
        :param player: 玩家
        """
        # 检查节日事件，应用好事件概率
        good_chance = None
        if self.event_manager.is_festival():
            good_chance = self.event_manager.get_fate_card_good_chance()
            self._add_message(f"节日期间，命运卡更可能是好事件！", YELLOW)
        
        card = self.card_manager.draw_fate_card(good_chance)
        self.current_phase = GamePhase.CARD_DISPLAY
        
        self._add_message(f"{player.name} 抽取命运卡", RED)
    
    def _handle_random_event(self, player: Player) -> None:
        """
        处理随机事件
        :param player: 玩家
        """
        event = self.card_manager.draw_random_event()
        self.current_phase = GamePhase.CARD_DISPLAY
        
        self._add_message(f"{player.name} 触发随机事件", ORANGE)
    
    def _handle_tax(self, player: Player, property_data: Dict[str, Any]) -> None:
        """
        处理税务
        :param player: 玩家
        :param property_data: 地块数据
        """
        tax_type = property_data.get("tax_type", "income")
        tax_amount = property_data.get("tax_amount", 0)
        name = property_data.get("name", "税务")
        
        # 检查护盾
        if player.has_shield:
            player.has_shield = False
            self._add_message(f"{player.name} 的护盾抵挡了{name} ¥{tax_amount}", CYAN)
            self.current_phase = GamePhase.WAITING
            return
        
        # 支付税款
        success, message = self.bank_system.collect_tax(player, tax_amount, name)
        
        if success:
            self._add_message(f"{player.name} {message}", RED)
            self.current_phase = GamePhase.WAITING
        else:
            # 资金不足
            self._handle_insufficient_funds(player, tax_amount, name)
    
    def confirm_card(self) -> None:
        """确认卡牌并执行效果"""
        if not self.card_manager.is_showing_card or not self.card_manager.current_card:
            return
        
        card = self.card_manager.current_card
        player = self.players[self.current_player_idx]
        
        # 执行卡牌效果
        result, special = self.card_manager.execute_card_effect(
            card, player, self.players, self.board_manager
        )
        
        self._add_message(result, GREEN if "获得" in result or "成功" in result else 
                         (RED if "失去" in result or "无法" in result else WHITE))
        
        # 隐藏卡牌
        self.card_manager.hide_card()
        
        # 处理特殊指令
        if special == "teleported" or special == "moved":
            # 传送或移动后需要处理新位置
            self._handle_landing(player, player.position)
        elif special == "go_to_jail":
            # 进入监狱
            self.current_phase = GamePhase.WAITING
        elif special == "need_sell_assets":
            # 需要变卖资产
            # 这里简化处理，实际游戏中应该提示玩家
            self.current_phase = GamePhase.WAITING
        else:
            self.current_phase = GamePhase.WAITING
    
    # ==================== 资金不足处理 ====================
    
    def _handle_insufficient_funds(self, player: Player, required: int, reason: str) -> None:
        """
        处理资金不足
        :param player: 玩家
        :param required: 需要的金额
        :param reason: 原因
        """
        self._add_message(f"{player.name} 资金不足，需要 ¥{required} 来{reason}", RED)
        
        # 强制变卖资产
        success, raised, message = self.bank_system.force_sell_assets(
            player, required, self.board_manager
        )
        
        if message:
            self._add_message(message, ORANGE)
        
        # 检查是否足够
        if player.cash + player.bank_deposit >= required:
            # 重新尝试支付
            if player.cash < required:
                needed = required - player.cash
                player.withdraw_from_bank(needed)
            
            player.subtract_cash(required)
            self._add_message(f"{player.name} 通过变卖资产支付了 ¥{required}", ORANGE)
            self.current_phase = GamePhase.WAITING
        else:
            # 破产
            self._handle_bankruptcy(player)
    
    def _handle_bankruptcy(self, player: Player) -> None:
        """
        处理玩家破产
        :param player: 破产的玩家
        """
        player.declare_bankruptcy()
        self.current_phase = GamePhase.BANKRUPTCY
        
        self._add_message(f"{player.name} 宣告破产！", RED)
        
        # 收集存活玩家
        alive_players = [p for p in self.players if not p.is_bankrupt]
        
        # 分配破产玩家的资产给存活玩家
        if alive_players:
            # 分配自有地产
            for prop_id in list(player.properties.keys()):
                # 随机分配给存活玩家
                recipient = random.choice(alive_players)
                recipient.properties[prop_id] = player.properties[prop_id]
                self.board_manager.set_owner(prop_id, recipient.player_id)
                self._add_message(f"{recipient.name} 获得了 {BOARD_DATA[prop_id]['name']}", GREEN)
            
            # 分配抵押地产（银行回收后重新分配）
            for prop_id in list(player.mortgaged_properties.keys()):
                recipient = random.choice(alive_players)
                recipient.mortgaged_properties[prop_id] = player.mortgaged_properties[prop_id]
                self.board_manager.set_owner(prop_id, recipient.player_id)
                self.board_manager.set_mortgaged(prop_id, True)
        
        # 检查胜利条件
        self._check_victory()
    
    # ==================== 胜利条件 ====================
    
    def _check_victory(self) -> bool:
        """
        检查胜利条件
        :return: 是否有玩家获胜
        """
        alive_players = [p for p in self.players if not p.is_bankrupt]
        
        if len(alive_players) == 1:
            # 只剩一个玩家，游戏结束
            winner = alive_players[0]
            self.current_phase = GamePhase.VICTORY
            self.ui_manager.current_state = UIState.VICTORY
            
            self._add_message(f"游戏结束！{winner.name} 获胜！", GOLD)
            return True
        
        return False
    
    # ==================== AI决策处理 ====================
    
    def _handle_ai_jail_decision(self, player: Player) -> None:
        """
        处理AI在监狱中的决策
        :param player: AI玩家
        """
        # 简单AI的决策在AIController中
        # 这里简化处理，AI会自动尝试
        pass
    
    def process_ai_turn(self) -> None:
        """处理AI玩家的回合"""
        current_player = self.players[self.current_player_idx]
        
        if not current_player.is_ai() or current_player.is_bankrupt:
            return
        
        # AI决策逻辑
        # 简化版本，实际应该调用ai_controller.make_decision
        
        # 如果还没掷骰子
        if not current_player.has_rolled:
            # 延迟一下，让玩家看到AI的操作
            pygame.time.wait(500)
            self._roll_dice_action()
    
    # ==================== UI动作回调 ====================
    
    def _start_new_game(self) -> None:
        """开始新游戏 - 进入地图选择界面"""
        self.ui_manager.current_state = UIState.MAP_SELECT
        self.ui_manager.create_map_select_buttons()
        
        # 设置地图选择界面按钮回调
        for button in self.ui_manager.buttons["map_select"]:
            if button.text == "城市地图":
                button.callback = self._select_city_map
            elif button.text == "星际地图":
                button.callback = self._select_space_map
            elif button.text == "返回主菜单":
                button.callback = self._back_to_menu
    
    def _select_city_map(self) -> None:
        """选择城市地图 - 进入玩家选择界面"""
        self.map_type = MapType.CITY
        self._enter_player_select()
    
    def _select_space_map(self) -> None:
        """选择星际地图 - 进入玩家选择界面"""
        self.map_type = MapType.SPACE
        self._enter_player_select()
    
    def _enter_player_select(self) -> None:
        """进入玩家选择界面"""
        self.ui_manager.current_state = UIState.PLAYER_SELECT
        self.ui_manager.create_player_select_buttons()
        
        # 设置玩家选择界面按钮回调
        for button in self.ui_manager.buttons["player_select"]:
            if button.text == "开始游戏":
                button.callback = self._confirm_player_select
            elif button.text == "返回主菜单":
                button.callback = self._back_to_menu_from_player_select
    
    def _back_to_menu_from_player_select(self) -> None:
        """从玩家选择界面返回地图选择界面"""
        self.ui_manager.current_state = UIState.MAP_SELECT
        self.ui_manager.create_map_select_buttons()
        
        # 重新设置地图选择界面按钮回调
        for button in self.ui_manager.buttons["map_select"]:
            if button.text == "城市地图":
                button.callback = self._select_city_map
            elif button.text == "星际地图":
                button.callback = self._select_space_map
            elif button.text == "返回主菜单":
                button.callback = self._back_to_menu
    
    def _confirm_player_select(self) -> None:
        """确认玩家选择并开始游戏"""
        if not hasattr(self.ui_manager, 'player_configs') or not self.ui_manager.player_configs:
            self._add_message("请先选择玩家人数！", RED)
            return
        
        configs = self.ui_manager.player_configs
        num_players = len(configs)
        
        # 创建玩家类型列表
        player_types = []
        for config in configs:
            if config.get("is_ai", False):
                difficulty = config.get("ai_difficulty", "hard")
                if difficulty == "hard":
                    player_types.append(PlayerType.AI_HARD)
                else:
                    player_types.append(PlayerType.AI_EASY)
            else:
                player_types.append(PlayerType.HUMAN)
        
        # 开始游戏
        self.start_game(num_players=num_players, player_types=player_types)
    
    def _back_to_menu(self) -> None:
        """返回主菜单"""
        self.ui_manager.current_state = UIState.MAIN_MENU
    
    # ==================== 交易系统 ====================
    
    def _start_trade_action(self) -> None:
        """开始交易动作"""
        current_player = self.players[self.current_player_idx]
        
        # 检查是否是AI玩家
        if current_player.is_ai():
            self._add_message("AI玩家不能手动发起交易", RED)
            return
        
        # 检查是否有其他玩家
        other_players = [p for p in self.players if p.player_id != current_player.player_id and not p.is_bankrupt]
        if not other_players:
            self._add_message("没有可交易的玩家", ORANGE)
            return
        
        # 初始化交易UI
        self.current_phase = GamePhase.TRADE_INITIATING
        self.ui_manager.init_trade_ui(self.players, self.current_player_idx)
        self._add_message("请选择交易对象", CYAN)
    
    def _handle_trade_click(self, mouse_pos: Tuple[int, int]) -> None:
        """
        处理交易界面的点击
        :param mouse_pos: 鼠标位置
        """
        result = self.ui_manager.handle_trade_click(mouse_pos)
        
        if result == "cancel":
            self._cancel_trade()
        elif result == "send_offer":
            self._send_trade_offer()
        elif result == "accept":
            self._accept_incoming_trade()
        elif result == "reject":
            self._reject_incoming_trade()
        elif result == "counter":
            self._start_counter_offer()
    
    def _send_trade_offer(self) -> None:
        """发送交易报价"""
        # 从UI获取选中的物品
        offer_props = self.ui_manager.selected_offer_props
        offer_gold = self.ui_manager.selected_offer_gold
        request_props = self.ui_manager.selected_request_props
        request_gold = self.ui_manager.selected_request_gold
        
        # 检查是否有实际交易内容
        has_offer = len(offer_props) > 0 or offer_gold > 0
        has_request = len(request_props) > 0 or request_gold > 0
        
        if not has_offer and not has_request:
            self._add_message("请选择交易内容", ORANGE)
            return
        
        # 创建交易报价
        current_player = self.players[self.current_player_idx]
        target_player = self.players[self.ui_manager.trade_target_idx]
        
        trade = TradeOffer(current_player.player_id, target_player.player_id)
        trade.offer_properties = offer_props.copy()
        trade.offer_gold = offer_gold
        trade.request_properties = request_props.copy()
        trade.request_gold = request_gold
        
        # 验证交易
        valid, message = trade.is_valid(current_player, target_player)
        if not valid:
            self._add_message(message, RED)
            return
        
        # 如果目标是AI，立即评估
        if target_player.is_ai():
            self._add_message(f"向 {target_player.name} 发送交易报价...", CYAN)
            
            # AI评估交易
            pygame.time.wait(500)  # 模拟思考时间
            
            accept, reason = self.trade_manager.ai_evaluate_trade(
                target_player, trade, self.players
            )
            
            if accept:
                # 执行交易
                success, message = trade.execute(current_player, target_player)
                if success:
                    # 更新棋盘管理器的所有者信息
                    for prop_id in trade.offer_properties:
                        self.board_manager.set_owner(prop_id, target_player.player_id)
                    for prop_id in trade.request_properties:
                        self.board_manager.set_owner(prop_id, current_player.player_id)
                    
                    self._add_message(f"交易成功！{trade.get_description()}", GREEN)
                else:
                    self._add_message(f"交易失败: {message}", RED)
            else:
                self._add_message(f"{target_player.name} 拒绝了交易: {reason}", ORANGE)
        else:
            # 人类玩家，添加到待处理交易队列
            self.trade_manager.add_pending_trade(trade)
            self._add_message(f"交易报价已发送给 {target_player.name}，等待对方回应。", CYAN)
            self._add_message(f"你可以继续你的回合。", CYAN)
        
        # 清除活跃交易，回到正常游戏阶段
        self.current_phase = GamePhase.WAITING
        self.trade_manager.active_trade = None
        self.ui_manager.trade_offer = None
    
    def _cancel_trade(self) -> None:
        """取消交易"""
        self.current_phase = GamePhase.WAITING
        self.trade_manager.active_trade = None
        self._add_message("交易已取消", ORANGE)
    
    def _accept_incoming_trade(self) -> None:
        """接受收到的交易报价"""
        if not self.trade_manager.has_active_trade():
            return
        
        trade = self.trade_manager.get_active_trade()
        initiator = self.players[trade.initiator_id]
        target = self.players[trade.target_id]
        
        # 从待处理队列中移除
        self.trade_manager.remove_pending_trade(target.player_id, trade)
        
        success, message = trade.execute(initiator, target)
        
        if success:
            # 更新棋盘管理器的所有者信息
            for prop_id in trade.offer_properties:
                self.board_manager.set_owner(prop_id, target.player_id)
            for prop_id in trade.request_properties:
                self.board_manager.set_owner(prop_id, initiator.player_id)
            
            self._add_message(f"交易成功！{trade.get_description()}", GREEN)
        else:
            self._add_message(f"交易失败: {message}", RED)
        
        self.current_phase = GamePhase.WAITING
        self.trade_manager.active_trade = None
        self.ui_manager.trade_offer = None
        
        # 检查是否还有其他待处理交易
        remaining = self.trade_manager.get_pending_trades(self.current_player_idx)
        if remaining:
            # 还有其他交易，继续处理下一个
            next_trade = remaining[0]
            self.trade_manager.active_trade = next_trade
            self.ui_manager.trade_offer = next_trade
            self.current_phase = GamePhase.TRADE_INCOMING
            self._add_message(f"你还有待处理的交易报价！", ORANGE)
        else:
            # 没有更多交易，继续回合
            self._start_turn()
    
    def _reject_incoming_trade(self) -> None:
        """拒绝收到的交易报价"""
        trade = self.trade_manager.get_active_trade()
        if trade:
            initiator = self.players[trade.initiator_id]
            self._add_message(f"拒绝了 {initiator.name} 的交易报价", ORANGE)
            
            # 从待处理队列中移除
            current_player = self.players[self.current_player_idx]
            self.trade_manager.remove_pending_trade(current_player.player_id, trade)
        
        self.current_phase = GamePhase.WAITING
        self.trade_manager.active_trade = None
        self.ui_manager.trade_offer = None
        
        # 检查是否还有其他待处理交易
        remaining = self.trade_manager.get_pending_trades(self.current_player_idx)
        if remaining:
            # 还有其他交易，继续处理下一个
            next_trade = remaining[0]
            self.trade_manager.active_trade = next_trade
            self.ui_manager.trade_offer = next_trade
            self.current_phase = GamePhase.TRADE_INCOMING
            self._add_message(f"你还有待处理的交易报价！", ORANGE)
        else:
            # 没有更多交易，继续回合
            self._start_turn()
    
    def _start_counter_offer(self) -> None:
        """开始还价"""
        # 简化：取消当前交易，让玩家重新发起
        self._add_message("还价功能暂未实现，交易已取消", ORANGE)
        self.current_phase = GamePhase.WAITING
        self.trade_manager.active_trade = None
    
    def _check_ai_trade_initiation(self) -> None:
        """检查AI是否想要发起交易"""
        current_player = self.players[self.current_player_idx]
        
        if not current_player.is_ai() or current_player.is_bankrupt:
            return
        
        # 检查AI是否想要交易
        wants_trade, target_idx = self.trade_manager.ai_wants_to_trade(
            current_player, self.players, self.turn_number
        )
        
        if wants_trade and target_idx >= 0:
            target_player = self.players[target_idx]
            
            # 生成交易报价
            trade = self.trade_manager.generate_ai_trade_offer(current_player, target_player)
            
            if trade:
                # 验证交易
                valid, message = trade.is_valid(current_player, target_player)
                if valid:
                    # 如果目标是人类玩家，显示交易界面
                    if not target_player.is_ai():
                        self.trade_manager.active_trade = trade
                        self.current_phase = GamePhase.TRADE_INCOMING
                        
                        # 初始化交易UI显示
                        self.ui_manager.init_trade_ui(self.players, target_idx)
                        self.ui_manager.trade_phase = "incoming_trade"
                        self.ui_manager.trade_initiator_idx = current_player.player_id
                        self.ui_manager.trade_offer = trade
                        
                        self._add_message(f"{current_player.name} 向你发起交易！", ORANGE)
                    else:
                        # AI与AI之间的交易，直接评估
                        accept, reason = self.trade_manager.ai_evaluate_trade(
                            target_player, trade, self.players
                        )
                        
                        if accept:
                            success, message = trade.execute(current_player, target_player)
                            if success:
                                self._add_message(f"AI交易成功: {trade.get_description()}", GREEN)
    
    def _load_game(self) -> None:
        """读取存档"""
        if self.load_game():
            self._add_message("读取存档成功！", GREEN)
        else:
            self._add_message("没有找到存档", RED)
    
    def _quit_game(self) -> None:
        """退出游戏"""
        pygame.quit()
        exit()
    
    def _end_turn_action(self) -> None:
        """结束回合动作"""
        current_player = self.players[self.current_player_idx]
        
        if not current_player.has_rolled:
            self._add_message("请先掷骰子！", RED)
            return
        
        if self.current_phase == GamePhase.CARD_DISPLAY:
            self._add_message("请先确认卡牌！", RED)
            return
        
        if self.current_phase == GamePhase.BUYING:
            # 不购买，直接结束
            self.confirm_buy_property(False)
        
        self._end_turn()
    
    def _deposit_action(self) -> None:
        """存款动作"""
        current_player = self.players[self.current_player_idx]
        
        if current_player.cash <= 0:
            self._add_message("没有现金可存", RED)
            return
        
        # 简化：存一半现金
        deposit_amount = current_player.cash // 2
        if deposit_amount > 0:
            success, message = self.bank_system.deposit(current_player, deposit_amount)
            self._add_message(f"{current_player.name}: {message}", 
                             GREEN if success else RED)
    
    def _withdraw_action(self) -> None:
        """取款动作"""
        current_player = self.players[self.current_player_idx]
        
        if current_player.bank_deposit <= 0:
            self._add_message("没有存款可取", RED)
            return
        
        # 简化：取一半存款
        withdraw_amount = current_player.bank_deposit // 2
        if withdraw_amount > 0:
            success, message = self.bank_system.withdraw(current_player, withdraw_amount)
            self._add_message(f"{current_player.name}: {message}", 
                             GREEN if success else RED)
    
    def _show_items_action(self) -> None:
        """显示道具背包动作"""
        current_player = self.players[self.current_player_idx]
        
        items_info = []
        for item_type, count in current_player.items.items():
            if count > 0:
                items_info.append(f"{ITEM_NAMES[item_type]} x{count}")
        
        if items_info:
            self._add_message(f"道具背包: {', '.join(items_info)}", PURPLE)
        else:
            self._add_message("道具背包为空", GRAY)
    
    def _open_stock_market_action(self) -> None:
        """打开股市界面"""
        if not self.game_started:
            self._add_message("游戏未开始", RED)
            return
        
        current_player = self.players[self.current_player_idx]
        
        if current_player.is_bankrupt:
            self._add_message("破产玩家无法访问股市", RED)
            return
        
        self.ui_manager.init_stock_market_ui(current_player, self.stock_market)
        self.ui_manager.current_state = UIState.STOCK_MARKET
        self._add_message(f"{current_player.name} 进入股市", CYAN)
    
    def _close_stock_market(self) -> None:
        """关闭股市界面"""
        self.ui_manager.current_state = UIState.GAMEPLAY
        self._add_message("退出股市", CYAN)
    
    def _handle_stock_market_click(self, mouse_pos: Tuple[int, int]) -> None:
        """
        处理股市界面的点击
        :param mouse_pos: 鼠标位置
        """
        result = self.ui_manager.handle_stock_market_click(mouse_pos)
        
        if result is None:
            return
        
        action = result.get("action")
        
        if action == "close":
            self._close_stock_market()
            return
        
        if action in ["toggle_view", "select", "start_buy", "start_sell", "adjust_quantity", "cancel_trade"]:
            return
        
        if action == "confirm_trade":
            mode = result.get("mode")
            stock_id = result.get("stock_id")
            quantity = result.get("quantity", 1)
            player = self.players[self.current_player_idx]
            
            if mode == "buy":
                success, message, cost = self.stock_market.buy_stock(player, stock_id, quantity)
                self._add_message(message, GREEN if success else RED)
                
                if success:
                    self.ui_manager.init_stock_market_ui(player, self.stock_market)
            
            elif mode == "sell":
                success, message, income = self.stock_market.sell_stock(player, stock_id, quantity)
                self._add_message(message, GREEN if success else RED)
                
                if success:
                    self.ui_manager.init_stock_market_ui(player, self.stock_market)
    
    def _save_game_action(self) -> None:
        """保存游戏动作"""
        if self.save_game():
            self._add_message("游戏已保存", GREEN)
        else:
            self._add_message("保存失败", RED)
    
    def _pause_action(self) -> None:
        """暂停动作"""
        self.game_paused = True
        self.ui_manager.current_state = UIState.PAUSE
    
    def _resume_action(self) -> None:
        """继续游戏动作"""
        self.game_paused = False
        self.ui_manager.current_state = UIState.GAMEPLAY
    
    def _return_to_menu_action(self) -> None:
        """返回主菜单动作"""
        self.game_started = False
        self.game_paused = False
        self.ui_manager.current_state = UIState.MAIN_MENU
    
    # ==================== 按钮状态更新 ====================
    
    def _update_button_states(self) -> None:
        """更新按钮状态"""
        if not self.game_started:
            return
        
        current_player = self.players[self.current_player_idx]
        
        # 掷骰子按钮
        can_roll = (not current_player.has_rolled and 
                   self.current_phase in [GamePhase.ROLL_DICE, GamePhase.WAITING] and
                   not current_player.is_bankrupt)
        self.ui_manager.set_button_enabled("gameplay", "掷骰子", can_roll)
        
        # 结束回合按钮
        can_end = (current_player.has_rolled and 
                  self.current_phase in [GamePhase.WAITING])
        self.ui_manager.set_button_enabled("gameplay", "结束回合", can_end)
    
    # ==================== 消息系统 ====================
    
    def _add_message(self, text: str, color: Tuple[int, int, int] = WHITE) -> None:
        """
        添加消息
        :param text: 消息文本
        :param color: 颜色
        """
        self.ui_manager.show_message(text, color, 3000)
        print(f"[游戏消息] {text}")
    
    # ==================== 事件处理 ====================
    
    def handle_event(self, event: pygame.event.Event) -> bool:
        """
        处理游戏事件
        :param event: Pygame事件
        :return: 是否处理了事件
        """
        # 股市界面事件处理
        if self.ui_manager.current_state == UIState.STOCK_MARKET:
            if event.type == pygame.MOUSEBUTTONDOWN:
                self._handle_stock_market_click(event.pos)
                return True
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self._close_stock_market()
                    return True
            return False
        
        # UI事件处理
        if self.ui_manager.handle_event(event):
            return True
        
        # 点击卡牌确认
        if event.type == pygame.MOUSEBUTTONDOWN:
            # 购买面板点击
            if self.current_phase == GamePhase.BUYING:
                click_result = self.ui_manager.check_buy_button_click(event.pos)
                if click_result == "buy":
                    self.confirm_buy_property(True)
                    return True
                elif click_result == "no_buy":
                    self.confirm_buy_property(False)
                    return True
            
            if self.current_phase == GamePhase.UPGRADING:
                click_result = self.ui_manager.check_upgrade_button_click(event.pos)
                if click_result == "upgrade":
                    self.confirm_upgrade(True)
                    return True
                elif click_result == "no_upgrade":
                    self.confirm_upgrade(False)
                    return True
            
            if self.current_phase == GamePhase.CARD_DISPLAY:
                if self.card_manager.is_card_clicked(
                    event.pos, self.screen_width, self.screen_height
                ):
                    self.confirm_card()
                    return True
            
            # 交易界面点击
            if self.current_phase in [GamePhase.TRADE_INITIATING, 
                                       GamePhase.TRADE_WAITING, 
                                       GamePhase.TRADE_INCOMING]:
                self._handle_trade_click(event.pos)
                return True
            
            if self.current_phase == GamePhase.VICTORY:
                # 胜利界面点击任意位置返回主菜单
                self._return_to_menu_action()
                return True
        
        # 空格键快捷操作
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if self.current_phase == GamePhase.CARD_DISPLAY:
                    self.confirm_card()
                    return True
                elif self.current_phase == GamePhase.BUYING:
                    # 空格放弃购买
                    self.confirm_buy_property(False)
                    return True
                elif self.current_phase == GamePhase.UPGRADING:
                    # 空格放弃升级
                    self.confirm_upgrade(False)
                    return True
            
            # Y/N 购买/升级决策
            if self.current_phase == GamePhase.BUYING:
                if event.key == pygame.K_y:
                    self.confirm_buy_property(True)
                    return True
                elif event.key == pygame.K_n:
                    self.confirm_buy_property(False)
                    return True
            
            if self.current_phase == GamePhase.UPGRADING:
                if event.key == pygame.K_y:
                    self.confirm_upgrade(True)
                    return True
                elif event.key == pygame.K_n:
                    self.confirm_upgrade(False)
                    return True
        
        return False
    
    # ==================== 更新 ====================
    
    def update(self) -> None:
        """更新游戏状态"""
        if not self.game_started or self.game_paused:
            return
        
        # 更新动画
        self.ui_manager.update_animations()
        
        # 更新骰子动画
        current_time = pygame.time.get_ticks()
        self.dice_manager.update_animation(current_time)
        
        # 处理AI回合
        current_player = self.players[self.current_player_idx]
        if current_player.is_ai() and not current_player.is_bankrupt:
            self.process_ai_turn()
        
        # 检查AI是否想要发起交易（当阶段为WAITING时）
        if self.current_phase == GamePhase.WAITING:
            self._check_ai_trade_initiation()
        
        # 更新按钮状态
        self._update_button_states()
    
    # ==================== 渲染 ====================
    
    def render(self, surface: pygame.Surface) -> None:
        """
        渲染游戏界面
        :param surface: 绘制目标表面
        """
        if self.ui_manager.current_state == UIState.MAIN_MENU:
            self.ui_manager.draw_main_menu(surface)
        
        elif self.ui_manager.current_state == UIState.MAP_SELECT:
            self.ui_manager.draw_map_select(surface)
        
        elif self.ui_manager.current_state == UIState.PLAYER_SELECT:
            self.ui_manager.draw_player_select(surface)
        
        elif self.ui_manager.current_state == UIState.STOCK_MARKET:
            self.ui_manager.draw_stock_market(surface)
        
        elif self.ui_manager.current_state == UIState.GAMEPLAY:
            # 准备购买数据（如果在购买阶段）
            buy_property_data = None
            upgrade_property_data = None
            
            if self.current_phase == GamePhase.BUYING and self.current_event_data:
                player = self.current_event_data.get("player")
                property_data = self.current_event_data.get("property_data", {})
                
                if player and property_data:
                    buy_property_data = {
                        "name": property_data.get("name", "未知"),
                        "price": property_data.get("price", 0),
                        "district": property_data.get("district", ""),
                        "player_cash": player.cash,
                        "player_bank": player.bank_deposit,
                    }
            elif self.current_phase == GamePhase.UPGRADING and self.current_event_data:
                player = self.current_event_data.get("player")
                property_data = self.current_event_data.get("property_data", {})
                building_level = self.current_event_data.get("building_level", 0)
                upgrade_cost = self.current_event_data.get("upgrade_cost", 0)
                next_building_name = self.current_event_data.get("next_building_name", "")
                
                if player and property_data:
                    upgrade_property_data = {
                        "name": property_data.get("name", "未知"),
                        "district": property_data.get("district", ""),
                        "current_level": building_level,
                        "upgrade_cost": upgrade_cost,
                        "next_building_name": next_building_name,
                        "player_cash": player.cash,
                        "player_bank": player.bank_deposit,
                    }
            
            self.ui_manager.draw_gameplay(
                surface, self.players, self.board_manager,
                self.dice_manager, self.card_manager,
                self.current_player_idx, self.turn_number,
                self.weather_manager, self.event_manager,
                buy_property_data, upgrade_property_data
            )
            
            # 绘制交易界面（如果在交易阶段）
            if self.current_phase in [GamePhase.TRADE_INITIATING, 
                                       GamePhase.TRADE_WAITING, 
                                       GamePhase.TRADE_INCOMING]:
                self.ui_manager.draw_trade_interface(surface)
        
        elif self.ui_manager.current_state == UIState.PAUSE:
            # 先绘制游戏背景
            self.ui_manager.draw_gameplay(
                surface, self.players, self.board_manager,
                self.dice_manager, self.card_manager,
                self.current_player_idx, self.turn_number,
                self.weather_manager, self.event_manager,
                None
            )
            # 再绘制暂停界面
            self.ui_manager.draw_pause(surface)
        
        elif self.ui_manager.current_state == UIState.VICTORY:
            # 找到获胜者
            winner = None
            for player in self.players:
                if not player.is_bankrupt:
                    winner = player
                    break
            
            if winner:
                self.ui_manager.draw_victory(surface, winner, self.players, self.turn_number)
    
    # ==================== 存档系统 ====================
    
    def save_game(self) -> bool:
        """
        保存游戏
        :return: 是否成功
        """
        try:
            save_data = {
                "game_started": self.game_started,
                "turn_number": self.turn_number,
                "current_player_idx": self.current_player_idx,
                "num_players": self.num_players,
                "players": [p.to_dict() for p in self.players],
                "board_manager": self.board_manager.to_dict(),
                "dice_manager": self.dice_manager.to_dict(),
                "card_manager": self.card_manager.to_dict(),
                "bank_system": self.bank_system.to_dict(),
                "item_manager": self.item_manager.to_dict(),
                "weather_manager": self.weather_manager.to_dict(),
                "event_manager": self.event_manager.to_dict(),
                "stock_market": self.stock_market.to_dict(),
            }
            
            save_path = os.path.join(self.save_dir, SAVE_FILE_NAME)
            with open(save_path, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, indent=2, ensure_ascii=False)
            
            return True
        
        except Exception as e:
            print(f"保存失败: {e}")
            return False
    
    def load_game(self) -> bool:
        """
        读取存档
        :return: 是否成功
        """
        try:
            save_path = os.path.join(self.save_dir, SAVE_FILE_NAME)
            
            if not os.path.exists(save_path):
                return False
            
            with open(save_path, 'r', encoding='utf-8') as f:
                save_data = json.load(f)
            
            # 恢复玩家
            self.players = []
            for player_data in save_data["players"]:
                player = Player.from_dict(player_data)
                self.players.append(player)
            
            # 恢复游戏状态
            self.game_started = save_data.get("game_started", False)
            self.turn_number = save_data.get("turn_number", 1)
            self.current_player_idx = save_data.get("current_player_idx", 0)
            self.num_players = save_data.get("num_players", 2)
            
            # 恢复管理器
            self.board_manager = BoardManager()
            self.board_manager.from_dict(save_data.get("board_manager", {}))
            
            self.dice_manager = DiceManager()
            self.dice_manager.from_dict(save_data.get("dice_manager", {}))
            
            self.card_manager = CardManager()
            self.card_manager.from_dict(save_data.get("card_manager", {}))
            
            self.bank_system = BankSystem()
            self.bank_system.from_dict(save_data.get("bank_system", {}))
            
            self.item_manager = ItemManager()
            self.item_manager.from_dict(save_data.get("item_manager", {}))
            
            self.weather_manager = WeatherManager()
            self.weather_manager.from_dict(save_data.get("weather_manager", {}))
            
            self.event_manager = EventManager()
            self.event_manager.from_dict(save_data.get("event_manager", {}))
            
            self.stock_market = StockMarket()
            self.stock_market.from_dict(save_data.get("stock_market", {}))
            
            # 重新初始化AI控制器
            self.ai_controller = AIController(
                self.board_manager,
                self.bank_system,
                self.item_manager
            )
            
            # 设置UI状态
            self.ui_manager.current_state = UIState.GAMEPLAY
            self.current_phase = GamePhase.WAITING
            
            return True
        
        except Exception as e:
            print(f"读取存档失败: {e}")
            return False
