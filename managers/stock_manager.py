import random
from typing import Dict, Any, Optional, List, Tuple
from enum import Enum

from config.constants import (
    STOCKS_CONFIG,
    STOCK_MIN_PRICE_RATIO,
    STOCK_MAX_PRICE_RATIO,
    STOCK_UP_CHANCE,
    STOCK_DOWN_CHANCE,
    STOCK_FLAT_CHANCE,
    STOCK_CHANGE_MIN,
    STOCK_CHANGE_MAX,
    STOCK_CRASH_RATIO,
    STOCK_SURGE_RATIO,
    STOCK_SECTOR_COLORS,
    STOCK_RISK_COLORS,
    StockSector,
)


class StockTrend(Enum):
    """股票趋势"""
    UP = "up"
    DOWN = "down"
    FLAT = "flat"


class StockMarket:
    """
    股票市场管理器：管理所有股票的价格、交易和事件
    支持：股票价格波动、买卖交易、特殊事件（崩盘/利好）
    """
    
    def __init__(self):
        """初始化股票市场"""
        self.stocks: Dict[str, Dict[str, Any]] = {}
        self.price_history: Dict[str, List[Dict[str, Any]]] = {}
        self._initialize_stocks()
        
        self.active_event: Optional[str] = None
        self.event_duration: int = 0
        self.event_remaining_turns: int = 0
        
        self.trade_log: List[Dict[str, Any]] = []
    
    def _initialize_stocks(self) -> None:
        """初始化所有股票"""
        for stock_config in STOCKS_CONFIG:
            stock_id = stock_config["id"]
            self.stocks[stock_id] = {
                "id": stock_id,
                "name": stock_config["name"],
                "sector": stock_config["sector"],
                "base_price": stock_config["base_price"],
                "current_price": stock_config["base_price"],
                "previous_price": stock_config["base_price"],
                "volatility": stock_config["volatility"],
                "risk_level": stock_config["risk_level"],
                "description": stock_config["description"],
                "icon": stock_config["icon"],
                "trend": StockTrend.FLAT,
                "change_percent": 0.0,
                "turns_since_start": 0,
                "all_time_high": stock_config["base_price"],
                "all_time_low": stock_config["base_price"],
            }
            
            self.price_history[stock_id] = [
                {
                    "turn": 0,
                    "price": stock_config["base_price"],
                    "trend": StockTrend.FLAT.value,
                }
            ]
    
    def get_all_stocks(self) -> List[Dict[str, Any]]:
        """
        获取所有股票信息
        :return: 股票信息列表
        """
        return list(self.stocks.values())
    
    def get_stock(self, stock_id: str) -> Optional[Dict[str, Any]]:
        """
        获取指定股票信息
        :param stock_id: 股票ID
        :return: 股票信息或None
        """
        return self.stocks.get(stock_id)
    
    def get_current_price(self, stock_id: str) -> Optional[int]:
        """
        获取股票当前价格
        :param stock_id: 股票ID
        :return: 当前价格或None
        """
        stock = self.stocks.get(stock_id)
        return stock["current_price"] if stock else None
    
    def _calculate_price_change(self, stock: Dict[str, Any]) -> Tuple[StockTrend, float]:
        """
        计算股票价格变化
        :param stock: 股票数据
        :return: (趋势, 变化百分比)
        """
        rand = random.random()
        volatility = stock["volatility"]
        
        if rand < STOCK_UP_CHANCE:
            trend = StockTrend.UP
            base_change = volatility * random.uniform(STOCK_CHANGE_MIN, STOCK_CHANGE_MAX)
        elif rand < STOCK_UP_CHANCE + STOCK_DOWN_CHANCE:
            trend = StockTrend.DOWN
            base_change = volatility * random.uniform(STOCK_CHANGE_MIN, STOCK_CHANGE_MAX)
        else:
            trend = StockTrend.FLAT
            base_change = 0.0
        
        return trend, base_change
    
    def _apply_price_boundaries(self, stock: Dict[str, Any], new_price: int) -> int:
        """
        应用价格边界限制
        :param stock: 股票数据
        :param new_price: 新价格
        :return: 限制后的价格
        """
        base_price = stock["base_price"]
        min_price = int(base_price * STOCK_MIN_PRICE_RATIO)
        max_price = int(base_price * STOCK_MAX_PRICE_RATIO)
        
        return max(min_price, min(max_price, new_price))
    
    def update_stock_prices(self, turn_number: int, 
                            is_bad_event: bool = False,
                            is_festival: bool = False) -> Dict[str, Dict[str, Any]]:
        """
        更新所有股票价格（每回合结束时调用）
        :param turn_number: 当前回合数
        :param is_bad_event: 是否是坏事件（会导致崩盘）
        :param is_festival: 是否是节日（会导致利好）
        :return: 价格变化摘要
        """
        changes: Dict[str, Dict[str, Any]] = {}
        
        for stock_id, stock in self.stocks.items():
            stock["previous_price"] = stock["current_price"]
            stock["turns_since_start"] += 1
            
            if is_bad_event:
                if stock["risk_level"] in ["high", "medium"]:
                    crash_amount = int(stock["current_price"] * STOCK_CRASH_RATIO)
                    new_price = stock["current_price"] - crash_amount
                    trend = StockTrend.DOWN
                    change_percent = -STOCK_CRASH_RATIO
                else:
                    trend, change_percent = self._calculate_price_change(stock)
                    price_change = int(stock["current_price"] * change_percent)
                    if trend == StockTrend.UP:
                        new_price = stock["current_price"] + price_change
                    elif trend == StockTrend.DOWN:
                        new_price = stock["current_price"] - price_change
                    else:
                        new_price = stock["current_price"]
                        
            elif is_festival:
                if stock["risk_level"] in ["low", "medium"]:
                    surge_amount = int(stock["current_price"] * STOCK_SURGE_RATIO)
                    new_price = stock["current_price"] + surge_amount
                    trend = StockTrend.UP
                    change_percent = STOCK_SURGE_RATIO
                else:
                    trend, change_percent = self._calculate_price_change(stock)
                    price_change = int(stock["current_price"] * change_percent)
                    if trend == StockTrend.UP:
                        new_price = stock["current_price"] + price_change
                    elif trend == StockTrend.DOWN:
                        new_price = stock["current_price"] - price_change
                    else:
                        new_price = stock["current_price"]
            else:
                trend, change_percent = self._calculate_price_change(stock)
                price_change = int(stock["current_price"] * change_percent)
                
                if trend == StockTrend.UP:
                    new_price = stock["current_price"] + price_change
                elif trend == StockTrend.DOWN:
                    new_price = stock["current_price"] - price_change
                else:
                    new_price = stock["current_price"]
            
            new_price = self._apply_price_boundaries(stock, new_price)
            
            actual_change = new_price - stock["current_price"]
            if stock["current_price"] > 0:
                actual_change_percent = actual_change / stock["current_price"]
            else:
                actual_change_percent = 0
            
            stock["current_price"] = new_price
            stock["trend"] = trend
            stock["change_percent"] = actual_change_percent
            
            if new_price > stock["all_time_high"]:
                stock["all_time_high"] = new_price
            if new_price < stock["all_time_low"]:
                stock["all_time_low"] = new_price
            
            self.price_history[stock_id].append({
                "turn": turn_number,
                "price": new_price,
                "trend": trend.value,
                "change_percent": actual_change_percent,
            })
            
            changes[stock_id] = {
                "name": stock["name"],
                "previous_price": stock["previous_price"],
                "current_price": new_price,
                "change": actual_change,
                "change_percent": actual_change_percent,
                "trend": trend.value,
            }
        
        return changes
    
    def buy_stock(self, player, stock_id: str, quantity: int) -> Tuple[bool, str, int]:
        """
        购买股票
        :param player: 玩家对象
        :param stock_id: 股票ID
        :param quantity: 购买数量
        :return: (是否成功, 消息, 实际花费)
        """
        stock = self.stocks.get(stock_id)
        if not stock:
            return (False, "股票不存在", 0)
        
        if quantity <= 0:
            return (False, "购买数量必须大于0", 0)
        
        price_per_share = stock["current_price"]
        total_cost = price_per_share * quantity
        
        if not hasattr(player, 'stocks'):
            player.stocks = {}
        
        if not hasattr(player, 'bank_deposit'):
            player.bank_deposit = 0
        
        total_money = player.cash + player.bank_deposit
        if total_money < total_cost:
            return (False, f"资金不足，需要 ¥{total_cost}，当前总资金 ¥{total_money}", 0)
        
        from_cash = min(player.cash, total_cost)
        from_deposit = total_cost - from_cash
        
        player.cash -= from_cash
        if from_deposit > 0:
            player.bank_deposit -= from_deposit
        
        payment_desc = f"现金¥{from_cash}"
        if from_deposit > 0:
            payment_desc += f" + 存款¥{from_deposit}"
        
        if stock_id not in player.stocks:
            player.stocks[stock_id] = {
                "quantity": 0,
                "avg_cost_price": 0,
            }
        
        current_holding = player.stocks[stock_id]
        old_quantity = current_holding["quantity"]
        old_cost = current_holding["avg_cost_price"] * old_quantity
        
        new_quantity = old_quantity + quantity
        new_cost = old_cost + total_cost
        new_avg_cost = int(new_cost / new_quantity) if new_quantity > 0 else 0
        
        current_holding["quantity"] = new_quantity
        current_holding["avg_cost_price"] = new_avg_cost
        
        self.trade_log.append({
            "turn": 0,
            "player_id": player.player_id,
            "player_name": player.name,
            "type": "buy",
            "stock_id": stock_id,
            "stock_name": stock["name"],
            "quantity": quantity,
            "price_per_share": price_per_share,
            "total_cost": total_cost,
        })
        
        return (True, f"成功购买 {stock['name']} x{quantity}，花费 ¥{total_cost}（{payment_desc}）", total_cost)
    
    def sell_stock(self, player, stock_id: str, quantity: int) -> Tuple[bool, str, int]:
        """
        卖出股票
        :param player: 玩家对象
        :param stock_id: 股票ID
        :param quantity: 卖出数量
        :return: (是否成功, 消息, 实际收入)
        """
        stock = self.stocks.get(stock_id)
        if not stock:
            return (False, "股票不存在", 0)
        
        if quantity <= 0:
            return (False, "卖出数量必须大于0", 0)
        
        if not hasattr(player, 'stocks'):
            player.stocks = {}
        
        if stock_id not in player.stocks:
            return (False, "你没有持有该股票", 0)
        
        holding = player.stocks[stock_id]
        if holding["quantity"] < quantity:
            return (False, f"持仓不足，当前持有 {holding['quantity']} 股", 0)
        
        price_per_share = stock["current_price"]
        total_income = price_per_share * quantity
        
        cost_price = holding["avg_cost_price"]
        profit_loss = total_income - (cost_price * quantity)
        
        player.cash += total_income
        
        holding["quantity"] -= quantity
        
        if holding["quantity"] == 0:
            del player.stocks[stock_id]
        
        self.trade_log.append({
            "turn": 0,
            "player_id": player.player_id,
            "player_name": player.name,
            "type": "sell",
            "stock_id": stock_id,
            "stock_name": stock["name"],
            "quantity": quantity,
            "price_per_share": price_per_share,
            "total_income": total_income,
            "profit_loss": profit_loss,
        })
        
        if profit_loss >= 0:
            message = f"成功卖出 {stock['name']} x{quantity}，收入 ¥{total_income}，盈利 ¥{profit_loss}"
        else:
            message = f"成功卖出 {stock['name']} x{quantity}，收入 ¥{total_income}，亏损 ¥{-profit_loss}"
        
        return (True, message, total_income)
    
    def get_player_portfolio_value(self, player) -> int:
        """
        计算玩家股票持仓总市值
        :param player: 玩家对象
        :return: 总市值
        """
        if not hasattr(player, 'stocks') or not player.stocks:
            return 0
        
        total_value = 0
        for stock_id, holding in player.stocks.items():
            stock = self.stocks.get(stock_id)
            if stock:
                total_value += stock["current_price"] * holding["quantity"]
        
        return total_value
    
    def get_player_stocks_summary(self, player) -> List[Dict[str, Any]]:
        """
        获取玩家股票持仓摘要
        :param player: 玩家对象
        :return: 持仓摘要列表
        """
        if not hasattr(player, 'stocks') or not player.stocks:
            return []
        
        summary = []
        for stock_id, holding in player.stocks.items():
            stock = self.stocks.get(stock_id)
            if not stock:
                continue
            
            current_price = stock["current_price"]
            cost_price = holding["avg_cost_price"]
            quantity = holding["quantity"]
            
            market_value = current_price * quantity
            cost_value = cost_price * quantity
            profit_loss = market_value - cost_value
            
            if cost_value > 0:
                profit_loss_percent = (current_price - cost_price) / cost_price
            else:
                profit_loss_percent = 0
            
            summary.append({
                "stock_id": stock_id,
                "name": stock["name"],
                "icon": stock["icon"],
                "sector": stock["sector"],
                "quantity": quantity,
                "current_price": current_price,
                "cost_price": cost_price,
                "market_value": market_value,
                "cost_value": cost_value,
                "profit_loss": profit_loss,
                "profit_loss_percent": profit_loss_percent,
                "trend": stock["trend"].value,
                "change_percent": stock["change_percent"],
            })
        
        return sorted(summary, key=lambda x: x["market_value"], reverse=True)
    
    def get_market_summary(self) -> Dict[str, Any]:
        """
        获取市场整体摘要
        :return: 市场摘要
        """
        all_stocks = self.get_all_stocks()
        
        up_count = sum(1 for s in all_stocks if s["trend"] == StockTrend.UP)
        down_count = sum(1 for s in all_stocks if s["trend"] == StockTrend.DOWN)
        flat_count = sum(1 for s in all_stocks if s["trend"] == StockTrend.FLAT)
        
        total_market_value = sum(s["current_price"] for s in all_stocks)
        avg_change = sum(s["change_percent"] for s in all_stocks) / len(all_stocks) if all_stocks else 0
        
        return {
            "total_stocks": len(all_stocks),
            "up_count": up_count,
            "down_count": down_count,
            "flat_count": flat_count,
            "total_market_value": total_market_value,
            "avg_change_percent": avg_change,
            "active_event": self.active_event,
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """
        序列化为字典（用于存档）
        :return: 字典表示
        """
        serializable_stocks = {}
        for stock_id, stock in self.stocks.items():
            serializable_stocks[stock_id] = {
                "id": stock["id"],
                "name": stock["name"],
                "sector": stock["sector"],
                "base_price": stock["base_price"],
                "current_price": stock["current_price"],
                "previous_price": stock["previous_price"],
                "volatility": stock["volatility"],
                "risk_level": stock["risk_level"],
                "description": stock["description"],
                "icon": stock["icon"],
                "trend": stock["trend"].value,
                "change_percent": stock["change_percent"],
                "turns_since_start": stock["turns_since_start"],
                "all_time_high": stock["all_time_high"],
                "all_time_low": stock["all_time_low"],
            }
        
        serializable_history = {}
        for stock_id, history in self.price_history.items():
            serializable_history[stock_id] = history
        
        return {
            "stocks": serializable_stocks,
            "price_history": serializable_history,
            "active_event": self.active_event,
            "event_duration": self.event_duration,
            "event_remaining_turns": self.event_remaining_turns,
            "trade_log": self.trade_log.copy(),
        }
    
    def from_dict(self, data: Dict[str, Any]) -> None:
        """
        从字典反序列化（用于读档）
        :param data: 字典数据
        """
        if "stocks" in data:
            for stock_id, stock_data in data["stocks"].items():
                if stock_id in self.stocks:
                    self.stocks[stock_id].update(stock_data)
                    self.stocks[stock_id]["trend"] = StockTrend(stock_data["trend"])
        
        if "price_history" in data:
            self.price_history = data["price_history"]
        
        if "active_event" in data:
            self.active_event = data["active_event"]
        if "event_duration" in data:
            self.event_duration = data["event_duration"]
        if "event_remaining_turns" in data:
            self.event_remaining_turns = data["event_remaining_turns"]
        if "trade_log" in data:
            self.trade_log = data["trade_log"].copy()