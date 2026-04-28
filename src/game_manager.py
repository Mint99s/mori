#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
游戏管理器 - 处理每日结算和结局系统
"""

import random
from config import (
    DAILY_CONSUMPTION, VICTORY_DAYS,
    ENDING_TYPES, ENDING_NAMES, ENDING_DESCRIPTIONS,
    MAX_SURVIVORS, INITIAL_SURVIVORS,
    MORALE_LOW_THRESHOLD, HEALTH_LOW_THRESHOLD,
    RESOURCE_TYPES, INITIAL_MORALE
)
from survivor import Survivor
from resources import ResourceManager
from base import Base
from exploration import Exploration
from events import RandomEvent


class GameManager:
    """游戏管理器"""
    
    def __init__(self):
        """初始化游戏管理器"""
        self.day = 1
        self.is_game_over = False
        self.ending_type = None
        self.ending_description = ""
        
        # 游戏组件
        self.survivors = []
        self.resource_manager = ResourceManager()
        self.base = Base()
        
        # 当前进行的探索
        self.active_explorations = []
        
        # 当前事件
        self.current_event = None
        
        # 游戏日志
        self.game_log = []
        
        # 初始化游戏
        self._initialize_game()
    
    def _initialize_game(self):
        """初始化游戏状态"""
        # 创建初始幸存者
        for _ in range(INITIAL_SURVIVORS):
            survivor = Survivor()
            self.survivors.append(survivor)
        
        # 初始化资源存储上限
        self.resource_manager.update_storage_limit(self.base.level)
        
        # 添加初始日志
        self.add_log("游戏开始！核战争已经结束，你们是少数的幸存者。")
        self.add_log(f"当前有 {len(self.survivors)} 名幸存者，需要在这片废土上生存下去。")
    
    def add_log(self, message):
        """
        添加游戏日志
        
        Args:
            message: 日志消息
        """
        timestamp = f"[第 {self.day} 天]"
        self.game_log.append(f"{timestamp} {message}")
        
        # 限制日志长度
        if len(self.game_log) > 100:
            self.game_log = self.game_log[-50:]
    
    def get_alive_survivors(self):
        """
        获取存活的幸存者
        
        Returns:
            list: 存活的幸存者列表
        """
        return [s for s in self.survivors if not s.is_dead]
    
    def next_day(self):
        """
        推进到下一天
        
        Returns:
            tuple: (是否游戏结束, 结果描述)
        """
        if self.is_game_over:
            return True, "游戏已结束"
        
        self.day += 1
        self.add_log(f"========== 第 {self.day} 天开始 ==========")
        
        # 处理探索
        self._process_explorations()
        
        # 每日资源消耗
        consumption_result = self._process_daily_consumption()
        if consumption_result:
            self.add_log(consumption_result)
        
        # 更新幸存者状态
        self._update_survivors()
        
        # 随机事件
        self._generate_random_event()
        
        # 检查游戏结束条件
        game_over, ending = self._check_game_ending()
        if game_over:
            self.is_game_over = True
            self.ending_type = ending
            self.ending_description = ENDING_DESCRIPTIONS.get(ending, "游戏结束")
            return True, self.ending_description
        
        # 检查胜利条件
        if self.day >= VICTORY_DAYS:
            self.is_game_over = True
            self.ending_type = 'victory'
            self.ending_description = ENDING_DESCRIPTIONS['victory']
            return True, self.ending_description
        
        return False, f"第 {self.day} 天开始"
    
    def _process_explorations(self):
        """处理正在进行的探索"""
        completed_explorations = []
        
        for exploration in self.active_explorations:
            is_complete, result = exploration.progress_day()
            self.add_log(result)
            
            if is_complete:
                completed_explorations.append(exploration)
                
                # 添加探索奖励
                if exploration.rewards:
                    for resource_type, amount in exploration.rewards.items():
                        if amount > 0:
                            success, actual = self.resource_manager.add_resource(resource_type, amount)
                            if success:
                                from config import RESOURCE_NAMES
                                self.add_log(f"获得 {RESOURCE_NAMES.get(resource_type, resource_type)}: +{actual}")
        
        # 移除已完成的探索
        for exploration in completed_explorations:
            self.active_explorations.remove(exploration)
            exploration.survivor.is_exploring = False
    
    def _process_daily_consumption(self):
        """
        处理每日资源消耗
        
        Returns:
            str: 消耗描述
        """
        alive_survivors = self.get_alive_survivors()
        if not alive_survivors:
            return "没有幸存者需要消耗资源"
        
        consumption_parts = []
        
        # 计算每人消耗量
        for resource_type, per_person in DAILY_CONSUMPTION.items():
            if per_person <= 0:
                continue
            
            total_needed = per_person * len(alive_survivors)
            available = self.resource_manager.get_resource(resource_type)
            
            if available >= total_needed:
                # 足够供应
                self.resource_manager.consume_resource(resource_type, total_needed)
                from config import RESOURCE_NAMES
                consumption_parts.append(
                    f"{RESOURCE_NAMES.get(resource_type, resource_type)}: -{total_needed}"
                )
            else:
                # 资源不足
                from config import RESOURCE_NAMES
                consumption_parts.append(
                    f"{RESOURCE_NAMES.get(resource_type, resource_type)} 不足！需要 {total_needed}，只有 {available}"
                )
        
        return "每日消耗: " + ", ".join(consumption_parts) if consumption_parts else ""
    
    def _update_survivors(self):
        """更新所有幸存者状态"""
        alive_survivors = self.get_alive_survivors()
        
        # 检查资源供应情况
        food_available = self.resource_manager.get_resource('food')
        water_available = self.resource_manager.get_resource('water')
        
        food_per_person = food_available // len(alive_survivors) if alive_survivors else 0
        water_per_person = water_available // len(alive_survivors) if alive_survivors else 0
        
        # 获取基地舒适度
        base_comfort = self.base.get_comfort()
        
        for survivor in alive_survivors:
            if survivor.is_exploring:
                # 探索中的幸存者消耗更多
                survivor.update_daily(
                    food_eaten=max(0, food_per_person - 1),
                    water_drunk=max(0, water_per_person - 1),
                    base_comfort=0
                )
            else:
                survivor.update_daily(
                    food_eaten=food_per_person,
                    water_drunk=water_per_person,
                    base_comfort=base_comfort
                )
            
            # 检查是否死亡
            if survivor.is_dead:
                self.add_log(f"幸存者 {survivor.name} 已经死亡...")
        
        # 移除死亡的幸存者（保留记录）
        # 不实际移除，只是标记死亡
    
    def _generate_random_event(self):
        """生成随机事件"""
        # 每天有65%概率发生事件 - 增加事件频率让游戏更紧张
        event_chance = 0.65
        
        # 随着天数增加，事件概率也增加
        if self.day > 30:
            event_chance = 0.75
        if self.day > 60:
            event_chance = 0.85
        
        if random.random() < event_chance:
            event = RandomEvent()
            
            # 准备游戏状态
            game_state = {
                'survivors': self.get_alive_survivors(),
                'resource_manager': self.resource_manager,
                'base': self.base,
                'day': self.day
            }
            
            event.generate_consequences(game_state)
            self.current_event = event
            self.add_log(f"事件: {event.description}")
    
    def _check_game_ending(self):
        """
        检查游戏结束条件
        
        Returns:
            tuple: (是否结束, 结束类型)
        """
        alive_survivors = self.get_alive_survivors()
        
        # 所有幸存者死亡
        if not alive_survivors:
            return True, 'all_dead'
        
        # 检查资源耗尽
        food = self.resource_manager.get_resource('food')
        water = self.resource_manager.get_resource('water')
        
        # 连续多天资源不足可能导致结束
        if food <= 0 and water <= 0:
            # 检查是否有幸存者还能撑过
            for survivor in alive_survivors:
                if survivor.hunger > 80 or survivor.thirst > 80:
                    if survivor.health < HEALTH_LOW_THRESHOLD:
                        # 可能导致大规模死亡
                        if len(alive_survivors) < 2:
                            if survivor.hunger > survivor.thirst:
                                return True, 'starvation'
                            else:
                                return True, 'dehydration'
        
        # 基地被摧毁
        if self.base.health <= 0:
            return True, 'base_destroyed'
        
        # 士气崩溃
        avg_morale = sum(s.morale for s in alive_survivors) / len(alive_survivors)
        if avg_morale < MORALE_LOW_THRESHOLD:
            # 低士气持续一段时间可能导致结束
            if random.random() < 0.1:  # 每天10%概率因士气崩溃结束
                return True, 'low_morale'
        
        # 疾病爆发
        total_diseases = sum(len(s.diseases) for s in alive_survivors)
        if total_diseases >= len(alive_survivors) * 2:
            # 严重疾病爆发
            if self.resource_manager.get_resource('medicine') <= 0:
                return True, 'disease'
        
        return False, None
    
    def start_exploration(self, survivor, location=None):
        """
        开始探索
        
        Args:
            survivor: 要派出探索的幸存者
            location: 探索地点
        
        Returns:
            tuple: (是否成功, 结果描述)
        """
        if survivor.is_dead:
            return False, "幸存者已死亡"
        
        if survivor.is_exploring:
            return False, "幸存者已在探索中"
        
        if survivor.health < HEALTH_LOW_THRESHOLD:
            return False, "幸存者健康状况太差，无法探索"
        
        exploration = Exploration(survivor, location)
        self.active_explorations.append(exploration)
        survivor.is_exploring = True
        
        self.add_log(f"{survivor.name} 出发探索 {exploration.location}，预计需要 {exploration.days_required} 天")
        
        return True, f"探索开始: {exploration.location}"
    
    def heal_survivor(self, survivor, medicine_amount=None):
        """
        治疗幸存者
        
        Args:
            survivor: 要治疗的幸存者
            medicine_amount: 要使用的药品数量，如果为None则自动计算
        
        Returns:
            tuple: (是否成功, 结果描述)
        """
        if survivor.is_dead:
            return False, "幸存者已死亡"
        
        # 检查是否需要治疗
        if survivor.health >= 100 and not survivor.diseases and not survivor.is_injured:
            return False, "幸存者状态良好，无需治疗"
        
        # 计算需要的药品
        if medicine_amount is None:
            # 自动计算需要的药品
            needed = 0
            for disease in survivor.diseases:
                from config import DISEASE_MEDICINE_COST
                needed += DISEASE_MEDICINE_COST.get(disease, 3)
            
            if survivor.health < 100:
                needed += max(1, (100 - survivor.health) // 10)
            
            if survivor.is_injured:
                needed += 2
            
            medicine_amount = needed
        
        # 检查药品是否足够
        if not self.resource_manager.has_enough('medicine', medicine_amount):
            return False, f"药品不足，需要 {medicine_amount}，只有 {self.resource_manager.get_resource('medicine')}"
        
        # 使用药品
        self.resource_manager.consume_resource('medicine', medicine_amount)
        
        # 治疗
        healed, remaining = survivor.heal(medicine_amount)
        
        result_parts = []
        if healed:
            result_parts.append(f"使用 {medicine_amount} 药品治疗 {survivor.name}")
            if survivor.diseases:
                result_parts.append(f"仍患有疾病: {', '.join(survivor.diseases)}")
            else:
                result_parts.append("所有疾病已治愈")
            
            self.add_log(f"治疗 {survivor.name}: 使用 {medicine_amount} 药品")
        else:
            result_parts.append("治疗失败")
        
        return healed, " | ".join(result_parts)
    
    def upgrade_base(self):
        """
        升级基地
        
        Returns:
            tuple: (是否成功, 结果描述)
        """
        success, result = self.base.upgrade(self.resource_manager)
        
        if success:
            self.add_log(f"基地升级: {result}")
            # 更新资源存储上限
            self.resource_manager.update_storage_limit(self.base.level)
        
        return success, result
    
    def get_average_morale(self):
        """
        获取平均士气
        
        Returns:
            float: 平均士气值
        """
        alive_survivors = self.get_alive_survivors()
        if not alive_survivors:
            return 0.0
        return sum(s.morale for s in alive_survivors) / len(alive_survivors)
    
    def get_game_state(self):
        """
        获取游戏状态摘要
        
        Returns:
            dict: 游戏状态字典
        """
        alive_survivors = self.get_alive_survivors()
        
        return {
            'day': self.day,
            'is_game_over': self.is_game_over,
            'ending_type': self.ending_type,
            'ending_name': ENDING_NAMES.get(self.ending_type, ""),
            'ending_description': self.ending_description,
            'survivors_count': len(alive_survivors),
            'total_survivors': len(self.survivors),
            'average_morale': self.get_average_morale(),
            'base_level': self.base.level,
            'base_health': self.base.health,
            'active_explorations': len(self.active_explorations),
            'has_current_event': self.current_event is not None
        }
    
    def get_resources_status(self):
        """
        获取资源状态
        
        Returns:
            dict: 资源状态字典
        """
        status = {}
        for resource_type in RESOURCE_TYPES:
            amount = self.resource_manager.get_resource(resource_type)
            percentage = self.resource_manager.get_storage_percentage(resource_type)
            is_low = self.resource_manager.is_low(resource_type)
            is_critical = self.resource_manager.is_critical(resource_type)
            
            from config import RESOURCE_NAMES
            status[resource_type] = {
                'name': RESOURCE_NAMES.get(resource_type, resource_type),
                'amount': amount,
                'max': self.resource_manager.max_storage,
                'percentage': percentage,
                'is_low': is_low,
                'is_critical': is_critical
            }
        
        return status
