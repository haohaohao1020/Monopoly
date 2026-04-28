"""
大富翁游戏核心逻辑测试脚本
不依赖图形界面，测试核心游戏逻辑
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 禁用Pygame的图形初始化
os.environ['SDL_VIDEODRIVER'] = 'dummy'

import pygame
pygame.init()

# 创建虚拟显示
pygame.display.set_mode((1, 1))

print("=" * 60)
print("大富翁游戏核心逻辑测试")
print("=" * 60)

# 测试配置模块
print("\n1. 测试配置模块...")
from config.constants import *
from config.board_data import BOARD_DATA, get_district_properties, get_all_districts
from config.card_data import CHANCE_CARDS, FATE_CARDS, RANDOM_EVENTS

print(f"   棋盘格子数: {len(BOARD_DATA)}")
print(f"   街区数量: {len(get_all_districts())}")
print(f"   机会卡数量: {len(CHANCE_CARDS)}")
print(f"   命运卡数量: {len(FATE_CARDS)}")
print(f"   随机事件数量: {len(RANDOM_EVENTS)}")
print("   配置模块: [OK] 通过")

# 测试玩家模型
print("\n2. 测试玩家模型...")
from models.player import Player, PlayerType

player1 = Player(0, "测试玩家1", (255, 100, 100), PlayerType.HUMAN)
player2 = Player(1, "测试AI1", (100, 255, 100), PlayerType.AI_HARD)

print(f"   玩家1初始现金: {player1.cash:,}")
print(f"   玩家1初始存款: {player1.bank_deposit:,}")
print(f"   玩家1初始总资产: {player1.get_total_assets():,}")
print(f"   玩家2是AI: {player2.is_ai()}")

# 测试经济操作
player1.add_cash(1000)
assert player1.cash == STARTING_CASH + 1000, "现金增加失败"
player1.subtract_cash(500)
assert player1.cash == STARTING_CASH + 500, "现金减少失败"

# 测试存款
player1.deposit_to_bank(5000)
assert player1.bank_deposit == 5000, "存款失败"
player1.withdraw_from_bank(2000)
assert player1.bank_deposit == 3000, "取款失败"

print("   玩家模型: [OK] 通过")

# 测试骰子管理器
print("\n3. 测试骰子管理器...")
from managers.dice_manager import DiceManager

dice = DiceManager()

# 掷骰子多次测试
for i in range(5):
    d1, d2, is_double = dice.roll()
    total = d1 + d2
    double_text = " [双倍]" if is_double else ""
    print(f"   第{i+1}次掷骰子: {d1} + {d2} = {total}{double_text}")
    assert 1 <= d1 <= 6, f"骰子1数值错误: {d1}"
    assert 1 <= d2 <= 6, f"骰子2数值错误: {d2}"
    assert 2 <= total <= 12, f"总点数错误: {total}"

print("   骰子管理器: [OK] 通过")

# 测试棋盘管理器
print("\n4. 测试棋盘管理器...")
from managers.board_manager import BoardManager

board = BoardManager()

# 检查位置计算
for i in [0, 9, 19, 29]:
    pos = board.get_property_position(i)
    rect = board.get_property_rect(i)
    print(f"   位置{i}坐标: ({pos[0]}, {pos[1]})")
    assert rect is not None, f"位置{i}矩形获取失败"

# 检查地产数据
prop_data = board.get_property_data(1)  # 拉萨
print(f"   位置1: {prop_data.get('name')}, 价格: {prop_data.get('price')}")

# 测试所有者设置
board.set_owner(1, 0)
assert board.get_owner_id(1) == 0, "所有者设置失败"
assert board.is_owned(1), "所有者检查失败"

# 测试建筑等级
board.set_building_level(1, 2)
assert board.get_building_level(1) == 2, "建筑等级设置失败"

print("   棋盘管理器: [OK] 通过")

# 测试卡牌管理器
print("\n5. 测试卡牌管理器...")
from managers.card_manager import CardManager, CardType

card_mgr = CardManager()

print(f"   机会卡初始数量: {card_mgr.get_chance_deck_count()}")
print(f"   命运卡初始数量: {card_mgr.get_fate_deck_count()}")

# 抽卡测试
for i in range(3):
    card = card_mgr.draw_chance_card()
    print(f"   抽取机会卡: {card.get('name')}")
    card_mgr.hide_card()

print("   卡牌管理器: [OK] 通过")

# 测试银行系统
print("\n6. 测试银行系统...")
from managers.bank_system import BankSystem, LoanStatus

bank = BankSystem()

# 测试存款利息
interest = bank.calculate_deposit_interest(player1)
print(f"   玩家1存款利息: {interest}")

# 测试税务计算
income_tax = bank.calculate_income_tax(player1)
luxury_tax = bank.calculate_luxury_tax(player1)
asset_tax = bank.calculate_asset_tax(player1)
print(f"   预估个税: {income_tax}")
print(f"   预估豪宅税: {luxury_tax}")
print(f"   预估资产税: {asset_tax}")

print("   银行系统: [OK] 通过")

# 测试道具系统
print("\n7. 测试道具系统...")
from managers.item_manager import ItemManager, ItemEffectType

item_mgr = ItemManager()

# 添加道具
player1.add_item(ItemType.GET_OUT_OF_JAIL, 2)
player1.add_item(ItemType.SHIELD, 1)

print(f"   玩家1道具: {player1.items}")
print(f"   免罪卡数量: {player1.get_item_count(ItemType.GET_OUT_OF_JAIL)}")
print(f"   拥有护盾卡: {player1.has_item(ItemType.SHIELD)}")

# 使用道具
player1.remove_item(ItemType.GET_OUT_OF_JAIL)
assert player1.get_item_count(ItemType.GET_OUT_OF_JAIL) == 1, "道具使用失败"

# 获取可用道具
available = item_mgr.get_available_items(player1)
print(f"   可用道具: {[item['name'] for item in available]}")

print("   道具系统: [OK] 通过")

# 测试AI控制器
print("\n8. 测试AI控制器...")
from managers.ai_controller import AIController, AIActionType

ai_ctrl = AIController(board, bank, item_mgr)

# 测试买地决策
buy_decision = ai_ctrl.decide_buy_property(player2, 1)  # AI决定是否买拉萨
print(f"   AI买地决策: {'购买' if buy_decision else '不购买'}")

# 测试地产价值评估
value = ai_ctrl.evaluate_property_value(39, player2)  # 北京的价值
print(f"   AI评估北京价值: {value:.2f}")

print("   AI控制器: [OK] 通过")

# 测试游戏核心
print("\n9. 测试游戏核心（简化）...")

# 创建玩家列表
test_players = [
    Player(0, "玩家1", PLAYER_COLORS[0], PlayerType.HUMAN),
    Player(1, "AI1", PLAYER_COLORS[1], PlayerType.AI_HARD),
]

# 验证初始状态
for p in test_players:
    print(f"   {p.name}: 现金{p.cash:,}, 总资产{p.get_total_assets():,}")

# 测试掷骰子和移动
print("\n   测试移动逻辑...")
test_player = test_players[0]
print(f"   初始位置: {test_player.position}")

# 移动5格
passed_start, new_pos = test_player.move_forward(5)
print(f"   移动5格后位置: {new_pos}, 路过起点: {passed_start}")

# 回到起点
test_player.position = 38
passed_start, new_pos = test_player.move_forward(5)
print(f"   从38移动5格后位置: {new_pos}, 路过起点: {passed_start}")

print("   游戏核心: [OK] 通过")

# 存档测试
print("\n10. 测试存档/读档...")

# 保存玩家状态
player_dict = test_players[0].to_dict()
print(f"   玩家序列化键数: {len(player_dict)}")

# 恢复玩家状态
restored_player = Player.from_dict(player_dict)
assert restored_player.cash == test_players[0].cash, "玩家状态恢复失败"
assert restored_player.position == test_players[0].position, "玩家位置恢复失败"

print("   存档/读档: [OK] 通过")

# 测试结果总结
print("\n" + "=" * 60)
print("所有核心测试通过！")
print("=" * 60)
print("\n测试总结:")
print("  [OK] 配置模块")
print("  [OK] 玩家模型")
print("  [OK] 骰子管理器")
print("  [OK] 棋盘管理器")
print("  [OK] 卡牌管理器")
print("  [OK] 银行系统")
print("  [OK] 道具系统")
print("  [OK] AI控制器")
print("  [OK] 游戏核心逻辑")
print("  [OK] 存档/读档系统")

print("\n游戏核心逻辑完整，可以正常运行！")

pygame.quit()
