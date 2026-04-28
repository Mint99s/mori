#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
基地管理系统
"""

from config import (
    INITIAL_BASE_LEVEL, MAX_BASE_LEVEL,
    BASE_UPGRADE_COST, BASE_LEVEL_BONUS
)


class Base:
    """基地类"""
    
    def __init__(self):
        """初始化基地"""
        self.level = INITIAL_BASE_LEVEL
        self.name = "幸存者避难所"
        self.health = 100  # 基地健康度
        self.max_health = 100
        
        # 设施
        self.facilities = {
            '医疗站': False,
            '仓库': False,
            '防御工事': False,
            '净化装置': False,
            '温室': False
        }
    
    def get_upgrade_cost(self):
        """
        获取升级到下一级的资源消耗
        
        Returns:
            dict: 升级所需资源，如果已达最高级返回None
        """
        next_level = self.level + 1
        if next_level > MAX_BASE_LEVEL:
            return None
        return BASE_UPGRADE_COST.get(next_level, None)
    
    def can_upgrade(self, resource_manager):
        """
        检查是否可以升级
        
        Args:
            resource_manager: 资源管理器
        
        Returns:
            tuple: (是否可以升级, 原因描述)
        """
        if self.level >= MAX_BASE_LEVEL:
            return False, "基地已达最高等级"
        
        cost = self.get_upgrade_cost()
        if not cost:
            return False, "无法获取升级信息"
        
        for resource_type, amount in cost.items():
            if not resource_manager.has_enough(resource_type, amount):
                return False, f"{resource_manager.get_resource_name(resource_type)}不足"
        
        return True, "可以升级"
    
    def upgrade(self, resource_manager):
        """
        升级基地
        
        Args:
            resource_manager: 资源管理器
        
        Returns:
            tuple: (是否成功, 结果描述)
        """
        can_upgrade, reason = self.can_upgrade(resource_manager)
        if not can_upgrade:
            return False, reason
        
        cost = self.get_upgrade_cost()
        if not cost:
            return False, "升级失败"
        
        # 消耗资源
        for resource_type, amount in cost.items():
            resource_manager.consume_resource(resource_type, amount)
        
        # 升级
        self.level += 1
        
        # 更新资源存储上限
        resource_manager.update_storage_limit(self.level)
        
        return True, f"基地成功升级到 {self.level} 级！"
    
    def get_defense(self):
        """
        获取基地防御力
        
        Returns:
            int: 防御力
        """
        base_defense = BASE_LEVEL_BONUS[self.level]['defense']
        if self.facilities.get('防御工事', False):
            base_defense += 20
        return base_defense
    
    def get_comfort(self):
        """
        获取基地舒适度
        
        Returns:
            int: 舒适度
        """
        base_comfort = BASE_LEVEL_BONUS[self.level]['comfort']
        if self.facilities.get('医疗站', False):
            base_comfort += 5
        if self.facilities.get('温室', False):
            base_comfort += 3
        return base_comfort
    
    def get_storage_bonus(self):
        """
        获取存储加成
        
        Returns:
            int: 存储容量
        """
        storage = BASE_LEVEL_BONUS[self.level]['storage']
        if self.facilities.get('仓库', False):
            storage += 50
        return storage
    
    def take_damage(self, amount):
        """
        基地受到伤害
        
        Args:
            amount: 伤害值
        """
        self.health = max(0, self.health - amount)
    
    def repair(self, resource_manager):
        """
        修复基地
        
        Args:
            resource_manager: 资源管理器
        
        Returns:
            tuple: (是否成功, 结果描述)
        """
        if self.health >= self.max_health:
            return False, "基地已经完好"
        
        # 修复需要消耗资源
        repair_cost = {
            'food': 5,
            'water': 3,
            'medicine': 2
        }
        
        for resource_type, amount in repair_cost.items():
            if not resource_manager.has_enough(resource_type, amount):
                return False, f"{resource_manager.get_resource_name(resource_type)}不足"
        
        # 消耗资源
        for resource_type, amount in repair_cost.items():
            resource_manager.consume_resource(resource_type, amount)
        
        # 修复
        self.health = min(self.max_health, self.health + 30)
        
        return True, f"基地修复成功，当前健康度: {self.health}%"
    
    def build_facility(self, facility_name, resource_manager):
        """
        建造设施
        
        Args:
            facility_name: 设施名称
            resource_manager: 资源管理器
        
        Returns:
            tuple: (是否成功, 结果描述)
        """
        if facility_name not in self.facilities:
            return False, f"未知的设施: {facility_name}"
        
        if self.facilities.get(facility_name, False):
            return False, f"{facility_name} 已经建造"
        
        # 设施建造成本
        facility_costs = {
            '医疗站': {'food': 20, 'water': 10, 'medicine': 15},
            '仓库': {'food': 25, 'water': 15, 'medicine': 5},
            '防御工事': {'food': 15, 'water': 10, 'medicine': 0},
            '净化装置': {'food': 10, 'water': 30, 'medicine': 10},
            '温室': {'food': 30, 'water': 20, 'medicine': 5}
        }
        
        cost = facility_costs.get(facility_name, {})
        
        # 检查资源
        for resource_type, amount in cost.items():
            if amount > 0 and not resource_manager.has_enough(resource_type, amount):
                return False, f"{resource_manager.get_resource_name(resource_type)}不足"
        
        # 消耗资源
        for resource_type, amount in cost.items():
            if amount > 0:
                resource_manager.consume_resource(resource_type, amount)
        
        # 建造
        self.facilities[facility_name] = True
        
        # 更新存储上限（如果建造了仓库）
        if facility_name == '仓库':
            resource_manager.update_storage_limit(self.level)
        
        return True, f"{facility_name} 建造成功！"
    
    def get_level_description(self):
        """
        获取基地等级描述
        
        Returns:
            str: 等级描述
        """
        descriptions = {
            1: "简陋的庇护所，只能提供基本的遮风挡雨。",
            2: "经过加固的避难所，有了基本的防御能力。",
            3: "设施完善的基地，可以容纳更多幸存者。",
            4: "坚固的堡垒，在废土上是安全的象征。",
            5: "近乎完美的基地，是废土上的希望之光。"
        }
        return descriptions.get(self.level, "未知等级")
    
    def get_status_text(self):
        """
        获取基地状态文本
        
        Returns:
            str: 状态描述
        """
        status_parts = [
            f"等级: {self.level}/{MAX_BASE_LEVEL}",
            f"健康度: {self.health}%",
            f"防御力: {self.get_defense()}",
            f"舒适度: {self.get_comfort()}"
        ]
        
        # 已建造的设施
        built_facilities = [name for name, built in self.facilities.items() if built]
        if built_facilities:
            status_parts.append(f"设施: {', '.join(built_facilities)}")
        
        return " | ".join(status_parts)
    
    def __str__(self):
        """字符串表示"""
        return f"{self.name} (等级 {self.level})"
    
    def __repr__(self):
        """调试表示"""
        return self.__str__()
