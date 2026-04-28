#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
游戏配置和常量定义
"""

import os

# 游戏基础配置
GAME_TITLE = "末日生存：核战争之后"
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
FPS = 60

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
LIGHT_GRAY = (192, 192, 192)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
BROWN = (139, 69, 19)
DARK_BROWN = (101, 67, 33)
PURPLE = (128, 0, 128)
PINK = (255, 192, 203)
CYAN = (0, 255, 255)

# 末日风格颜色
NUCLEAR_GREEN = (50, 205, 50)
RADIATION_YELLOW = (255, 215, 0)
DUSTY_BROWN = (160, 82, 45)
RUST_RED = (178, 34, 34)
ASH_GRAY = (178, 190, 181)
DEEP_BLACK = (10, 10, 10)
MIDNIGHT_BLUE = (25, 25, 112)
FIRE_ORANGE = (255, 69, 0)

# 末世UI面板颜色
PANEL_BG = (25, 25, 25)  # 深灰黑色背景
PANEL_BORDER = (80, 60, 40)  # 生锈边框色
PANEL_BORDER_HIGHLIGHT = (120, 90, 60)  # 高光边框
WARNING_BG = (60, 20, 20)  # 警告背景
CRITICAL_BG = (80, 10, 10)  # 危急背景
HEADER_BG = (40, 35, 30)  # 标题栏背景

# 资源条颜色
BAR_EMPTY = (30, 30, 30)
BAR_FOOD = (180, 120, 60)
BAR_WATER = (60, 100, 180)
BAR_MEDICINE = (60, 160, 80)
BAR_MORALE_HIGH = (80, 180, 80)
BAR_MORALE_MEDIUM = (180, 160, 60)
BAR_MORALE_LOW = (180, 80, 60)
BAR_HEALTH_HIGH = (80, 180, 80)
BAR_HEALTH_MEDIUM = (180, 140, 60)
BAR_HEALTH_LOW = (180, 60, 60)

# 闪烁警告配置
WARNING_FLASH_SPEED = 15  # 闪烁速度（帧）
WARNING_FLASH_INTENSITY = 0.7  # 闪烁强度

# UI尺寸调整
RESOURCE_PANEL_HEIGHT = 150  # 资源面板高度增加
SURVIVOR_DETAIL_HEIGHT = 60  # 幸存者详情高度

# 字体大小
FONT_SIZE_SMALL = 16
FONT_SIZE_MEDIUM = 24
FONT_SIZE_LARGE = 32
FONT_SIZE_TITLE = 48

# 资源类型
RESOURCE_TYPES = ['food', 'water', 'medicine']
RESOURCE_NAMES = {
    'food': '食物',
    'water': '水源',
    'medicine': '药品'
}

# 初始资源 - 降低初始资源，增加生存压力
INITIAL_RESOURCES = {
    'food': 25,
    'water': 20,
    'medicine': 8
}

# 每日资源消耗 - 增加消耗，让资源更紧张
DAILY_CONSUMPTION = {
    'food': 3,  # 每人每天消耗食物
    'water': 4,  # 每人每天消耗水（水更重要）
    'medicine': 0  # 药品不自动消耗
}

# 基地配置
INITIAL_BASE_LEVEL = 1
MAX_BASE_LEVEL = 5
BASE_UPGRADE_COST = {
    2: {'food': 30, 'water': 20, 'medicine': 10},
    3: {'food': 60, 'water': 40, 'medicine': 25},
    4: {'food': 100, 'water': 70, 'medicine': 45},
    5: {'food': 150, 'water': 100, 'medicine': 70}
}

# 基地等级加成
BASE_LEVEL_BONUS = {
    1: {'storage': 100, 'defense': 10, 'comfort': 0},
    2: {'storage': 150, 'defense': 20, 'comfort': 5},
    3: {'storage': 200, 'defense': 35, 'comfort': 15},
    4: {'storage': 275, 'defense': 50, 'comfort': 25},
    5: {'storage': 350, 'defense': 70, 'comfort': 40}
}

# 幸存者配置
MAX_SURVIVORS = 8
INITIAL_SURVIVORS = 3

# 士气配置
INITIAL_MORALE = 70
MIN_MORALE = 0
MAX_MORALE = 100
MORALE_LOW_THRESHOLD = 30
MORALE_HIGH_THRESHOLD = 70

# 健康配置
INITIAL_HEALTH = 100
MIN_HEALTH = 0
MAX_HEALTH = 100
HEALTH_LOW_THRESHOLD = 30

# 疾病系统
DISEASE_NAMES = ['辐射病', '肺炎', '痢疾', '伤口感染', '抑郁症']
DISEASE_DAMAGE = {
    '辐射病': 5,
    '肺炎': 8,
    '痢疾': 6,
    '伤口感染': 10,
    '抑郁症': 3
}
DISEASE_MEDICINE_COST = {
    '辐射病': 5,
    '肺炎': 4,
    '痢疾': 3,
    '伤口感染': 6,
    '抑郁症': 2
}

# 探索配置
EXPLORATION_OUTCOMES = [
    'success', 'partial_success', 'failure', 'danger', 'nothing'
]
EXPLORATION_NAMES = {
    'success': '大获成功',
    'partial_success': '小有收获',
    'failure': '一无所获',
    'danger': '遭遇危险',
    'nothing': '空无一物'
}

# 探索奖励 - 降低奖励，让资源更难获取
EXPLORATION_REWARDS = {
    'success': {'food': (5, 10), 'water': (4, 8), 'medicine': (1, 4)},
    'partial_success': {'food': (2, 5), 'water': (1, 3), 'medicine': (0, 2)},
    'failure': {'food': (0, 1), 'water': (0, 1), 'medicine': (0, 0)},
    'danger': {'food': (0, 1), 'water': (0, 0), 'medicine': (0, 0)},
    'nothing': {'food': (0, 0), 'water': (0, 0), 'medicine': (0, 0)}
}

# 探索风险 - 增加风险，探索更危险
EXPLORATION_RISK = {
    'success': 0.2,  # 受伤概率
    'partial_success': 0.35,
    'failure': 0.5,
    'danger': 0.85,
    'nothing': 0.15
}

# 随机事件
EVENT_TYPES = [
    'positive', 'negative', 'neutral', 'danger', 'opportunity'
]

# 结局类型
ENDING_TYPES = [
    'victory', 'starvation', 'dehydration', 'disease', 'low_morale',
    'base_destroyed', 'all_dead'
]
ENDING_NAMES = {
    'victory': '希望之光',
    'starvation': '饥饿的终结',
    'dehydration': '干渴的末日',
    'disease': '瘟疫的吞噬',
    'low_morale': '绝望的深渊',
    'base_destroyed': '基地的崩塌',
    'all_dead': '最后的消亡'
}

# 胜利条件
VICTORY_DAYS = 100  # 存活100天为胜利

# 图片路径
ASSETS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'assets')
IMAGES_DIR = os.path.join(ASSETS_DIR, 'images')

# 图标尺寸
ICON_SIZE = (64, 64)
BUTTON_SIZE = (150, 50)
CARD_SIZE = (200, 300)
SURVIVOR_ICON_SIZE = (80, 80)

# UI元素位置
RESOURCE_PANEL_POS = (20, 20)
BASE_PANEL_POS = (20, 150)
SURVIVOR_PANEL_POS = (20, 300)
MORALE_PANEL_POS = (20, 550)
ACTION_PANEL_POS = (1000, 20)
DAY_DISPLAY_POS = (550, 20)
EVENT_PANEL_POS = (400, 600)

# 按钮位置
BUTTON_EXPLORE_POS = (1000, 100)
BUTTON_UPGRADE_POS = (1000, 170)
BUTTON_HEAL_POS = (1000, 240)
BUTTON_NEXT_DAY_POS = (1000, 310)
BUTTON_QUIT_POS = (1000, 700)

# 幸存者名字池
SURVIVOR_NAMES = [
    '张伟', '李娜', '王强', '赵敏', '刘阳', '陈静', '杨帆', '黄丽',
    '周明', '吴芳', '郑军', '孙燕', '马超', '朱婷', '胡伟', '林霞',
    '何涛', '高敏', '罗晨', '谢雨', '宋阳', '唐欣', '韩磊', '曹颖'
]

# 幸存者技能
SURVIVOR_SKILLS = [
    '搜索', '战斗', '医疗', '建造', '狩猎', '谈判', '机械', '潜行'
]
SKILL_NAMES = {
    '搜索': '搜索',
    '战斗': '战斗',
    '医疗': '医疗',
    '建造': '建造',
    '狩猎': '狩猎',
    '谈判': '谈判',
    '机械': '机械',
    '潜行': '潜行'
}

# 探索地点
EXPLORATION_LOCATIONS = [
    '废弃超市', '医院废墟', '军事基地', '住宅区', '工业区',
    '加油站', '学校', '警察局', '农场', '购物中心'
]

# 随机事件描述
EVENT_DESCRIPTIONS = {
    'positive': [
        '发现了一批被遗忘的物资！',
        '遇到了友好的幸存者，他们愿意分享资源。',
        '天气好转，士气提升。',
        '找到了一本有用的生存手册。',
        '基地周围发现了可食用的植物。'
    ],
    'negative': [
        '辐射风暴来袭，基地受损。',
        '食物储存发现了变质的部分。',
        '有感染者靠近基地，需要警惕。',
        '水源受到污染，需要净化。',
        '恶劣天气导致心情低落。'
    ],
    'neutral': [
        '远处传来爆炸声，但似乎离这里很远。',
        '发现了一些奇怪的痕迹，不知道是什么留下的。',
        '收音机里传来了断断续续的信号。',
        '天空出现了异常的颜色。',
        '夜晚听到了奇怪的声音。'
    ],
    'danger': [
        '一群掠夺者发现了基地！',
        '辐射水平突然升高！',
        '火灾爆发，需要立即处理！',
        '有幸存者被感染了！',
        '基地结构出现裂痕！'
    ],
    'opportunity': [
        '发现了一个可能的幸存者信号。',
        '看到了一辆还能使用的车辆。',
        '发现了一个隐藏的物资储藏点。',
        '遇到了一支路过的商队。',
        '发现了一处安全的避难所位置。'
    ]
}

# 结局描述
ENDING_DESCRIPTIONS = {
    'victory': '你们坚持了下来，在这片废土上建立了新的家园。希望的光芒再次照亮了这个世界。',
    'starvation': '饥饿最终夺去了所有人的生命。在核战争的废墟上，连最基本的生存都成了奢望。',
    'dehydration': '干渴让人们逐渐失去了希望。在这片荒芜的土地上，水比金子更加珍贵。',
    'disease': '瘟疫在幸存者中蔓延，医疗物资的匮乏让一切努力都化为泡影。',
    'low_morale': '绝望吞噬了每一个人。在无尽的黑暗中，再没有勇气继续前行。',
    'base_destroyed': '基地在一场意外中彻底毁坏。失去了庇护所的幸存者们，只能在废土上流浪。',
    'all_dead': '最后一个幸存者也倒下了。这个曾经充满生机的世界，如今只剩下死寂。'
}
