#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
资源管理系统
"""

from config import (
    INITIAL_RESOURCES, RESOURCE_TYPES, RESOURCE_NAMES,
    BASE_LEVEL_BONUS
)


class ResourceManager:
    """资源管理器"""
    
    def __init__(self):
        """初始化资源管理器"""
        self.resources = INITIAL_RESOURCES.copy()
        self.max_storage = BASE_LEVEL_BONUS[1]['storage']
    
    def get_resource(self, resource_type):
        """
        获取指定资源的数量
        
        Args:
            resource_type: 资源类型 ('food', 'water', 'medicine')
        
        Returns:
            int: 资源数量
        """
        if resource_type not in RESOURCE_TYPES:
            raise ValueError(f"无效的资源类型: {resource_type}")
        return self.resources.get(resource_type, 0)
    
    def add_resource(self, resource_type, amount):
        """
        添加资源
        
        Args:
            resource_type: 资源类型
            amount: 添加数量
        
        Returns:
            tuple: (是否成功, 实际添加数量)
        """
        if resource_type not in RESOURCE_TYPES:
            raise ValueError(f"无效的资源类型: {resource_type}")
        
        if amount <= 0:
            return False, 0
        
        current = self.resources.get(resource_type, 0)
        max_possible = self.max_storage - current
        
        if max_possible <= 0:
            return False, 0
        
        actual_add = min(amount, max_possible)
        self.resources[resource_type] = current + actual_add
        
        return True, actual_add
    
    def consume_resource(self, resource_type, amount):
        """
        消耗资源
        
        Args:
            resource_type: 资源类型
            amount: 消耗数量
        
        Returns:
            bool: 是否成功消耗
        """
        if resource_type not in RESOURCE_TYPES:
            raise ValueError(f"无效的资源类型: {resource_type}")
        
        if amount <= 0:
            return False
        
        current = self.resources.get(resource_type, 0)
        if current < amount:
            return False
        
        self.resources[resource_type] = current - amount
        return True
    
    def has_enough(self, resource_type, amount):
        """
        检查是否有足够的资源
        
        Args:
            resource_type: 资源类型
            amount: 需要的数量
        
        Returns:
            bool: 是否足够
        """
        if resource_type not in RESOURCE_TYPES:
            return False
        return self.resources.get(resource_type, 0) >= amount
    
    def update_storage_limit(self, base_level):
        """
        根据基地等级更新存储上限
        
        Args:
            base_level: 基地等级
        """
        if base_level in BASE_LEVEL_BONUS:
            self.max_storage = BASE_LEVEL_BONUS[base_level]['storage']
    
    def get_resource_name(self, resource_type):
        """
        获取资源名称
        
        Args:
            resource_type: 资源类型
        
        Returns:
            str: 资源名称
        """
        return RESOURCE_NAMES.get(resource_type, resource_type)
    
    def get_all_resources(self):
        """
        获取所有资源的副本
        
        Returns:
            dict: 资源字典
        """
        return self.resources.copy()
    
    def get_storage_percentage(self, resource_type):
        """
        获取资源存储百分比
        
        Args:
            resource_type: 资源类型
        
        Returns:
            float: 存储百分比 (0-1)
        """
        if resource_type not in RESOURCE_TYPES:
            return 0.0
        
        current = self.resources.get(resource_type, 0)
        if self.max_storage <= 0:
            return 0.0
        
        return min(1.0, current / self.max_storage)
    
    def is_low(self, resource_type, threshold=0.2):
        """
        检查资源是否不足
        
        Args:
            resource_type: 资源类型
            threshold: 不足阈值 (默认20%)
        
        Returns:
            bool: 是否不足
        """
        return self.get_storage_percentage(resource_type) < threshold
    
    def is_critical(self, resource_type, threshold=0.1):
        """
        检查资源是否危急
        
        Args:
            resource_type: 资源类型
            threshold: 危急阈值 (默认10%)
        
        Returns:
            bool: 是否危急
        """
        return self.get_storage_percentage(resource_type) < threshold
    
    def __str__(self):
        """字符串表示"""
        parts = [f"{RESOURCE_NAMES.get(r, r)}: {self.resources[r]}/{self.max_storage}" 
                for r in RESOURCE_TYPES]
        return " | ".join(parts)
    
    def __repr__(self):
        """调试表示"""
        return self.__str__()
