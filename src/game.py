#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
游戏主类
处理Pygame初始化、界面渲染和用户交互
"""

import pygame
import os
import sys

from config import (
    GAME_TITLE, SCREEN_WIDTH, SCREEN_HEIGHT, FPS,
    WHITE, BLACK, GRAY, DARK_GRAY, LIGHT_GRAY, RED, GREEN, BLUE,
    YELLOW, ORANGE, BROWN, PURPLE, CYAN,
    NUCLEAR_GREEN, RADIATION_YELLOW, DUSTY_BROWN, RUST_RED, ASH_GRAY, DEEP_BLACK,
    PANEL_BG, PANEL_BORDER, PANEL_BORDER_HIGHLIGHT,
    WARNING_BG, CRITICAL_BG, HEADER_BG,
    BAR_EMPTY, BAR_FOOD, BAR_WATER, BAR_MEDICINE,
    BAR_MORALE_HIGH, BAR_MORALE_MEDIUM, BAR_MORALE_LOW,
    BAR_HEALTH_HIGH, BAR_HEALTH_MEDIUM, BAR_HEALTH_LOW,
    WARNING_FLASH_SPEED, WARNING_FLASH_INTENSITY,
    RESOURCE_PANEL_HEIGHT, SURVIVOR_DETAIL_HEIGHT,
    FONT_SIZE_SMALL, FONT_SIZE_MEDIUM, FONT_SIZE_LARGE, FONT_SIZE_TITLE,
    RESOURCE_TYPES, RESOURCE_NAMES, DAILY_CONSUMPTION,
    IMAGES_DIR, ICON_SIZE, BUTTON_SIZE, CARD_SIZE, SURVIVOR_ICON_SIZE,
    RESOURCE_PANEL_POS, BASE_PANEL_POS, SURVIVOR_PANEL_POS,
    MORALE_PANEL_POS, ACTION_PANEL_POS, DAY_DISPLAY_POS, EVENT_PANEL_POS,
    BUTTON_EXPLORE_POS, BUTTON_UPGRADE_POS, BUTTON_HEAL_POS,
    BUTTON_NEXT_DAY_POS, BUTTON_QUIT_POS,
    MAX_SURVIVORS, VICTORY_DAYS,
    ENDING_NAMES, ENDING_DESCRIPTIONS,
    EXPLORATION_LOCATIONS
)

from game_manager import GameManager


class Game:
    """游戏主类"""
    
    def __init__(self):
        """初始化游戏"""
        # 初始化Pygame
        pygame.init()
        
        # 设置显示
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(GAME_TITLE)
        
        # 时钟
        self.clock = pygame.time.Clock()
        
        # 游戏管理器
        self.game_manager = GameManager()
        
        # 字体
        self.fonts = {}
        self._load_fonts()
        
        # 图片资源
        self.images = {}
        self._load_images()
        
        # 游戏状态
        self.running = True
        self.paused = False
        self.showing_event = False
        self.selected_survivor = None
        self.showing_exploration_menu = False
        self.showing_ending = False
        
        # UI元素
        self.buttons = {}
        self._create_buttons()
        
        # 消息显示
        self.current_message = ""
        self.message_timer = 0
        
        # 游戏日志显示
        self.log_scroll_offset = 0
        self.showing_log = False
        
        # 警告闪烁效果
        self.warning_flash_timer = 0
        self.warning_flash_visible = True
        
        # 帧计数器
        self.frame_count = 0
    
    def _load_fonts(self):
        """加载字体"""
        # 尝试使用系统中文字体
        font_paths = [
            "C:/Windows/Fonts/msyh.ttc",  # 微软雅黑
            "C:/Windows/Fonts/simhei.ttf",  # 黑体
            "C:/Windows/Fonts/simsun.ttc",  # 宋体
        ]
        
        font_path = None
        for path in font_paths:
            if os.path.exists(path):
                font_path = path
                break
        
        try:
            if font_path:
                self.fonts['small'] = pygame.font.Font(font_path, FONT_SIZE_SMALL)
                self.fonts['medium'] = pygame.font.Font(font_path, FONT_SIZE_MEDIUM)
                self.fonts['large'] = pygame.font.Font(font_path, FONT_SIZE_LARGE)
                self.fonts['title'] = pygame.font.Font(font_path, FONT_SIZE_TITLE)
            else:
                # 使用默认字体
                self.fonts['small'] = pygame.font.Font(None, FONT_SIZE_SMALL)
                self.fonts['medium'] = pygame.font.Font(None, FONT_SIZE_MEDIUM)
                self.fonts['large'] = pygame.font.Font(None, FONT_SIZE_LARGE)
                self.fonts['title'] = pygame.font.Font(None, FONT_SIZE_TITLE)
        except:
            #  fallback到默认字体
            self.fonts['small'] = pygame.font.Font(None, FONT_SIZE_SMALL)
            self.fonts['medium'] = pygame.font.Font(None, FONT_SIZE_MEDIUM)
            self.fonts['large'] = pygame.font.Font(None, FONT_SIZE_LARGE)
            self.fonts['title'] = pygame.font.Font(None, FONT_SIZE_TITLE)
    
    def _load_images(self):
        """加载图片资源"""
        # 尝试加载背景
        background_path = os.path.join(IMAGES_DIR, "background.png")
        if os.path.exists(background_path):
            try:
                self.images['background'] = pygame.image.load(background_path).convert()
            except:
                self.images['background'] = None
        else:
            self.images['background'] = None
        
        # 加载资源图标
        for resource_type in RESOURCE_TYPES:
            icon_path = os.path.join(IMAGES_DIR, f"icon_{resource_type}.png")
            if os.path.exists(icon_path):
                try:
                    self.images[f"icon_{resource_type}"] = pygame.image.load(icon_path).convert_alpha()
                except:
                    self.images[f"icon_{resource_type}"] = None
            else:
                self.images[f"icon_{resource_type}"] = None
        
        # 加载幸存者图标
        survivor_states = ['healthy', 'injured', 'sick', 'critical', 'dead']
        for state in survivor_states:
            icon_path = os.path.join(IMAGES_DIR, f"survivor_{state}.png")
            if os.path.exists(icon_path):
                try:
                    self.images[f"survivor_{state}"] = pygame.image.load(icon_path).convert_alpha()
                except:
                    self.images[f"survivor_{state}"] = None
            else:
                self.images[f"survivor_{state}"] = None
        
        # 加载基地图标
        for level in range(1, 6):
            icon_path = os.path.join(IMAGES_DIR, f"base_level_{level}.png")
            if os.path.exists(icon_path):
                try:
                    self.images[f"base_level_{level}"] = pygame.image.load(icon_path).convert_alpha()
                except:
                    self.images[f"base_level_{level}"] = None
            else:
                self.images[f"base_level_{level}"] = None
        
        # 加载按钮图片
        button_types = ['explore', 'upgrade', 'heal', 'next_day', 'quit', 
                       'accept', 'reject', 'fight', 'hide', 'investigate', 'ignore']
        button_states = ['normal', 'hover', 'disabled']
        
        for btn_type in button_types:
            for state in button_states:
                btn_path = os.path.join(IMAGES_DIR, f"button_{btn_type}_{state}.png")
                if os.path.exists(btn_path):
                    try:
                        self.images[f"button_{btn_type}_{state}"] = pygame.image.load(btn_path).convert_alpha()
                    except:
                        self.images[f"button_{btn_type}_{state}"] = None
                else:
                    self.images[f"button_{btn_type}_{state}"] = None
        
        # 加载事件卡片
        event_types = ['positive', 'negative', 'neutral', 'danger', 'opportunity']
        for event_type in event_types:
            card_path = os.path.join(IMAGES_DIR, f"event_{event_type}.png")
            if os.path.exists(card_path):
                try:
                    self.images[f"event_{event_type}"] = pygame.image.load(card_path).convert_alpha()
                except:
                    self.images[f"event_{event_type}"] = None
            else:
                self.images[f"event_{event_type}"] = None
        
        # 加载其他图标
        misc_icons = ['morale_high', 'morale_medium', 'morale_low',
                      'health_full', 'health_half', 'health_empty']
        for icon_name in misc_icons:
            icon_path = os.path.join(IMAGES_DIR, f"icon_{icon_name}.png")
            if os.path.exists(icon_path):
                try:
                    self.images[f"icon_{icon_name}"] = pygame.image.load(icon_path).convert_alpha()
                except:
                    self.images[f"icon_{icon_name}"] = None
            else:
                self.images[f"icon_{icon_name}"] = None
    
    def _create_buttons(self):
        """创建按钮"""
        # 主操作按钮
        self.buttons['explore'] = Button(
            BUTTON_EXPLORE_POS[0], BUTTON_EXPLORE_POS[1],
            BUTTON_SIZE[0], BUTTON_SIZE[1],
            "探索", self.fonts['medium'],
            NUCLEAR_GREEN, DARK_GRAY, WHITE,
            lambda: self._start_exploration()
        )
        
        self.buttons['upgrade'] = Button(
            BUTTON_UPGRADE_POS[0], BUTTON_UPGRADE_POS[1],
            BUTTON_SIZE[0], BUTTON_SIZE[1],
            "升级基地", self.fonts['medium'],
            ORANGE, DARK_GRAY, WHITE,
            lambda: self._upgrade_base()
        )
        
        self.buttons['heal'] = Button(
            BUTTON_HEAL_POS[0], BUTTON_HEAL_POS[1],
            BUTTON_SIZE[0], BUTTON_SIZE[1],
            "治疗", self.fonts['medium'],
            GREEN, DARK_GRAY, WHITE,
            lambda: self._heal_survivor()
        )
        
        self.buttons['next_day'] = Button(
            BUTTON_NEXT_DAY_POS[0], BUTTON_NEXT_DAY_POS[1],
            BUTTON_SIZE[0], BUTTON_SIZE[1],
            "下一天", self.fonts['medium'],
            BLUE, DARK_GRAY, WHITE,
            lambda: self._next_day()
        )
        
        self.buttons['quit'] = Button(
            BUTTON_QUIT_POS[0], BUTTON_QUIT_POS[1],
            BUTTON_SIZE[0], BUTTON_SIZE[1],
            "退出", self.fonts['medium'],
            RED, DARK_GRAY, WHITE,
            lambda: self._quit_game()
        )
        
        # 事件选择按钮
        self.buttons['event_accept'] = Button(
            SCREEN_WIDTH//2 - 170, SCREEN_HEIGHT//2 + 100,
            BUTTON_SIZE[0], BUTTON_SIZE[1],
            "接受", self.fonts['medium'],
            GREEN, DARK_GRAY, WHITE,
            lambda: self._handle_event_choice('accept')
        )
        
        self.buttons['event_reject'] = Button(
            SCREEN_WIDTH//2 + 20, SCREEN_HEIGHT//2 + 100,
            BUTTON_SIZE[0], BUTTON_SIZE[1],
            "拒绝", self.fonts['medium'],
            RED, DARK_GRAY, WHITE,
            lambda: self._handle_event_choice('reject')
        )
        
        # 战斗/躲避按钮
        self.buttons['event_fight'] = Button(
            SCREEN_WIDTH//2 - 170, SCREEN_HEIGHT//2 + 100,
            BUTTON_SIZE[0], BUTTON_SIZE[1],
            "战斗", self.fonts['medium'],
            RED, DARK_GRAY, WHITE,
            lambda: self._handle_event_choice('fight')
        )
        
        self.buttons['event_hide'] = Button(
            SCREEN_WIDTH//2 + 20, SCREEN_HEIGHT//2 + 100,
            BUTTON_SIZE[0], BUTTON_SIZE[1],
            "躲避", self.fonts['medium'],
            BLUE, DARK_GRAY, WHITE,
            lambda: self._handle_event_choice('hide')
        )
        
        # 调查/忽略按钮
        self.buttons['event_investigate'] = Button(
            SCREEN_WIDTH//2 - 170, SCREEN_HEIGHT//2 + 100,
            BUTTON_SIZE[0], BUTTON_SIZE[1],
            "调查", self.fonts['medium'],
            PURPLE, DARK_GRAY, WHITE,
            lambda: self._handle_event_choice('investigate')
        )
        
        self.buttons['event_ignore'] = Button(
            SCREEN_WIDTH//2 + 20, SCREEN_HEIGHT//2 + 100,
            BUTTON_SIZE[0], BUTTON_SIZE[1],
            "忽略", self.fonts['medium'],
            GRAY, DARK_GRAY, WHITE,
            lambda: self._handle_event_choice('ignore')
        )
        
        # 探索地点选择按钮
        self.exploration_buttons = []
        for i, location in enumerate(EXPLORATION_LOCATIONS[:6]):
            row = i // 3
            col = i % 3
            x = SCREEN_WIDTH//2 - 230 + col * 160
            y = SCREEN_HEIGHT//2 - 80 + row * 90
            
            btn = Button(
                x, y, 150, 80,
                location, self.fonts['small'],
                DUSTY_BROWN, DARK_GRAY, WHITE,
                lambda loc=location: self._select_exploration_location(loc)
            )
            self.exploration_buttons.append(btn)
        
        # 取消探索选择按钮
        self.buttons['cancel_exploration'] = Button(
            SCREEN_WIDTH//2 - 75, SCREEN_HEIGHT//2 + 120,
            150, 50,
            "取消", self.fonts['medium'],
            GRAY, DARK_GRAY, WHITE,
            lambda: self._cancel_exploration_menu()
        )
        
        # 结束界面按钮
        self.buttons['restart'] = Button(
            SCREEN_WIDTH//2 - 170, SCREEN_HEIGHT//2 + 100,
            BUTTON_SIZE[0], BUTTON_SIZE[1],
            "重新开始", self.fonts['medium'],
            GREEN, DARK_GRAY, WHITE,
            lambda: self._restart_game()
        )
        
        self.buttons['quit_game'] = Button(
            SCREEN_WIDTH//2 + 20, SCREEN_HEIGHT//2 + 100,
            BUTTON_SIZE[0], BUTTON_SIZE[1],
            "退出游戏", self.fonts['medium'],
            RED, DARK_GRAY, WHITE,
            lambda: self._quit_game()
        )
    
    def run(self):
        """运行游戏主循环"""
        while self.running:
            self._handle_events()
            self._update()
            self._render()
            self.clock.tick(FPS)
    
    def _handle_events(self):
        """处理事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                self._handle_click(event.pos)
            
            elif event.type == pygame.MOUSEMOTION:
                self._handle_hover(event.pos)
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.showing_event:
                        self.showing_event = False
                    elif self.showing_exploration_menu:
                        self.showing_exploration_menu = False
                    elif self.showing_log:
                        self.showing_log = False
                    else:
                        self.paused = not self.paused
                
                elif event.key == pygame.K_l:
                    self.showing_log = not self.showing_log
                
                elif event.key == pygame.K_SPACE and not self.showing_event and not self.showing_exploration_menu:
                    self._next_day()
    
    def _handle_click(self, pos):
        """处理点击事件"""
        if self.showing_ending:
            # 结束界面
            self.buttons['restart'].check_click(pos)
            self.buttons['quit_game'].check_click(pos)
            return
        
        if self.showing_event:
            # 事件界面
            event = self.game_manager.current_event
            if event:
                if event.event_type == 'danger':
                    self.buttons['event_fight'].check_click(pos)
                    self.buttons['event_hide'].check_click(pos)
                elif event.event_type == 'opportunity':
                    self.buttons['event_investigate'].check_click(pos)
                    self.buttons['event_ignore'].check_click(pos)
                else:
                    self.buttons['event_accept'].check_click(pos)
                    self.buttons['event_reject'].check_click(pos)
            return
        
        if self.showing_exploration_menu:
            # 探索选择界面
            for btn in self.exploration_buttons:
                btn.check_click(pos)
            self.buttons['cancel_exploration'].check_click(pos)
            return
        
        # 主界面
        for btn_id, button in self.buttons.items():
            if btn_id in ['explore', 'upgrade', 'heal', 'next_day', 'quit']:
                button.check_click(pos)
        
        # 检查幸存者选择
        self._check_survivor_selection(pos)
    
    def _handle_hover(self, pos):
        """处理悬停事件"""
        if self.showing_ending:
            self.buttons['restart'].check_hover(pos)
            self.buttons['quit_game'].check_hover(pos)
            return
        
        if self.showing_event:
            event = self.game_manager.current_event
            if event:
                if event.event_type == 'danger':
                    self.buttons['event_fight'].check_hover(pos)
                    self.buttons['event_hide'].check_hover(pos)
                elif event.event_type == 'opportunity':
                    self.buttons['event_investigate'].check_hover(pos)
                    self.buttons['event_ignore'].check_hover(pos)
                else:
                    self.buttons['event_accept'].check_hover(pos)
                    self.buttons['event_reject'].check_hover(pos)
            return
        
        if self.showing_exploration_menu:
            for btn in self.exploration_buttons:
                btn.check_hover(pos)
            self.buttons['cancel_exploration'].check_hover(pos)
            return
        
        for btn_id, button in self.buttons.items():
            if btn_id in ['explore', 'upgrade', 'heal', 'next_day', 'quit']:
                button.check_hover(pos)
    
    def _update(self):
        """更新游戏状态"""
        # 帧计数
        self.frame_count += 1
        
        # 更新警告闪烁
        if self.frame_count % WARNING_FLASH_SPEED == 0:
            self.warning_flash_visible = not self.warning_flash_visible
        
        if self.paused or self.showing_event or self.showing_exploration_menu or self.showing_ending:
            return
        
        # 更新消息计时器
        if self.message_timer > 0:
            self.message_timer -= 1
            if self.message_timer <= 0:
                self.current_message = ""
    
    def _render(self):
        """渲染游戏界面"""
        # 背景
        if self.images['background']:
            self.screen.blit(self.images['background'], (0, 0))
        else:
            self.screen.fill(DEEP_BLACK)
        
        # 渲染主界面元素
        self._render_day_display()
        self._render_resource_panel()
        self._render_base_panel()
        self._render_survivor_panel()
        self._render_morale_panel()
        self._render_action_buttons()
        self._render_message()
        self._render_log_button()
        
        # 渲染日志面板（如果显示）
        if self.showing_log:
            self._render_log_panel()
        
        # 渲染事件面板（如果有事件）
        if self.showing_event and self.game_manager.current_event:
            self._render_event_panel()
        
        # 渲染探索选择菜单
        if self.showing_exploration_menu:
            self._render_exploration_menu()
        
        # 渲染结束界面
        if self.showing_ending:
            self._render_ending_panel()
        
        # 更新显示
        pygame.display.flip()
    
    def _render_day_display(self):
        """渲染日期显示"""
        day_text = f"第 {self.game_manager.day} 天 / {VICTORY_DAYS} 天"
        text_surface = self.fonts['large'].render(day_text, True, RADIATION_YELLOW)
        
        # 居中显示
        x = DAY_DISPLAY_POS[0]
        y = DAY_DISPLAY_POS[1]
        
        # 背景
        bg_rect = pygame.Rect(x - 20, y - 5, text_surface.get_width() + 40, text_surface.get_height() + 10)
        pygame.draw.rect(self.screen, DARK_GRAY, bg_rect)
        pygame.draw.rect(self.screen, RADIATION_YELLOW, bg_rect, 2)
        
        self.screen.blit(text_surface, (x, y))
    
    def _render_resource_panel(self):
        """渲染资源面板 - 改进版"""
        x, y = RESOURCE_PANEL_POS
        panel_width = 280
        panel_height = RESOURCE_PANEL_HEIGHT  # 150
        
        # 背景 - 末世风格
        bg_rect = pygame.Rect(x, y, panel_width, panel_height)
        
        # 检查是否有危急资源，决定是否闪烁
        resources = self.game_manager.get_resources_status()
        has_critical = any(r['is_critical'] for r in resources.values())
        has_low = any(r['is_low'] for r in resources.values())
        
        # 绘制背景
        if has_critical and self.warning_flash_visible:
            # 危急状态闪烁红色背景
            pygame.draw.rect(self.screen, CRITICAL_BG, bg_rect)
            pygame.draw.rect(self.screen, RED, bg_rect, 3)
        elif has_low and self.warning_flash_visible:
            # 低资源状态闪烁橙色边框
            pygame.draw.rect(self.screen, PANEL_BG, bg_rect)
            pygame.draw.rect(self.screen, ORANGE, bg_rect, 2)
        else:
            # 正常状态
            pygame.draw.rect(self.screen, PANEL_BG, bg_rect)
            pygame.draw.rect(self.screen, PANEL_BORDER, bg_rect, 2)
        
        # 标题栏
        header_rect = pygame.Rect(x, y, panel_width, 35)
        pygame.draw.rect(self.screen, HEADER_BG, header_rect)
        pygame.draw.line(self.screen, PANEL_BORDER_HIGHLIGHT, (x, y+35), (x+panel_width, y+35), 2)
        
        # 标题
        title = self.fonts['medium'].render("  资源储备", True, RADIATION_YELLOW)
        self.screen.blit(title, (x + 5, y + 5))
        
        # 计算每日消耗
        alive_survivors = self.game_manager.get_alive_survivors()
        num_survivors = len(alive_survivors)
        
        # 资源条垂直排列
        bar_start_y = y + 45
        bar_height = 28
        bar_spacing = 5
        
        # 资源条颜色映射
        bar_colors = {
            'food': BAR_FOOD,
            'water': BAR_WATER,
            'medicine': BAR_MEDICINE
        }
        
        resource_names_local = {
            'food': '食物',
            'water': '水源',
            'medicine': '药品'
        }
        
        for i, resource_type in enumerate(RESOURCE_TYPES):
            resource = resources[resource_type]
            bar_y = bar_start_y + i * (bar_height + bar_spacing)
            
            # 资源条背景
            bar_bg_rect = pygame.Rect(x + 15, bar_y, panel_width - 30, bar_height)
            pygame.draw.rect(self.screen, BAR_EMPTY, bar_bg_rect)
            
            # 资源条填充
            fill_width = int((panel_width - 30) * resource['percentage'])
            if fill_width > 0:
                bar_color = bar_colors.get(resource_type, GRAY)
                
                # 危急或低资源时闪烁
                if resource['is_critical'] and self.warning_flash_visible:
                    # 危急状态闪烁红色
                    pygame.draw.rect(self.screen, RED, (x + 15, bar_y, fill_width, bar_height))
                elif resource['is_low'] and self.warning_flash_visible:
                    # 低资源状态闪烁橙色
                    pygame.draw.rect(self.screen, ORANGE, (x + 15, bar_y, fill_width, bar_height))
                else:
                    pygame.draw.rect(self.screen, bar_color, (x + 15, bar_y, fill_width, bar_height))
            
            # 资源条边框
            pygame.draw.rect(self.screen, PANEL_BORDER_HIGHLIGHT, bar_bg_rect, 1)
            
            # 资源名称和数值
            name = resource_names_local.get(resource_type, resource_type)
            daily_consumption = DAILY_CONSUMPTION.get(resource_type, 0) * num_survivors
            
            # 左侧：名称
            name_text = self.fonts['small'].render(f" {name}", True, WHITE)
            self.screen.blit(name_text, (x + 18, bar_y + 5))
            
            # 右侧：当前/最大 和 每日消耗
            amount_str = f"{resource['amount']}/{resource['max']}"
            if daily_consumption > 0:
                amount_str += f"  (-{daily_consumption}/天)"
            
            # 根据状态选择颜色
            if resource['is_critical']:
                text_color = RED
            elif resource['is_low']:
                text_color = YELLOW
            else:
                text_color = WHITE
            
            amount_text = self.fonts['small'].render(amount_str, True, text_color)
            amount_x = x + panel_width - 20 - amount_text.get_width()
            self.screen.blit(amount_text, (amount_x, bar_y + 5))
            
            # 百分比显示
            percent_str = f"{int(resource['percentage'] * 100)}%"
            percent_text = self.fonts['small'].render(percent_str, True, LIGHT_GRAY)
            # 居中显示
            percent_x = x + 15 + (panel_width - 30 - percent_text.get_width()) // 2
            self.screen.blit(percent_text, (percent_x, bar_y + 5))
    
    def _render_base_panel(self):
        """渲染基地面板 - 改进版"""
        x, y = BASE_PANEL_POS
        # 调整位置，因为资源面板变大了
        y = RESOURCE_PANEL_POS[1] + RESOURCE_PANEL_HEIGHT + 10
        panel_width = 280
        panel_height = 130
        
        base = self.game_manager.base
        
        # 检查基地健康状态
        base_critical = base.health < 30
        base_low = base.health < 60
        
        # 背景 - 末世风格
        bg_rect = pygame.Rect(x, y, panel_width, panel_height)
        
        if base_critical and self.warning_flash_visible:
            # 危急状态闪烁
            pygame.draw.rect(self.screen, CRITICAL_BG, bg_rect)
            pygame.draw.rect(self.screen, RED, bg_rect, 3)
        else:
            pygame.draw.rect(self.screen, PANEL_BG, bg_rect)
            pygame.draw.rect(self.screen, PANEL_BORDER, bg_rect, 2)
        
        # 标题栏
        header_rect = pygame.Rect(x, y, panel_width, 35)
        pygame.draw.rect(self.screen, HEADER_BG, header_rect)
        pygame.draw.line(self.screen, PANEL_BORDER_HIGHLIGHT, (x, y+35), (x+panel_width, y+35), 2)
        
        # 标题
        title = self.fonts['medium'].render("  避难所基地", True, DUSTY_BROWN)
        self.screen.blit(title, (x + 5, y + 5))
        
        # 基地图标
        icon_key = f"base_level_{base.level}"
        
        icon_x = x + 15
        icon_y = y + 45
        
        if self.images.get(icon_key):
            icon = pygame.transform.scale(self.images[icon_key], (45, 45))
            self.screen.blit(icon, (icon_x, icon_y))
        else:
            # 绘制简单的基地图形
            pygame.draw.rect(self.screen, DUSTY_BROWN, (icon_x + 5, icon_y + 15, 35, 30))
            pygame.draw.polygon(self.screen, RUST_RED, [(icon_x+5, icon_y+15), (icon_x+22, icon_y), (icon_x+40, icon_y+15)])
        
        # 基地信息
        info_x = x + 75
        info_y = y + 45
        
        # 等级
        level_text = self.fonts['small'].render(f"等级: {base.level}/5", True, NUCLEAR_GREEN)
        self.screen.blit(level_text, (info_x, info_y))
        
        # 健康度条
        health_bar_width = 180
        health_bar_height = 14
        health_bar_x = x + 15
        health_bar_y = y + 95
        
        # 健康条背景
        pygame.draw.rect(self.screen, BAR_EMPTY, (health_bar_x, health_bar_y, health_bar_width, health_bar_height))
        
        # 健康条填充
        health_percent = base.health / 100
        fill_width = int(health_bar_width * health_percent)
        
        if base_critical:
            health_color = BAR_HEALTH_LOW
            if self.warning_flash_visible:
                pygame.draw.rect(self.screen, RED, (health_bar_x, health_bar_y, fill_width, health_bar_height))
            else:
                pygame.draw.rect(self.screen, health_color, (health_bar_x, health_bar_y, fill_width, health_bar_height))
        elif base_low:
            health_color = BAR_HEALTH_MEDIUM
            pygame.draw.rect(self.screen, health_color, (health_bar_x, health_bar_y, fill_width, health_bar_height))
        else:
            health_color = BAR_HEALTH_HIGH
            pygame.draw.rect(self.screen, health_color, (health_bar_x, health_bar_y, fill_width, health_bar_height))
        
        # 健康条边框
        pygame.draw.rect(self.screen, PANEL_BORDER_HIGHLIGHT, (health_bar_x, health_bar_y, health_bar_width, health_bar_height), 1)
        
        # 健康度数值
        health_text = self.fonts['small'].render(f"健康: {base.health}%", True, WHITE)
        self.screen.blit(health_text, (health_bar_x + 5, health_bar_y - 1))
        
        # 防御力和舒适度
        defense_text = self.fonts['small'].render(f"防御: {base.get_defense()}", True, LIGHT_GRAY)
        self.screen.blit(defense_text, (info_x, info_y + 18))
        
        comfort_text = self.fonts['small'].render(f"舒适: {base.get_comfort()}", True, LIGHT_GRAY)
        self.screen.blit(comfort_text, (info_x + 90, info_y + 18))
        
        # 升级费用显示
        upgrade_cost = base.get_upgrade_cost()
        if upgrade_cost:
            cost_text = "升级: "
            cost_parts = []
            for res_type, amount in upgrade_cost.items():
                if amount > 0:
                    res_name = RESOURCE_NAMES.get(res_type, res_type)
                    cost_parts.append(f"{res_name}:{amount}")
            cost_text += " ".join(cost_parts)
            
            cost_surface = self.fonts['small'].render(cost_text, True, ORANGE)
            self.screen.blit(cost_surface, (x + 15, y + panel_height - 18))
    
    def _render_survivor_panel(self):
        """渲染幸存者面板 - 改进版"""
        x, y = SURVIVOR_PANEL_POS
        # 调整位置，在基地面板下方
        y = RESOURCE_PANEL_POS[1] + RESOURCE_PANEL_HEIGHT + 10 + 130 + 10
        panel_width = 280
        panel_height = 250
        
        # 背景
        bg_rect = pygame.Rect(x, y, panel_width, panel_height)
        pygame.draw.rect(self.screen, PANEL_BG, bg_rect)
        pygame.draw.rect(self.screen, PANEL_BORDER, bg_rect, 2)
        
        # 标题栏
        header_rect = pygame.Rect(x, y, panel_width, 35)
        pygame.draw.rect(self.screen, HEADER_BG, header_rect)
        pygame.draw.line(self.screen, PANEL_BORDER_HIGHLIGHT, (x, y+35), (x+panel_width, y+35), 2)
        
        # 标题
        alive_count = len(self.game_manager.get_alive_survivors())
        total_count = len(self.game_manager.survivors)
        title = self.fonts['medium'].render(f"  幸存者 ({alive_count}/{total_count})", True, ASH_GRAY)
        self.screen.blit(title, (x + 5, y + 5))
        
        # 幸存者列表
        survivors = self.game_manager.survivors
        start_y = y + 45
        line_height = 52
        
        for i, survivor in enumerate(survivors[:4]):  # 最多显示4个
            survivor_y = start_y + i * line_height
            
            # 幸存者条目背景
            entry_rect = pygame.Rect(x + 5, survivor_y, panel_width - 10, line_height - 2)
            
            # 确定状态和颜色
            if survivor.is_dead:
                state = 'dead'
                state_color = DARK_GRAY
                entry_bg = DARK_GRAY
            elif survivor.health < 30:
                state = 'critical'
                state_color = RED
                entry_bg = CRITICAL_BG if self.warning_flash_visible else PANEL_BG
            elif survivor.diseases or survivor.is_injured:
                state = 'sick' if survivor.diseases else 'injured'
                state_color = PURPLE if survivor.diseases else YELLOW
                entry_bg = PANEL_BG
            else:
                state = 'healthy'
                state_color = NUCLEAR_GREEN
                entry_bg = PANEL_BG
            
            # 绘制条目背景
            pygame.draw.rect(self.screen, entry_bg, entry_rect)
            pygame.draw.rect(self.screen, PANEL_BORDER, entry_rect, 1)
            
            # 绘制图标
            icon_key = f"survivor_{state}"
            icon_rect = pygame.Rect(x + 10, survivor_y + 5, 38, 38)
            
            if self.images.get(icon_key):
                icon = pygame.transform.scale(self.images[icon_key], (38, 38))
                self.screen.blit(icon, (icon_rect.x, icon_rect.y))
            else:
                pygame.draw.rect(self.screen, state_color, icon_rect)
                pygame.draw.rect(self.screen, WHITE, icon_rect, 2)
            
            # 高亮选中的幸存者
            if self.selected_survivor == survivor:
                pygame.draw.rect(self.screen, RADIATION_YELLOW, icon_rect, 3)
            
            # 幸存者名称
            name_color = GRAY if survivor.is_dead else WHITE
            name_text = self.fonts['small'].render(
                f"{survivor.name} ({survivor.age}岁)", 
                True, 
                name_color
            )
            self.screen.blit(name_text, (x + 55, survivor_y + 5))
            
            # 状态条（健康）
            health_bar_width = 120
            health_bar_height = 12
            health_bar_x = x + 55
            health_bar_y = survivor_y + 28
            
            # 背景
            pygame.draw.rect(self.screen, BAR_EMPTY, (health_bar_x, health_bar_y, health_bar_width, health_bar_height))
            
            # 填充
            health_percent = survivor.health / 100
            fill_width = int(health_bar_width * health_percent)
            
            if survivor.health < 30:
                fill_color = BAR_HEALTH_LOW
                if self.warning_flash_visible:
                    pygame.draw.rect(self.screen, RED, (health_bar_x, health_bar_y, fill_width, health_bar_height))
                else:
                    pygame.draw.rect(self.screen, fill_color, (health_bar_x, health_bar_y, fill_width, health_bar_height))
            elif survivor.health < 60:
                fill_color = BAR_HEALTH_MEDIUM
                pygame.draw.rect(self.screen, fill_color, (health_bar_x, health_bar_y, fill_width, health_bar_height))
            else:
                fill_color = BAR_HEALTH_HIGH
                pygame.draw.rect(self.screen, fill_color, (health_bar_x, health_bar_y, fill_width, health_bar_height))
            
            # 边框
            pygame.draw.rect(self.screen, PANEL_BORDER_HIGHLIGHT, (health_bar_x, health_bar_y, health_bar_width, health_bar_height), 1)
            
            # 健康数值
            health_text = self.fonts['small'].render(f"{survivor.health}%", True, LIGHT_GRAY)
            self.screen.blit(health_text, (health_bar_x + health_bar_width + 5, health_bar_y + 1))
            
            # 状态指示（疾病/受伤/探索）
            status_parts = []
            if survivor.diseases:
                status_parts.append("病")
            if survivor.is_injured:
                status_parts.append("伤")
            if survivor.is_exploring:
                status_parts.append("探")
            
            if status_parts:
                status_text = self.fonts['small'].render("/".join(status_parts), True, YELLOW)
                self.screen.blit(status_text, (x + panel_width - 45, survivor_y + 5))
    
    def _render_morale_panel(self):
        """渲染士气面板 - 改进版"""
        x, y = MORALE_PANEL_POS
        # 调整位置，在幸存者面板下方
        y = RESOURCE_PANEL_POS[1] + RESOURCE_PANEL_HEIGHT + 10 + 130 + 10 + 250 + 10
        panel_width = 280
        panel_height = 80
        
        # 背景
        bg_rect = pygame.Rect(x, y, panel_width, panel_height)
        pygame.draw.rect(self.screen, PANEL_BG, bg_rect)
        pygame.draw.rect(self.screen, PANEL_BORDER, bg_rect, 2)
        
        # 标题栏
        header_rect = pygame.Rect(x, y, panel_width, 35)
        pygame.draw.rect(self.screen, HEADER_BG, header_rect)
        pygame.draw.line(self.screen, PANEL_BORDER_HIGHLIGHT, (x, y+35), (x+panel_width, y+35), 2)
        
        # 标题
        title = self.fonts['medium'].render("  队伍士气", True, ASH_GRAY)
        self.screen.blit(title, (x + 5, y + 5))
        
        # 平均士气
        avg_morale = self.game_manager.get_average_morale()
        
        # 士气条
        bar_width = 240
        bar_height = 22
        bar_x = x + 20
        bar_y = y + 48
        
        # 背景
        pygame.draw.rect(self.screen, BAR_EMPTY, (bar_x, bar_y, bar_width, bar_height))
        
        # 填充
        morale_percent = avg_morale / 100
        fill_width = int(bar_width * morale_percent)
        
        if avg_morale < 30:
            fill_color = BAR_MORALE_LOW
            if self.warning_flash_visible:
                pygame.draw.rect(self.screen, RED, (bar_x, bar_y, fill_width, bar_height))
            else:
                pygame.draw.rect(self.screen, fill_color, (bar_x, bar_y, fill_width, bar_height))
        elif avg_morale < 60:
            fill_color = BAR_MORALE_MEDIUM
            pygame.draw.rect(self.screen, fill_color, (bar_x, bar_y, fill_width, bar_height))
        else:
            fill_color = BAR_MORALE_HIGH
            pygame.draw.rect(self.screen, fill_color, (bar_x, bar_y, fill_width, bar_height))
        
        # 边框
        pygame.draw.rect(self.screen, PANEL_BORDER_HIGHLIGHT, (bar_x, bar_y, bar_width, bar_height), 1)
        
        # 数值
        morale_text = self.fonts['small'].render(f"{int(avg_morale)}%", True, WHITE)
        text_x = bar_x + (bar_width - morale_text.get_width()) // 2
        text_y = bar_y + (bar_height - morale_text.get_height()) // 2
        self.screen.blit(morale_text, (text_x, text_y))
        
        # 士气状态描述
        if avg_morale >= 70:
            status_text = "士气高昂"
            status_color = BAR_MORALE_HIGH
        elif avg_morale >= 40:
            status_text = "士气平稳"
            status_color = BAR_MORALE_MEDIUM
        else:
            status_text = "士气低落"
            status_color = BAR_MORALE_LOW
        
        status_surface = self.fonts['small'].render(status_text, True, status_color)
        self.screen.blit(status_surface, (x + panel_width - status_surface.get_width() - 20, y + 8))
    
    def _render_action_buttons(self):
        """渲染操作按钮"""
        # 主操作按钮
        for btn_id in ['explore', 'upgrade', 'heal', 'next_day', 'quit']:
            button = self.buttons[btn_id]
            
            # 检查按钮是否应该禁用
            disabled = False
            if btn_id == 'explore':
                # 检查是否有可用的幸存者
                alive_survivors = self.game_manager.get_alive_survivors()
                available = [s for s in alive_survivors if not s.is_exploring and s.health >= 30]
                disabled = len(available) == 0
            elif btn_id == 'heal':
                # 检查是否有需要治疗的幸存者和药品
                has_medicine = self.game_manager.resource_manager.get_resource('medicine') > 0
                needs_healing = any(
                    s.health < 100 or s.diseases or s.is_injured
                    for s in self.game_manager.get_alive_survivors()
                )
                disabled = not (has_medicine and needs_healing)
            elif btn_id == 'upgrade':
                # 检查是否可以升级
                can_upgrade, _ = self.game_manager.base.can_upgrade(self.game_manager.resource_manager)
                disabled = not can_upgrade
            
            button.disabled = disabled
            button.draw(self.screen)
    
    def _render_message(self):
        """渲染消息"""
        if self.current_message and self.message_timer > 0:
            # 创建半透明背景
            msg_width = 600
            msg_height = 80
            x = (SCREEN_WIDTH - msg_width) // 2
            y = SCREEN_HEIGHT - 150
            
            # 背景
            msg_surface = pygame.Surface((msg_width, msg_height), pygame.SRCALPHA)
            msg_surface.fill((0, 0, 0, 200))
            self.screen.blit(msg_surface, (x, y))
            
            pygame.draw.rect(self.screen, WHITE, (x, y, msg_width, msg_height), 2)
            
            # 消息文本
            lines = self._wrap_text(self.current_message, msg_width - 40)
            line_y = y + 10
            for line in lines[:3]:  # 最多显示3行
                text = self.fonts['small'].render(line, True, WHITE)
                self.screen.blit(text, (x + 20, line_y))
                line_y += 25
    
    def _render_log_button(self):
        """渲染日志按钮"""
        btn_x = SCREEN_WIDTH - 100
        btn_y = 20
        btn_width = 80
        btn_height = 40
        
        # 背景
        pygame.draw.rect(self.screen, PURPLE if self.showing_log else DARK_GRAY, (btn_x, btn_y, btn_width, btn_height))
        pygame.draw.rect(self.screen, WHITE, (btn_x, btn_y, btn_width, btn_height), 2)
        
        # 文本
        text = self.fonts['small'].render("日志 [L]", True, WHITE)
        text_x = btn_x + (btn_width - text.get_width()) // 2
        text_y = btn_y + (btn_height - text.get_height()) // 2
        self.screen.blit(text, (text_x, text_y))
    
    def _render_log_panel(self):
        """渲染日志面板"""
        panel_width = 500
        panel_height = 400
        x = (SCREEN_WIDTH - panel_width) // 2
        y = (SCREEN_HEIGHT - panel_height) // 2
        
        # 背景
        panel_surface = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
        panel_surface.fill((0, 0, 0, 230))
        self.screen.blit(panel_surface, (x, y))
        
        pygame.draw.rect(self.screen, WHITE, (x, y, panel_width, panel_height), 3)
        
        # 标题
        title = self.fonts['large'].render("游戏日志", True, WHITE)
        self.screen.blit(title, (x + 20, y + 10))
        
        # 日志内容
        log_entries = self.game_manager.game_log
        max_lines = (panel_height - 80) // 25
        
        # 计算显示范围
        start_index = max(0, len(log_entries) - max_lines - self.log_scroll_offset)
        end_index = min(len(log_entries), start_index + max_lines)
        
        log_y = y + 60
        for i in range(start_index, end_index):
            entry = log_entries[i]
            text = self.fonts['small'].render(entry, True, LIGHT_GRAY)
            self.screen.blit(text, (x + 20, log_y))
            log_y += 25
    
    def _render_event_panel(self):
        """渲染事件面板"""
        event = self.game_manager.current_event
        if not event:
            return
        
        panel_width = 450
        panel_height = 350
        x = (SCREEN_WIDTH - panel_width) // 2
        y = (SCREEN_HEIGHT - panel_height) // 2
        
        # 背景
        panel_surface = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
        panel_surface.fill((0, 0, 0, 240))
        self.screen.blit(panel_surface, (x, y))
        
        # 事件类型颜色
        type_colors = {
            'positive': GREEN,
            'negative': RED,
            'neutral': GRAY,
            'danger': ORANGE,
            'opportunity': PURPLE
        }
        border_color = type_colors.get(event.event_type, WHITE)
        pygame.draw.rect(self.screen, border_color, (x, y, panel_width, panel_height), 4)
        
        # 尝试绘制事件卡片图片
        card_key = f"event_{event.event_type}"
        if self.images.get(card_key):
            card = pygame.transform.scale(self.images[card_key], (200, 280))
            self.screen.blit(card, (x + 20, y + 35))
        
        # 事件描述
        desc_x = x + 240
        desc_y = y + 35
        
        # 类型标题
        type_titles = {
            'positive': "正面事件",
            'negative': "负面事件",
            'neutral': "中性事件",
            'danger': "危险事件",
            'opportunity': "机会事件"
        }
        type_title = self.fonts['medium'].render(
            type_titles.get(event.event_type, "事件"), 
            True, border_color
        )
        self.screen.blit(type_title, (desc_x, desc_y))
        
        # 描述文本
        desc_lines = self._wrap_text(event.description, panel_width - desc_x + x - 30)
        line_y = desc_y + 40
        for line in desc_lines:
            text = self.fonts['small'].render(line, True, WHITE)
            self.screen.blit(text, (desc_x, line_y))
            line_y += 25
        
        # 渲染选择按钮
        if event.event_type == 'danger':
            self.buttons['event_fight'].draw(self.screen)
            self.buttons['event_hide'].draw(self.screen)
        elif event.event_type == 'opportunity':
            self.buttons['event_investigate'].draw(self.screen)
            self.buttons['event_ignore'].draw(self.screen)
        else:
            self.buttons['event_accept'].draw(self.screen)
            self.buttons['event_reject'].draw(self.screen)
    
    def _render_exploration_menu(self):
        """渲染探索选择菜单"""
        panel_width = 550
        panel_height = 350
        x = (SCREEN_WIDTH - panel_width) // 2
        y = (SCREEN_HEIGHT - panel_height) // 2
        
        # 背景
        panel_surface = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
        panel_surface.fill((0, 0, 0, 240))
        self.screen.blit(panel_surface, (x, y))
        
        pygame.draw.rect(self.screen, NUCLEAR_GREEN, (x, y, panel_width, panel_height), 3)
        
        # 标题
        title = self.fonts['large'].render("选择探索地点", True, WHITE)
        self.screen.blit(title, (x + (panel_width - title.get_width()) // 2, y + 20))
        
        # 提示
        if self.selected_survivor:
            hint = self.fonts['small'].render(
                f"已选择: {self.selected_survivor.name}", 
                True, NUCLEAR_GREEN
            )
        else:
            hint = self.fonts['small'].render(
                "请先在左侧选择一名幸存者", 
                True, YELLOW
            )
        self.screen.blit(hint, (x + (panel_width - hint.get_width()) // 2, y + 60))
        
        # 渲染地点按钮
        for btn in self.exploration_buttons:
            btn.draw(self.screen)
        
        # 取消按钮
        self.buttons['cancel_exploration'].draw(self.screen)
    
    def _render_ending_panel(self):
        """渲染结束面板"""
        ending_type = self.game_manager.ending_type
        ending_name = ENDING_NAMES.get(ending_type, "游戏结束")
        ending_desc = ENDING_DESCRIPTIONS.get(ending_type, "")
        
        # 半透明全屏覆盖
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        self.screen.blit(overlay, (0, 0))
        
        panel_width = 600
        panel_height = 400
        x = (SCREEN_WIDTH - panel_width) // 2
        y = (SCREEN_HEIGHT - panel_height) // 2
        
        # 面板背景
        pygame.draw.rect(self.screen, DARK_GRAY, (x, y, panel_width, panel_height))
        
        # 边框颜色
        border_color = GREEN if ending_type == 'victory' else RED
        pygame.draw.rect(self.screen, border_color, (x, y, panel_width, panel_height), 4)
        
        # 结局标题
        title = self.fonts['title'].render(ending_name, True, border_color)
        self.screen.blit(title, (x + (panel_width - title.get_width()) // 2, y + 40))
        
        # 存活天数
        days_text = self.fonts['medium'].render(
            f"存活天数: {self.game_manager.day}", 
            True, WHITE
        )
        self.screen.blit(days_text, (x + (panel_width - days_text.get_width()) // 2, y + 110))
        
        # 结局描述
        desc_lines = self._wrap_text(ending_desc, panel_width - 80)
        line_y = y + 160
        for line in desc_lines:
            text = self.fonts['small'].render(line, True, LIGHT_GRAY)
            self.screen.blit(text, (x + (panel_width - text.get_width()) // 2, line_y))
            line_y += 30
        
        # 按钮
        self.buttons['restart'].draw(self.screen)
        self.buttons['quit_game'].draw(self.screen)
    
    def _wrap_text(self, text, max_width):
        """
        文本换行
        
        Args:
            text: 文本
            max_width: 最大宽度
        
        Returns:
            list: 换行后的文本行列表
        """
        if not text:
            return []
        
        lines = []
        current_line = ""
        
        for char in text:
            test_line = current_line + char
            test_surface = self.fonts['small'].render(test_line, True, WHITE)
            
            if test_surface.get_width() > max_width and current_line:
                lines.append(current_line)
                current_line = char
            else:
                current_line = test_line
        
        if current_line:
            lines.append(current_line)
        
        return lines
    
    def _show_message(self, message, duration=180):
        """
        显示消息
        
        Args:
            message: 消息文本
            duration: 显示持续时间（帧）
        """
        self.current_message = message
        self.message_timer = duration
    
    def _check_survivor_selection(self, pos):
        """
        检查幸存者选择
        
        Args:
            pos: 点击位置
        """
        x, y = SURVIVOR_PANEL_POS
        start_y = y + 40
        line_height = 45
        
        survivors = self.game_manager.survivors
        for i, survivor in enumerate(survivors[:5]):
            survivor_y = start_y + i * line_height
            survivor_rect = pygame.Rect(x + 10, survivor_y, 230, 35)
            
            if survivor_rect.collidepoint(pos):
                if not survivor.is_dead:
                    self.selected_survivor = survivor
                    self._show_message(f"已选择幸存者: {survivor.name}")
                break
    
    def _start_exploration(self):
        """开始探索"""
        # 检查是否有可用的幸存者
        alive_survivors = self.game_manager.get_alive_survivors()
        available = [s for s in alive_survivors if not s.is_exploring and s.health >= 30]
        
        if not available:
            self._show_message("没有可用的幸存者进行探索！")
            return
        
        # 显示探索选择菜单
        self.showing_exploration_menu = True
        
        # 如果还没有选择幸存者，自动选择第一个可用的
        if not self.selected_survivor or self.selected_survivor not in available:
            self.selected_survivor = available[0]
    
    def _select_exploration_location(self, location):
        """
        选择探索地点
        
        Args:
            location: 地点名称
        """
        if not self.selected_survivor:
            self._show_message("请先选择一名幸存者！")
            return
        
        # 开始探索
        success, result = self.game_manager.start_exploration(self.selected_survivor, location)
        
        if success:
            self._show_message(result)
            self.showing_exploration_menu = False
        else:
            self._show_message(result)
    
    def _cancel_exploration_menu(self):
        """取消探索菜单"""
        self.showing_exploration_menu = False
    
    def _upgrade_base(self):
        """升级基地"""
        success, result = self.game_manager.upgrade_base()
        self._show_message(result)
    
    def _heal_survivor(self):
        """治疗幸存者"""
        if not self.selected_survivor:
            # 自动选择第一个需要治疗的幸存者
            alive_survivors = self.game_manager.get_alive_survivors()
            for survivor in alive_survivors:
                if survivor.health < 100 or survivor.diseases or survivor.is_injured:
                    self.selected_survivor = survivor
                    break
            
            if not self.selected_survivor:
                self._show_message("没有需要治疗的幸存者！")
                return
        
        if self.selected_survivor.is_dead:
            self._show_message("无法治疗已死亡的幸存者！")
            return
        
        # 治疗
        success, result = self.game_manager.heal_survivor(self.selected_survivor)
        self._show_message(result)
    
    def _next_day(self):
        """下一天"""
        if self.game_manager.is_game_over:
            return
        
        # 推进到下一天
        game_over, result = self.game_manager.next_day()
        
        if game_over:
            self.showing_ending = True
            return
        
        # 检查是否有事件
        if self.game_manager.current_event:
            self.showing_event = True
        
        self._show_message(f"第 {self.game_manager.day} 天开始")
    
    def _handle_event_choice(self, choice):
        """
        处理事件选择
        
        Args:
            choice: 选择类型
        """
        event = self.game_manager.current_event
        if not event:
            return
        
        # 准备游戏状态
        game_state = {
            'survivors': self.game_manager.get_alive_survivors(),
            'resource_manager': self.game_manager.resource_manager,
            'base': self.game_manager.base,
            'day': self.game_manager.day
        }
        
        # 应用选择
        result = event.apply_choice(choice, game_state)
        self._show_message(result)
        
        # 清除事件
        self.game_manager.current_event = None
        self.showing_event = False
    
    def _quit_game(self):
        """退出游戏"""
        self.running = False
    
    def _restart_game(self):
        """重新开始游戏"""
        self.game_manager = GameManager()
        self.selected_survivor = None
        self.showing_ending = False
        self.showing_event = False
        self.showing_exploration_menu = False
        self.current_message = ""
        self.message_timer = 0


class Button:
    """按钮类"""
    
    def __init__(self, x, y, width, height, text, font, 
                 color=GRAY, hover_color=LIGHT_GRAY, text_color=WHITE,
                 callback=None):
        """
        初始化按钮
        
        Args:
            x: X坐标
            y: Y坐标
            width: 宽度
            height: 高度
            text: 按钮文本
            font: 字体
            color: 正常颜色
            hover_color: 悬停颜色
            text_color: 文本颜色
            callback: 点击回调函数
        """
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font = font
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.callback = callback
        
        self.is_hovered = False
        self.disabled = False
    
    def draw(self, surface):
        """
        绘制按钮
        
        Args:
            surface: 绘制表面
        """
        # 确定颜色
        if self.disabled:
            color = DARK_GRAY
            text_color = GRAY
        elif self.is_hovered:
            color = self.hover_color
            text_color = self.text_color
        else:
            color = self.color
            text_color = self.text_color
        
        # 绘制背景
        pygame.draw.rect(surface, color, self.rect, border_radius=8)
        pygame.draw.rect(surface, WHITE if not self.disabled else GRAY, self.rect, 2, border_radius=8)
        
        # 绘制文本
        text_surface = self.font.render(self.text, True, text_color)
        text_x = self.rect.x + (self.rect.width - text_surface.get_width()) // 2
        text_y = self.rect.y + (self.rect.height - text_surface.get_height()) // 2
        surface.blit(text_surface, (text_x, text_y))
    
    def check_hover(self, pos):
        """
        检查悬停
        
        Args:
            pos: 鼠标位置
        """
        self.is_hovered = self.rect.collidepoint(pos) and not self.disabled
    
    def check_click(self, pos):
        """
        检查点击
        
        Args:
            pos: 点击位置
        
        Returns:
            bool: 是否点击了按钮
        """
        if self.rect.collidepoint(pos) and not self.disabled:
            if self.callback:
                self.callback()
            return True
        return False
