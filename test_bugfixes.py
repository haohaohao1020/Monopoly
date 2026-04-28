"""
Bug修复验证测试脚本
测试：
1. game_core.py 中的 random 导入
2. UI中文字体加载
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 禁用Pygame的图形初始化（用于测试）
os.environ['SDL_VIDEODRIVER'] = 'dummy'

import pygame
pygame.init()

# 创建虚拟显示
pygame.display.set_mode((1, 1))

print("=" * 60)
print("Bug修复验证测试")
print("=" * 60)

# 测试1: game_core.py 中的 random 导入
print("\n1. 测试 game_core.py 中的 random 导入...")
try:
    from core.game_core import GameCore, GamePhase
    from config.constants import PropertyType
    
    # 验证 random 已正确导入
    import inspect
    import core.game_core as gc_module
    
    # 检查模块是否有 random
    if hasattr(gc_module, 'random'):
        print("   [OK] game_core.py 已正确导入 random 模块")
        
        # 测试 random 功能
        test_value = gc_module.random.randint(500, 2000)
        print(f"   [OK] random.randint(500, 2000) = {test_value}")
    else:
        print("   [ERROR] game_core.py 未正确导入 random 模块")
        
except Exception as e:
    print(f"   [ERROR] 测试失败: {e}")
    import traceback
    traceback.print_exc()

# 测试2: UI中文字体加载
print("\n2. 测试 UI中文字体加载...")
try:
    from ui.ui_manager import UIManager, UIState, Button
    from config.constants import SCREEN_WIDTH, SCREEN_HEIGHT
    
    # 创建UI管理器（会初始化字体）
    print("   创建UIManager并初始化字体...")
    ui_manager = UIManager(SCREEN_WIDTH, SCREEN_HEIGHT)
    
    # 检查字体是否创建
    if "small" in ui_manager.fonts:
        print("   [OK] 字体字典已创建")
        
        # 测试中文字符渲染
        test_chinese = "大富翁中国北京上海测试"
        
        # 尝试渲染中文
        test_font = ui_manager.fonts["small"]
        test_surface = test_font.render(test_chinese, True, (0, 0, 0))
        
        print(f"   [OK] 渲染中文文本: '{test_chinese}'")
        print(f"   [OK] 渲染表面尺寸: {test_surface.get_size()}")
        
        # 简单验证：每个中文字符至少应该有一定宽度
        min_expected_width = len(test_chinese) * 8  # 每个中文字符至少8像素
        actual_width = test_surface.get_width()
        
        if actual_width >= min_expected_width:
            print(f"   [OK] 文本宽度合理 ({actual_width} >= {min_expected_width})")
            print("   [OK] 中文字体加载成功！")
        else:
            print(f"   [警告] 文本宽度可能不足 ({actual_width} < {min_expected_width})")
            print("   [警告] 中文可能显示为乱码或方框")
    
    else:
        print("   [ERROR] 字体字典未创建")
        
except Exception as e:
    print(f"   [ERROR] 测试失败: {e}")
    import traceback
    traceback.print_exc()

# 测试3: 综合测试 - 导入所有模块
print("\n3. 综合测试 - 导入所有模块...")
try:
    # 配置模块
    from config.constants import *
    from config.board_data import BOARD_DATA, get_district_properties
    from config.card_data import CHANCE_CARDS, FATE_CARDS
    
    # 模型模块
    from models.player import Player, PlayerType
    
    # 管理模块
    from managers.dice_manager import DiceManager
    from managers.board_manager import BoardManager
    from managers.card_manager import CardManager
    from managers.bank_system import BankSystem
    from managers.item_manager import ItemManager
    from managers.ai_controller import AIController
    
    # 核心模块
    from core.game_core import GameCore, GamePhase
    
    # UI模块
    from ui.ui_manager import UIManager
    
    # 工具模块
    from utils.helpers import Helpers, AnimationManager
    
    print("   [OK] 所有模块导入成功！")
    
    # 验证 random 在 GameCore 中可用
    import core.game_core as gc
    if hasattr(gc, 'random'):
        print("   [OK] game_core.random 可用")
        
        # 测试与第402行相同的逻辑（福利广场）
        welfare_amount = gc.random.randint(500, 2000)
        print(f"   [OK] 模拟福利广场: random.randint(500, 2000) = {welfare_amount}")
    else:
        print("   [ERROR] game_core.random 不可用")
        
except Exception as e:
    print(f"   [ERROR] 综合测试失败: {e}")
    import traceback
    traceback.print_exc()

# 测试总结
print("\n" + "=" * 60)
print("Bug修复验证测试完成")
print("=" * 60)
print("\n修复内容:")
print("  1. game_core.py - 添加了 `import random`")
print("  2. ui_manager.py - 改进了中文字体加载逻辑:")
print("     - 使用 pygame.font.match_font() 查找字体文件")
print("     - 添加渲染验证确保字体支持中文")
print("     - 支持 Windows/macOS/Linux 多平台")
print("     - 添加了更多中文字体备选")

pygame.quit()
