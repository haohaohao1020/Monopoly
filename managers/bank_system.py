from typing import List, Dict, Any, Optional, Tuple
from enum import Enum

from config.constants import *
from models.player import Player


class LoanStatus(Enum):
    """贷款状态"""
    ACTIVE = "active"        # 正常
    OVERDUE = "overdue"      # 逾期
    PAID = "paid"            # 已还清


class BankSystem:
    """
    银行系统：管理存款、贷款、利息、税收等金融操作
    支持：存款取款、贷款还款、利息计算、税收扣除
    """
    
    def __init__(self):
        """初始化银行系统"""
        # 银行总资金（用于游戏经济平衡）
        self.total_reserve = 1000000
        
        # 贷款记录（key: player_id, value: loan_data）
        self.loans: Dict[int, Dict[str, Any]] = {}
        
        # 税收统计
        self.total_taxes_collected = 0
    
    # ==================== 存款操作 ====================
    
    def deposit(self, player: Player, amount: int) -> Tuple[bool, str]:
        """
        存款
        :param player: 玩家
        :param amount: 存款金额
        :return: (是否成功, 消息)
        """
        if amount <= 0:
            return (False, "存款金额必须大于0")
        
        if player.cash < amount:
            return (False, f"现金不足，当前现金: ¥{player.cash}")
        
        player.cash -= amount
        player.bank_deposit += amount
        
        return (True, f"存款成功: ¥{amount}")
    
    def withdraw(self, player: Player, amount: int) -> Tuple[bool, str]:
        """
        取款
        :param player: 玩家
        :param amount: 取款金额
        :return: (是否成功, 消息)
        """
        if amount <= 0:
            return (False, "取款金额必须大于0")
        
        if player.bank_deposit < amount:
            return (False, f"存款不足，当前存款: ¥{player.bank_deposit}")
        
        player.bank_deposit -= amount
        player.cash += amount
        
        return (True, f"取款成功: ¥{amount}")
    
    # ==================== 贷款操作 ====================
    
    def apply_loan(self, player: Player, amount: int, duration_turns: int = 10) -> Tuple[bool, str]:
        """
        申请贷款
        :param player: 玩家
        :param amount: 贷款金额
        :param duration_turns: 贷款期限（回合数）
        :return: (是否成功, 消息)
        """
        if amount <= 0:
            return (False, "贷款金额必须大于0")
        
        # 检查是否已有未还清贷款
        if player.player_id in self.loans:
            loan_data = self.loans[player.player_id]
            if loan_data["status"] == LoanStatus.ACTIVE:
                return (False, "你已有未还清的贷款")
        
        # 检查最高贷款额度
        max_loan = self._calculate_max_loan(player)
        if amount > max_loan:
            return (False, f"贷款额度不足，最高可贷: ¥{max_loan}")
        
        # 计算总还款额（本金 + 利息）
        total_repayment = int(amount * (1 + LOAN_INTEREST_RATE))
        
        # 发放贷款
        player.cash += amount
        player.loan_amount = amount
        player.loan_turns_left = duration_turns
        
        # 记录贷款
        self.loans[player.player_id] = {
            "principal": amount,
            "total_repayment": total_repayment,
            "interest_rate": LOAN_INTEREST_RATE,
            "duration": duration_turns,
            "turns_remaining": duration_turns,
            "status": LoanStatus.ACTIVE,
        }
        
        return (True, f"贷款成功: ¥{amount}，需还款: ¥{total_repayment}，期限: {duration_turns}回合")
    
    def _calculate_max_loan(self, player: Player, board_manager=None) -> int:
        """
        计算玩家的最高贷款额度（基于总资产）
        :param player: 玩家
        :param board_manager: 棋盘管理器（可选，用于计算地产价值）
        :return: 最高贷款额度
        """
        if board_manager:
            assets = board_manager.calculate_player_total_assets(player)
        else:
            assets = player.get_total_assets()
        
        max_based_on_assets = int(assets * 0.5)
        return min(max_based_on_assets, MAX_LOAN_AMOUNT)
    
    def repay_loan(self, player: Player, amount: Optional[int] = None) -> Tuple[bool, str]:
        """
        还款
        :param player: 玩家
        :param amount: 还款金额（None表示全额还款）
        :return: (是否成功, 消息)
        """
        if player.player_id not in self.loans:
            return (False, "你没有贷款")
        
        loan_data = self.loans[player.player_id]
        if loan_data["status"] != LoanStatus.ACTIVE:
            return (False, "贷款状态无效")
        
        total_owed = loan_data["total_repayment"]
        
        if amount is None:
            # 全额还款
            amount = total_owed
        
        if amount <= 0:
            return (False, "还款金额必须大于0")
        
        # 检查玩家是否有足够资金
        total_available = player.cash + player.bank_deposit
        if total_available < amount:
            return (False, f"资金不足，需要 ¥{amount}，当前可用 ¥{total_available}")
        
        # 优先使用现金还款，不足则从银行取款
        if player.cash >= amount:
            player.cash -= amount
        else:
            from_cash = player.cash
            from_bank = amount - from_cash
            player.cash = 0
            player.bank_deposit -= from_bank
        
        # 更新贷款状态
        remaining = total_owed - amount
        if remaining <= 0:
            # 还清贷款
            loan_data["status"] = LoanStatus.PAID
            player.loan_amount = 0
            player.loan_turns_left = 0
            return (True, "贷款已还清！")
        else:
            # 部分还款
            loan_data["total_repayment"] = remaining
            player.loan_amount = remaining
            return (True, f"部分还款成功，剩余欠款: ¥{remaining}")
    
    def update_loan_turn(self, player: Player) -> Tuple[bool, str]:
        """
        更新贷款回合（每回合结束时调用）
        :param player: 玩家
        :return: (是否有变化, 消息)
        """
        if player.player_id not in self.loans:
            return (False, "")
        
        loan_data = self.loans[player.player_id]
        if loan_data["status"] != LoanStatus.ACTIVE:
            return (False, "")
        
        loan_data["turns_remaining"] -= 1
        player.loan_turns_left = loan_data["turns_remaining"]
        
        if loan_data["turns_remaining"] <= 0:
            # 贷款到期，强制还款
            loan_data["status"] = LoanStatus.OVERDUE
            return (True, f"贷款到期！需立即还款 ¥{loan_data['total_repayment']}")
        
        return (False, f"贷款剩余 {loan_data['turns_remaining']} 回合")
    
    # ==================== 利息计算 ====================
    
    def calculate_deposit_interest(self, player: Player) -> int:
        """
        计算存款利息
        :param player: 玩家
        :return: 利息金额
        """
        interest = int(player.bank_deposit * BANK_INTEREST_RATE)
        return max(0, interest)
    
    def pay_deposit_interest(self, player: Player) -> Tuple[bool, str]:
        """
        支付存款利息（每经过固定回合数发放一次）
        :param player: 玩家
        :return: (是否有利息, 消息)
        """
        if not hasattr(player, 'deposit_interest_counter'):
            player.deposit_interest_counter = 0
        
        player.deposit_interest_counter += 1
        
        if player.deposit_interest_counter < DEPOSIT_INTEREST_INTERVAL:
            remaining = DEPOSIT_INTEREST_INTERVAL - player.deposit_interest_counter
            return (False, f"距离下次利息发放还有 {remaining} 回合")
        
        player.deposit_interest_counter = 0
        
        interest = self.calculate_deposit_interest(player)
        
        if interest <= 0:
            return (False, "")
        
        player.bank_deposit += interest
        return (True, f"获得存款利息: ¥{interest}")
    
    # ==================== 税收系统 ====================
    
    def calculate_income_tax(self, player: Player, board_manager=None) -> int:
        """
        计算个人所得税（总资产的一定比例）
        :param player: 玩家
        :param board_manager: 棋盘管理器（可选，用于计算地产价值）
        :return: 税额
        """
        if board_manager:
            assets = board_manager.calculate_player_total_assets(player)
        else:
            assets = player.get_total_assets()
        
        tax = int(assets * BASE_TAX_RATE)
        return max(0, tax)
    
    def calculate_luxury_tax(self, player: Player, board_manager=None) -> int:
        """
        计算豪宅税（超过阈值部分的税）
        :param player: 玩家
        :param board_manager: 棋盘管理器（可选，用于计算地产价值）
        :return: 税额
        """
        if board_manager:
            assets = board_manager.calculate_player_total_assets(player)
        else:
            assets = player.get_total_assets()
        
        if assets <= LUXURY_TAX_THRESHOLD:
            return 0
        
        excess = assets - LUXURY_TAX_THRESHOLD
        tax = int(excess * LUXURY_TAX_RATE)
        return tax
    
    def calculate_asset_tax(self, player: Player, board_manager=None) -> int:
        """
        计算资产税（高额资产税）
        :param player: 玩家
        :param board_manager: 棋盘管理器（可选，用于计算地产价值）
        :return: 税额
        """
        if board_manager:
            assets = board_manager.calculate_player_total_assets(player)
        else:
            assets = player.get_total_assets()
        
        if assets <= ASSET_TAX_THRESHOLD:
            return 0
        
        excess = assets - ASSET_TAX_THRESHOLD
        tax = int(excess * ASSET_TAX_RATE)
        return tax
    
    def collect_tax(self, player: Player, tax_amount: int, tax_type: str) -> Tuple[bool, str]:
        """
        收税
        :param player: 玩家
        :param tax_amount: 税额
        :param tax_type: 税种名称
        :return: (是否成功, 消息)
        """
        if tax_amount <= 0:
            return (True, f"无需缴纳{tax_type}")
        
        # 检查护盾
        if player.has_shield:
            player.has_shield = False
            return (True, f"护盾抵挡了{tax_type}！")
        
        # 尝试从现金支付
        if player.cash >= tax_amount:
            player.cash -= tax_amount
            self.total_taxes_collected += tax_amount
            return (True, f"缴纳{tax_type}: ¥{tax_amount}")
        
        # 现金不足，尝试从银行取款
        total_needed = tax_amount
        from_cash = player.cash
        from_bank = total_needed - from_cash
        
        if player.bank_deposit >= from_bank:
            player.cash = 0
            player.bank_deposit -= from_bank
            self.total_taxes_collected += tax_amount
            return (True, f"缴纳{tax_type}: ¥{tax_amount}（使用了银行存款）")
        
        # 资金不足
        return (False, f"无法缴纳{tax_type} ¥{tax_amount}，需要变卖资产")
    
    # ==================== 强制变卖资产 ====================
    
    def force_sell_assets(self, player: Player, required_amount: int, 
                           board_manager) -> Tuple[bool, int, str]:
        """
        强制变卖玩家资产以偿还债务
        :param player: 玩家
        :param required_amount: 需要的金额
        :param board_manager: 棋盘管理器
        :return: (是否成功, 实际筹得金额, 消息)
        """
        total_raised = 0
        messages = []
        
        # 第一步：变卖建筑
        for prop_id in list(player.properties.keys()):
            building_level = player.properties[prop_id]
            if building_level > 0:
                # 计算建筑价值
                property_data = board_manager.get_property_data(prop_id)
                base_price = property_data.get("price", 0)
                
                # 变卖建筑（半价）
                building_value = 0
                for level in range(1, building_level + 1):
                    building_value += int(base_price * BUILDING_COST_MULTIPLIER[level] * 0.5)
                
                player.properties[prop_id] = 0
                player.add_cash(building_value)
                total_raised += building_value
                messages.append(f"变卖建筑: ¥{building_value}")
                
                board_manager.set_building_level(prop_id, 0)
                
                if total_raised >= required_amount:
                    break
        
        if total_raised >= required_amount:
            return (True, total_raised, "；".join(messages))
        
        # 第二步：变卖自有地产
        for prop_id in list(player.properties.keys()):
            if total_raised >= required_amount:
                break
            
            sell_price = board_manager.calculate_sell_price(prop_id)
            player.sell_property(prop_id, sell_price)
            total_raised += sell_price
            messages.append(f"变卖地产: ¥{sell_price}")
            
            # 更新棋盘状态
            board_manager.set_owner(prop_id, None)
        
        if total_raised >= required_amount:
            return (True, total_raised, "；".join(messages))
        
        # 第三步：抵押地产（如果还没抵押）
        # （这一步应该已经在player.mortgage_property中处理）
        
        # 第四步：使用道具
        for item_type in list(player.items.keys()):
            if player.items[item_type] > 0 and total_raised < required_amount:
                # 道具变卖价格为原价的一半
                sell_price = int(ITEM_PRICES[item_type] * 0.5)
                player.items[item_type] -= 1
                player.add_cash(sell_price)
                total_raised += sell_price
                messages.append(f"变卖道具{ITEM_NAMES[item_type]}: ¥{sell_price}")
                
                if total_raised >= required_amount:
                    break
        
        # 检查是否足够
        if total_raised >= required_amount:
            return (True, total_raised, "；".join(messages))
        else:
            return (False, total_raised, f"变卖资产共筹得 ¥{total_raised}，仍不足以支付 ¥{required_amount}")
    
    # ==================== 统计 ====================
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        获取银行统计信息
        :return: 统计字典
        """
        active_loans = sum(1 for loan in self.loans.values() 
                          if loan["status"] == LoanStatus.ACTIVE)
        total_loan_amount = sum(loan["principal"] for loan in self.loans.values()
                                if loan["status"] == LoanStatus.ACTIVE)
        
        return {
            "total_reserve": self.total_reserve,
            "total_taxes_collected": self.total_taxes_collected,
            "active_loans_count": active_loans,
            "total_loan_amount": total_loan_amount,
        }
    
    # ==================== 存档支持 ====================
    
    def to_dict(self) -> Dict[str, Any]:
        """
        序列化为字典（用于存档）
        :return: 字典表示
        """
        # 转换贷款状态为可序列化格式
        serializable_loans = {}
        for player_id, loan_data in self.loans.items():
            serializable_loans[player_id] = {
                "principal": loan_data["principal"],
                "total_repayment": loan_data["total_repayment"],
                "interest_rate": loan_data["interest_rate"],
                "duration": loan_data["duration"],
                "turns_remaining": loan_data["turns_remaining"],
                "status": loan_data["status"].value if loan_data["status"] else None,
            }
        
        return {
            "total_reserve": self.total_reserve,
            "loans": serializable_loans,
            "total_taxes_collected": self.total_taxes_collected,
        }
    
    def from_dict(self, data: Dict[str, Any]) -> None:
        """
        从字典反序列化（用于读档）
        :param data: 字典数据
        """
        if "total_reserve" in data:
            self.total_reserve = data["total_reserve"]
        if "total_taxes_collected" in data:
            self.total_taxes_collected = data["total_taxes_collected"]
        
        # 恢复贷款数据
        if "loans" in data:
            self.loans = {}
            for player_id, loan_data in data["loans"].items():
                status = LoanStatus(loan_data["status"]) if loan_data.get("status") else None
                self.loans[int(player_id)] = {
                    "principal": loan_data["principal"],
                    "total_repayment": loan_data["total_repayment"],
                    "interest_rate": loan_data["interest_rate"],
                    "duration": loan_data["duration"],
                    "turns_remaining": loan_data["turns_remaining"],
                    "status": status,
                }
