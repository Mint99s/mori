#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
末日资源管理游戏 - 主入口
核战争之后的生存挑战
"""

import pygame
import sys
import os

# 确保UTF-8编码
if sys.version_info[0] == 2:
    reload(sys)
    sys.setdefaultencoding('utf-8')

# 添加src目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from game import Game

def main():
    """主函数"""
    pygame.init()
    game = Game()
    game.run()
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
