"""
大富翁 - 中国城市版
一款高复杂度多人经典大富翁游戏

游戏特色：
- 2-4人游玩，支持真人玩家与智能AI电脑
- 简单、困难两个AI难度
- 完整的地产经营、银行金融、卡牌系统
- 环形棋盘，40个中国城市地块
- 存档读档功能

操作说明：
- 点击"掷骰子"按钮或点击界面上的骰子来掷骰子
- 点击"结束回合"结束当前回合
- Y键确认购买地产，N键放弃购买
- 空格键确认卡牌
- 点击"暂停"暂停游戏
- 点击"保存"保存游戏进度

作者：AI Assistant
日期：2025
"""

import pygame
import sys

# 初始化Pygame
pygame.init()

# 导入游戏模块
from config.constants import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, GAME_TITLE
from core.game_core import GameCore


def main():
    """
    游戏主函数
    """
    # 创建游戏窗口
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption(GAME_TITLE)
    
    # 创建时钟（控制帧率）
    clock = pygame.time.Clock()
    
    # 创建游戏核心实例
    game_core = GameCore(SCREEN_WIDTH, SCREEN_HEIGHT)
    
    # 游戏循环标志
    running = True
    
    print("=" * 60)
    print(f"{GAME_TITLE}")
    print("=" * 60)
    print("游戏已启动！")
    print("操作说明：")
    print("  - 点击按钮进行操作")
    print("  - Y键：确认购买地产")
    print("  - N键：放弃购买地产")
    print("  - 空格键：确认卡牌")
    print("  - 关闭窗口退出游戏")
    print("=" * 60)
    
    # 主游戏循环
    while running:
        # 处理事件
        for event in pygame.event.get():
            # 窗口关闭事件
            if event.type == pygame.QUIT:
                running = False
                print("游戏窗口已关闭")
            
            # 键盘事件
            elif event.type == pygame.KEYDOWN:
                # ESC键暂停/继续
                if event.key == pygame.K_ESCAPE:
                    if game_core.game_started and not game_core.game_paused:
                        game_core._pause_action()
                    elif game_core.game_paused:
                        game_core._resume_action()
            
            # 传递事件给游戏核心处理
            game_core.handle_event(event)
        
        # 更新游戏状态
        game_core.update()
        
        # 清空屏幕
        screen.fill((230, 230, 230))
        
        # 渲染游戏界面
        game_core.render(screen)
        
        # 更新显示
        pygame.display.flip()
        
        # 控制帧率
        clock.tick(FPS)
    
    # 退出Pygame
    pygame.quit()
    print("游戏已退出")
    sys.exit()


if __name__ == "__main__":
    main()
