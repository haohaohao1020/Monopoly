import pygame
pygame.init()

from config.constants import *
from config.board_data import BOARD_DATA
from config.space_map_data import SPACE_BOARD_DATA
from models.player import Player, PlayerType
from managers.board_manager import BoardManager
from managers.space_board_manager import SpaceBoardManager
from managers.bank_system import BankSystem

print("=" * 80)
print("测试Player类和BoardManager的重构")
print("=" * 80)

errors = []

def test(label, condition, error_msg=None):
    if condition:
        print(f"[OK] {label}")
        return True
    else:
        err = f"[FAIL] {label}"
        if error_msg:
            err += f" - {error_msg}"
        errors.append(err)
        print(err)
        return False

# 测试1: 检查Player类是否移除了BOARD_DATA的导入
print("\n" + "-" * 80)
print("测试1: Player类导入和基本功能")
print("-" * 80)

try:
    player = Player(player_id=0, name="测试玩家", color=(255, 100, 100), player_type=PlayerType.HUMAN)
    test("Player创建成功", True)
except Exception as e:
    test("Player创建成功", False, str(e))

# 测试2: 测试移动方法（带total_properties参数）
print("\n" + "-" * 80)
print("测试2: 移动方法")
print("-" * 80)

player.position = 0
test("初始位置为0", player.position == 0)

# 测试move_forward（城市地图40格）
passed_start, new_pos = player.move_forward(5, 40)
test(f"向前移动5步（40格地图）后位置为5", new_pos == 5)
test(f"未路过起点", not passed_start)

# 测试move_forward（星际地图60格）
player.position = 58
passed_start, new_pos = player.move_forward(5, 60)
test(f"向前移动5步（60格地图）后位置为3", new_pos == 3)
test(f"路过起点", passed_start)

# 测试move_to
player.position = 58
passed_start, _ = player.move_to(61, total_properties=60)
test(f"move_to(61, 60)后位置为1", player.position == 1)
test(f"move_to路过起点", passed_start)

# 测试3: 测试buy_property方法（不再依赖BOARD_DATA）
print("\n" + "-" * 80)
print("测试3: 地产操作方法")
print("-" * 80)

player2 = Player(player_id=1, name="测试玩家2", color=(100, 100, 255), player_type=PlayerType.HUMAN)
initial_cash = player2.cash

# 测试buy_property（传入价格）
test("buy_property(0, 1000)成功", player2.buy_property(0, 1000))
test(f"现金减少1000", player2.cash == initial_cash - 1000)
test(f"地产0在properties中", 0 in player2.properties)

# 测试upgrade_property（传入升级费用）
test("upgrade_property(0, 500)成功", player2.upgrade_property(0, 500))
test(f"现金再减少500", player2.cash == initial_cash - 1500)
test(f"地产0的建筑等级为1", player2.properties[0] == 1)

# 测试sell_property（传入出售价格）
test("sell_property(0, 750)成功", player2.sell_property(0, 750))
test(f"现金增加750", player2.cash == initial_cash - 1500 + 750)
test(f"地产0不在properties中", 0 not in player2.properties)

# 测试4: 测试BoardManager
print("\n" + "-" * 80)
print("测试4: BoardManager")
print("-" * 80)

bm = BoardManager()
test("BoardManager创建成功", True)

test(f"BoardManager.board_data长度为40", len(bm.board_data) == 40)
test(f"get_total_properties()返回40", bm.get_total_properties() == 40)

# 测试get_jail_position
jail_pos = bm.get_jail_position()
test(f"get_jail_position()返回9（城市地图监狱位置）", jail_pos == 9)

# 测试calculate_player_total_assets
player3 = Player(player_id=2, name="测试玩家3", color=(100, 255, 100), player_type=PlayerType.HUMAN)
base_assets = player3.get_total_assets()
test(f"玩家基础资产包含初始现金{STARTING_CASH}", base_assets == STARTING_CASH + STARTING_BANK)

# 测试传入board_manager的get_total_assets
full_assets = player3.get_total_assets(bm)
test(f"传入board_manager的get_total_assets()返回正确值", full_assets == base_assets)

# 测试5: 测试SpaceBoardManager
print("\n" + "-" * 80)
print("测试5: SpaceBoardManager")
print("-" * 80)

sbm = SpaceBoardManager()
test("SpaceBoardManager创建成功", True)

test(f"SpaceBoardManager.board_data长度为60", len(sbm.board_data) == 60)
test(f"get_total_properties()返回60", sbm.get_total_properties() == 60)

# 测试get_jail_position（星际地图监狱位置是8）
jail_pos = sbm.get_jail_position()
test(f"get_jail_position()返回8（星际地图监狱位置）", jail_pos == 8)

