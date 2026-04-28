#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
游戏素材生成器
使用PIL库生成所有游戏所需的PNG图片
"""

import os
import sys
import random

# 尝试导入PIL
try:
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("警告: 未安装PIL库，将使用简单的颜色方块作为素材")
    print("建议运行: pip install Pillow")

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from config import (
    IMAGES_DIR, ICON_SIZE, BUTTON_SIZE, CARD_SIZE, SURVIVOR_ICON_SIZE,
    WHITE, BLACK, GRAY, DARK_GRAY, LIGHT_GRAY, RED, GREEN, BLUE,
    YELLOW, ORANGE, BROWN, PURPLE, CYAN,
    NUCLEAR_GREEN, RADIATION_YELLOW, DUSTY_BROWN, RUST_RED, ASH_GRAY, DEEP_BLACK,
    RESOURCE_TYPES, RESOURCE_NAMES,
    SURVIVOR_SKILLS, SKILL_NAMES,
    EXPLORATION_LOCATIONS,
    ENDING_TYPES, ENDING_NAMES
)


class AssetGenerator:
    """素材生成器"""
    
    def __init__(self):
        """初始化素材生成器"""
        self.images_dir = IMAGES_DIR
        
        # 确保目录存在
        if not os.path.exists(self.images_dir):
            os.makedirs(self.images_dir)
        
        # 尝试加载字体
        self.font = None
        self.small_font = None
        self.title_font = None
        
        if PIL_AVAILABLE:
            self._load_fonts()
    
    def _load_fonts(self):
        """加载字体"""
        # 尝试使用系统字体
        font_paths = [
            "C:/Windows/Fonts/msyh.ttc",  # 微软雅黑
            "C:/Windows/Fonts/simhei.ttf",  # 黑体
            "C:/Windows/Fonts/simsun.ttc",  # 宋体
            "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",  # Linux
            "/System/Library/Fonts/PingFang.ttc",  # Mac
        ]
        
        font_path = None
        for path in font_paths:
            if os.path.exists(path):
                font_path = path
                break
        
        if font_path:
            try:
                self.font = ImageFont.truetype(font_path, 20)
                self.small_font = ImageFont.truetype(font_path, 14)
                self.title_font = ImageFont.truetype(font_path, 32)
            except:
                self.font = ImageFont.load_default()
                self.small_font = ImageFont.load_default()
                self.title_font = ImageFont.load_default()
        else:
            self.font = ImageFont.load_default()
            self.small_font = ImageFont.load_default()
            self.title_font = ImageFont.load_default()
    
    def _draw_text_centered(self, draw, text, position, size, font, fill=WHITE):
        """
        在指定位置居中绘制文本
        
        Args:
            draw: ImageDraw对象
            text: 文本内容
            position: (x, y, width, height) 边界框
            size: 文本大小（用于估算）
            font: 字体对象
            fill: 填充颜色
        """
        x, y, w, h = position
        
        # 获取文本边界框
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        # 计算居中位置
        text_x = x + (w - text_width) // 2
        text_y = y + (h - text_height) // 2
        
        draw.text((text_x, text_y), text, font=font, fill=fill)
    
    def generate_resource_icons(self):
        """生成资源图标"""
        if not PIL_AVAILABLE:
            return self._generate_simple_icons()
        
        resource_colors = {
            'food': ORANGE,
            'water': BLUE,
            'medicine': GREEN
        }
        
        resource_symbols = {
            'food': '🍞',
            'water': '💧',
            'medicine': '💊'
        }
        
        for resource_type in RESOURCE_TYPES:
            # 创建图像
            img = Image.new('RGBA', ICON_SIZE, (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            
            color = resource_colors.get(resource_type, GRAY)
            name = RESOURCE_NAMES.get(resource_type, resource_type)
            
            # 绘制背景圆形
            margin = 5
            draw.ellipse(
                [margin, margin, ICON_SIZE[0]-margin, ICON_SIZE[1]-margin],
                fill=color,
                outline=WHITE,
                width=2
            )
            
            # 绘制图标符号（使用文本）
            symbol = resource_symbols.get(resource_type, '?')
            self._draw_text_centered(
                draw, symbol,
                (0, 0, ICON_SIZE[0], ICON_SIZE[1]-15),
                30, self.title_font, WHITE
            )
            
            # 保存
            filename = os.path.join(self.images_dir, f"icon_{resource_type}.png")
            img.save(filename)
            print(f"生成: {filename}")
    
    def generate_survivor_icons(self):
        """生成幸存者图标"""
        if not PIL_AVAILABLE:
            return
        
        # 生成不同状态的幸存者图标
        states = [
            ('healthy', NUCLEAR_GREEN, '健康'),
            ('injured', YELLOW, '受伤'),
            ('sick', PURPLE, '患病'),
            ('critical', RED, '危急'),
            ('dead', DARK_GRAY, '死亡')
        ]
        
        for state, color, name in states:
            img = Image.new('RGBA', SURVIVOR_ICON_SIZE, (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            
            # 绘制背景
            margin = 10
            draw.rounded_rectangle(
                [margin, margin, SURVIVOR_ICON_SIZE[0]-margin, SURVIVOR_ICON_SIZE[1]-margin],
                radius=10,
                fill=DUSTY_BROWN,
                outline=color,
                width=3
            )
            
            # 绘制人物轮廓
            center_x = SURVIVOR_ICON_SIZE[0] // 2
            center_y = SURVIVOR_ICON_SIZE[1] // 2
            
            # 头部
            draw.ellipse(
                [center_x-15, 20, center_x+15, 50],
                fill=color,
                outline=WHITE,
                width=2
            )
            
            # 身体
            draw.rectangle(
                [center_x-12, 50, center_x+12, 65],
                fill=color,
                outline=WHITE,
                width=2
            )
            
            # 状态文本
            self._draw_text_centered(
                draw, name,
                (0, SURVIVOR_ICON_SIZE[1]-20, SURVIVOR_ICON_SIZE[0], SURVIVOR_ICON_SIZE[1]),
                14, self.small_font, WHITE
            )
            
            # 保存
            filename = os.path.join(self.images_dir, f"survivor_{state}.png")
            img.save(filename)
            print(f"生成: {filename}")
    
    def generate_base_icons(self):
        """生成基地图标"""
        if not PIL_AVAILABLE:
            return
        
        # 生成不同等级的基地图标
        for level in range(1, 6):
            img = Image.new('RGBA', ICON_SIZE, (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            
            # 根据等级选择颜色
            colors = [DARK_GRAY, GRAY, ASH_GRAY, LIGHT_GRAY, WHITE]
            color = colors[level-1]
            
            # 绘制基地形状
            margin = 5
            
            # 基地主体
            draw.rectangle(
                [margin+10, margin+20, ICON_SIZE[0]-margin-10, ICON_SIZE[1]-margin],
                fill=DUSTY_BROWN,
                outline=color,
                width=3
            )
            
            # 屋顶
            draw.polygon(
                [
                    (margin, margin+20),
                    (ICON_SIZE[0]//2, margin),
                    (ICON_SIZE[0]-margin, margin+20)
                ],
                fill=RUST_RED,
                outline=color,
                width=2
            )
            
            # 等级指示器
            draw.ellipse(
                [ICON_SIZE[0]-30, ICON_SIZE[1]-30, ICON_SIZE[0]-10, ICON_SIZE[1]-10],
                fill=NUCLEAR_GREEN,
                outline=WHITE,
                width=2
            )
            self._draw_text_centered(
                draw, str(level),
                (ICON_SIZE[0]-30, ICON_SIZE[1]-30, ICON_SIZE[0]-10, ICON_SIZE[1]-10),
                16, self.font, BLACK
            )
            
            # 保存
            filename = os.path.join(self.images_dir, f"base_level_{level}.png")
            img.save(filename)
            print(f"生成: {filename}")
    
    def generate_buttons(self):
        """生成按钮图片"""
        if not PIL_AVAILABLE:
            return
        
        button_types = [
            ('explore', '探索', NUCLEAR_GREEN),
            ('upgrade', '升级', ORANGE),
            ('heal', '治疗', GREEN),
            ('next_day', '下一天', BLUE),
            ('quit', '退出', RED),
            ('accept', '接受', GREEN),
            ('reject', '拒绝', RED),
            ('fight', '战斗', RED),
            ('hide', '躲避', BLUE),
            ('investigate', '调查', PURPLE),
            ('ignore', '忽略', GRAY)
        ]
        
        for btn_id, text, color in button_types:
            # 生成正常状态
            self._create_button(btn_id, text, color, 'normal')
            # 生成悬停状态
            self._create_button(btn_id, text, self._lighten_color(color, 30), 'hover')
            # 生成禁用状态
            self._create_button(btn_id, text, DARK_GRAY, 'disabled')
    
    def _create_button(self, btn_id, text, color, state):
        """
        创建单个按钮
        
        Args:
            btn_id: 按钮ID
            text: 按钮文本
            color: 按钮颜色
            state: 状态 (normal, hover, disabled)
        """
        img = Image.new('RGBA', BUTTON_SIZE, (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # 绘制圆角矩形
        margin = 2
        radius = 8
        
        # 背景
        draw.rounded_rectangle(
            [margin, margin, BUTTON_SIZE[0]-margin, BUTTON_SIZE[1]-margin],
            radius=radius,
            fill=color,
            outline=WHITE if state != 'disabled' else GRAY,
            width=2
        )
        
        # 文本
        text_color = WHITE if state != 'disabled' else GRAY
        self._draw_text_centered(
            draw, text,
            (0, 0, BUTTON_SIZE[0], BUTTON_SIZE[1]),
            20, self.font, text_color
        )
        
        # 保存
        filename = os.path.join(self.images_dir, f"button_{btn_id}_{state}.png")
        img.save(filename)
        print(f"生成: {filename}")
    
    def _lighten_color(self, color, amount):
        """
        提亮颜色
        
        Args:
            color: RGB颜色元组
            amount: 提亮量
        
        Returns:
            tuple: 提亮后的颜色
        """
        return tuple(min(255, c + amount) for c in color)
    
    def generate_event_cards(self):
        """生成事件卡片"""
        if not PIL_AVAILABLE:
            return
        
        event_types = [
            ('positive', '正面事件', GREEN),
            ('negative', '负面事件', RED),
            ('neutral', '中性事件', GRAY),
            ('danger', '危险事件', ORANGE),
            ('opportunity', '机会事件', PURPLE)
        ]
        
        for event_type, title, color in event_types:
            img = Image.new('RGBA', CARD_SIZE, (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            
            # 卡片背景
            margin = 5
            draw.rounded_rectangle(
                [margin, margin, CARD_SIZE[0]-margin, CARD_SIZE[1]-margin],
                radius=15,
                fill=DEEP_BLACK,
                outline=color,
                width=4
            )
            
            # 标题区域
            title_height = 60
            draw.rounded_rectangle(
                [margin+5, margin+5, CARD_SIZE[0]-margin-5, margin+5+title_height],
                radius=10,
                fill=color,
                outline=WHITE,
                width=2
            )
            
            # 标题文本
            self._draw_text_centered(
                draw, title,
                (margin+5, margin+5, CARD_SIZE[0]-margin-5, margin+5+title_height),
                24, self.font, WHITE
            )
            
            # 事件类型标识
            type_text = f"类型: {event_type.upper()}"
            self._draw_text_centered(
                draw, type_text,
                (margin, title_height+30, CARD_SIZE[0]-margin, title_height+60),
                16, self.small_font, color
            )
            
            # 装饰图案
            center_x = CARD_SIZE[0] // 2
            center_y = CARD_SIZE[1] // 2
            
            # 绘制装饰符号
            symbols = {
                'positive': '✨',
                'negative': '⚠️',
                'neutral': '❓',
                'danger': '💀',
                'opportunity': '🌟'
            }
            symbol = symbols.get(event_type, '?')
            
            self._draw_text_centered(
                draw, symbol,
                (0, center_y-40, CARD_SIZE[0], center_y+40),
                60, self.title_font, color
            )
            
            # 保存
            filename = os.path.join(self.images_dir, f"event_{event_type}.png")
            img.save(filename)
            print(f"生成: {filename}")
    
    def generate_misc_icons(self):
        """生成其他杂项图标"""
        if not PIL_AVAILABLE:
            return
        
        # 士气图标
        self._create_misc_icon('morale_high', '😊', GREEN)
        self._create_misc_icon('morale_medium', '😐', YELLOW)
        self._create_misc_icon('morale_low', '😢', RED)
        
        # 健康图标
        self._create_misc_icon('health_full', '❤️', RED)
        self._create_misc_icon('health_half', '💔', ORANGE)
        self._create_misc_icon('health_empty', '🖤', DARK_GRAY)
        
        # 探索地点图标
        for i, location in enumerate(EXPLORATION_LOCATIONS[:5]):
            colors = [BROWN, BLUE, GREEN, ORANGE, PURPLE]
            self._create_location_icon(i, location, colors[i])
        
        # 游戏背景
        self._create_background()
    
    def _create_misc_icon(self, name, symbol, color):
        """
        创建杂项图标
        
        Args:
            name: 图标名称
            symbol: 符号
            color: 颜色
        """
        img = Image.new('RGBA', ICON_SIZE, (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # 背景圆
        margin = 5
        draw.ellipse(
            [margin, margin, ICON_SIZE[0]-margin, ICON_SIZE[1]-margin],
            fill=DARK_GRAY,
            outline=color,
            width=2
        )
        
        # 符号
        self._draw_text_centered(
            draw, symbol,
            (0, 0, ICON_SIZE[0], ICON_SIZE[1]),
            30, self.title_font, color
        )
        
        # 保存
        filename = os.path.join(self.images_dir, f"icon_{name}.png")
        img.save(filename)
        print(f"生成: {filename}")
    
    def _create_location_icon(self, index, name, color):
        """
        创建探索地点图标
        
        Args:
            index: 索引
            name: 地点名称
            color: 颜色
        """
        img = Image.new('RGBA', (100, 100), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # 背景
        margin = 5
        draw.rounded_rectangle(
            [margin, margin, 100-margin, 100-margin],
            radius=10,
            fill=DUSTY_BROWN,
            outline=color,
            width=2
        )
        
        # 简化名称
        short_name = name[:4] if len(name) > 4 else name
        self._draw_text_centered(
            draw, short_name,
            (0, 0, 100, 100),
            16, self.small_font, WHITE
        )
        
        # 保存
        filename = os.path.join(self.images_dir, f"location_{index}.png")
        img.save(filename)
        print(f"生成: {filename}")
    
    def _create_background(self):
        """创建游戏背景"""
        # 创建核战后风格的背景
        bg_size = (1200, 800)
        img = Image.new('RGB', bg_size, DEEP_BLACK)
        draw = ImageDraw.Draw(img)
        
        # 添加辐射效果
        for _ in range(50):
            x = random.randint(0, bg_size[0])
            y = random.randint(0, bg_size[1])
            size = random.randint(2, 10)
            alpha = random.randint(50, 150)
            
            # 创建单独的层来处理透明度
            overlay = Image.new('RGBA', bg_size, (0, 0, 0, 0))
            overlay_draw = ImageDraw.Draw(overlay)
            overlay_draw.ellipse(
                [x-size, y-size, x+size, y+size],
                fill=(NUCLEAR_GREEN[0], NUCLEAR_GREEN[1], NUCLEAR_GREEN[2], alpha)
            )
            img = Image.alpha_composite(img.convert('RGBA'), overlay).convert('RGB')
        
        # 添加尘埃效果
        for _ in range(100):
            x = random.randint(0, bg_size[0])
            y = random.randint(0, bg_size[1])
            size = random.randint(1, 3)
            draw.ellipse(
                [x-size, y-size, x+size, y+size],
                fill=ASH_GRAY
            )
        
        # 保存
        filename = os.path.join(self.images_dir, "background.png")
        img.save(filename)
        print(f"生成: {filename}")
    
    def _generate_simple_icons(self):
        """生成简单的颜色方块图标（当PIL不可用时）"""
        print("使用简单颜色方块作为素材...")
        
        # 这里创建简单的占位图标
        # 实际游戏中会使用颜色绘制而不是图片
    
    def generate_all(self):
        """生成所有素材"""
        print("开始生成游戏素材...")
        print(f"输出目录: {self.images_dir}")
        print("-" * 50)
        
        if not PIL_AVAILABLE:
            print("警告: PIL库未安装，无法生成PNG图片")
            print("游戏将使用颜色方块代替图片")
            return False
        
        # 生成各类素材
        self.generate_resource_icons()
        self.generate_survivor_icons()
        self.generate_base_icons()
        self.generate_buttons()
        self.generate_event_cards()
        self.generate_misc_icons()
        
        print("-" * 50)
        print("素材生成完成!")
        return True


import random

if __name__ == "__main__":
    generator = AssetGenerator()
    generator.generate_all()