# 测试6: 测试go_to_jail方法
print("\n" + "-" * 80)
print("测试6: go_to_jail方法")
print("-" * 80)

player4 = Player(player_id=3, name="测试玩家4", color=(255, 255, 100), player_type=PlayerType.HUMAN)
player4.position = 20

# 测试城市地图监狱位置
player4.go_to_jail(9)
test(f"go_to_jail(9)后位置为9", player4.position == 9)
test(f"is_in_jail为True", player4.is_in_jail)

# 测试星际地图监狱位置
player5 = Player(player_id=4, name="测试玩家5", color=(255, 100, 255), player_type=PlayerType.HUMAN)
player5.go_to_jail(8)
test(f"go_to_jail(8)后位置为8", player5.position == 8)

# 测试7: 测试BankSystem
print("\n" + "-" * 80)
print("测试7: BankSystem")
print("-" * 80)

bs = BankSystem()
test("BankSystem创建成功", True)

player6 = Player(player_id=5, name="测试玩家6", color=(100, 255, 255), player_type=PlayerType.HUMAN)

# 测试calculate_income_tax（不带board_manager）
tax = bs.calculate_income_tax(player6)
test(f"calculate_income_tax不带board_manager返回{tax}", tax >= 0)

# 测试calculate_income_tax（带board_manager）
tax = bs.calculate_income_tax(player6, bm)
test(f"calculate_income_tax带board_manager返回{tax}", tax >= 0)

# 测试8: 测试get_total_assets的向后兼容性
print("\n" + "-" * 80)
print("测试8: get_total_assets向后兼容性")
print("-" * 80)

player7 = Player(player_id=6, name="测试玩家7", color=(200, 100, 50), player_type=PlayerType.HUMAN)

# 不带参数调用（向后兼容）
assets1 = player7.get_total_assets()
test(f"get_total_assets()不带参数返回{assets1}", assets1 > 0)

# 带board_manager调用
assets2 = player7.get_total_assets(bm)
test(f"get_total_assets(bm)带参数返回{assets2}", assets2 > 0)

# 两个值应该相同（因为玩家没有地产）
test(f"两个调用返回相同值", assets1 == assets2)

# 测试9: 测试地产价值计算
print("\n" + "-" * 80)
print("测试9: 地产价值计算")
print("-" * 80)

player8 = Player(player_id=7, name="测试玩家8", color=(50, 200, 100), player_type=PlayerType.HUMAN)
initial_assets = player8.get_total_assets()

# 购买一块地产（位置1是可购买的地产）
prop_id = 1
prop_data = bm.get_property_data(prop_id)
prop_price = prop_data.get("price", 1000)

player8.buy_property(prop_id, prop_price)
test(f"购买地产{prop_id}成功", prop_id in player8.properties)

# 不带board_manager的get_total_assets（不包含地产价值）
assets_without_bm = player8.get_total_assets()
test(f"不带board_manager的资产减少了购买价格", assets_without_bm == initial_assets - prop_price)

# 带board_manager的get_total_assets（包含地产价值）
assets_with_bm = player8.get_total_assets(bm)
test(f"带board_manager的资产包含地产价值", assets_with_bm > assets_without_bm)

# 测试10: 测试mortgage_property
print("\n" + "-" * 80)
print("测试10: mortgage_property方法")
print("-" * 80)

player9 = Player(player_id=8, name="测试玩家9", color=(150, 50, 200), player_type=PlayerType.HUMAN)

# 先购买地产（位置1是可购买的地产）
prop_id = 1
prop_data = bm.get_property_data(prop_id)
prop_price = prop_data.get("price", 1000)
player9.buy_property(prop_id, prop_price)

# 计算抵押金额
mortgage_amount = bm.calculate_mortgage_amount(prop_id)
cash_before = player9.cash

# 抵押地产
test(f"mortgage_property({prop_id}, {mortgage_amount})成功", 
     player9.mortgage_property(prop_id, mortgage_amount))

test(f"抵押后地产在mortgaged_properties中", prop_id in player9.mortgaged_properties)
test(f"抵押后地产不在properties中", prop_id not in player9.properties)
test(f"现金增加了抵押金额", player9.cash == cash_before + mortgage_amount)

# 测试总结
print("\n" + "=" * 80)
print("测试总结")
print("=" * 80)

if errors:
    print(f"\n发现 {len(errors)} 个错误:")
    for i, err in enumerate(errors, 1):
        print(f"{i}. {err}")
    exit(1)
else:
    print("\n所有测试通过!")
    exit(0)
