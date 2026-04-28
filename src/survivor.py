#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
幸存者类定义
"""

import random
from config import (
    INITIAL_HEALTH, MAX_HEALTH, MIN_HEALTH,
    INITIAL_MORALE, MAX_MORALE, MIN_MORALE,
    SURVIVOR_NAMES, SURVIVOR_SKILLS, SKILL_NAMES,
    DISEASE_NAMES, DISEASE_DAMAGE, DISEASE_MEDICINE_COST,
    HEALTH_LOW_THRESHOLD
)


class Survivor:
    """幸存者类"""
    
    def __init__(self, name=None, age=None, skills=None):
        """
        初始化幸存者
        
        Args:
            name: 名字，随机生成
            age: 年龄，随机生成
            skills: 技能列表，随机生成
        """
        self.name = name if name else self._generate_name()
        self.age = age if age else random.randint(18, 60)
        self.skills = skills if skills else self._generate_skills()
        
        # 状态属性
        self.health = INITIAL_HEALTH
        self.morale = INITIAL_MORALE
        self.hunger = 0  # 饥饿程度 0-100
        self.thirst = 0  # 口渴程度 0-100
        
        # 疾病状态
        self.diseases = []  # 当前患有疾病列表
        self.is_injured = False
        self.is_dead = False
        
        # 探索状态
        self.is_exploring = False
        self.exploration_days_left = 0
        
        # 图像引用
        self.image = None
        self.icon = None
    
    def _generate_name(self):
        """随机生成名字"""
        return random.choice(SURVIVOR_NAMES)
    
    def _generate_skills(self):
        """随机生成技能"""
        # 随机选择1-3个技能
        num_skills = random.randint(1, 3)
        available_skills = SURVIVOR_SKILLS.copy()
        skills = {}
        
        for _ in range(num_skills):
            if available_skills:
                skill = random.choice(available_skills)
                available_skills.remove(skill)
                # 技能等级 1-5
                skills[skill] = random.randint(1, 5)
        
        return skills
    
    def update_daily(self, food_eaten, water_drunk, base_comfort=0):
        """
        每日更新幸存者状态
        
        Args:
            food_eaten: 今天吃的食物量
            water_drunk: 今天喝的水量
            base_comfort: 基地舒适度加成
        """
        if self.is_dead:
            return
        
        # 处理饥饿和口渴
        if food_eaten <= 0:
            self.hunger = min(100, self.hunger + 20)
        else:
            self.hunger = max(0, self.hunger - 30)
        
        if water_drunk <= 0:
            self.thirst = min(100, self.thirst + 25)
        else:
            self.thirst = max(0, self.thirst - 30)
        
        # 饥饿和口渴影响健康
        health_change = 0
        if self.hunger > 50:
            health_change -= (self.hunger - 50) // 10
        if self.thirst > 50:
            health_change -= (self.thirst - 50) // 8
        
        # 疾病影响健康
        for disease in self.diseases:
            health_change -= DISEASE_DAMAGE.get(disease, 3)
        
        # 应用健康变化
        self.health = max(MIN_HEALTH, min(MAX_HEALTH, self.health + health_change))
        
        # 更新士气
        morale_change = 0
        if self.hunger < 30 and self.thirst < 30:
            morale_change += 5
        elif self.hunger > 70 or self.thirst > 70:
            morale_change -= 10
        
        if self.health < HEALTH_LOW_THRESHOLD:
            morale_change -= 8
        
        if self.diseases:
            morale_change -= 5
        
        # 基地舒适度加成
        morale_change += base_comfort // 5
        
        self.morale = max(MIN_MORALE, min(MAX_MORALE, self.morale + morale_change))
        
        # 检查是否死亡
        if self.health <= MIN_HEALTH:
            self.is_dead = True
    
    def eat(self, amount):
        """
        吃食物
        
        Args:
            amount: 食物量
        Returns:
            bool: 是否成功进食
        """
        if self.is_dead:
            return False
        # 进食会在update_daily中处理
        return True
    
    def drink(self, amount):
        """
        喝水
        
        Args:
            amount: 水量
        Returns:
            bool: 是否成功喝水
        """
        if self.is_dead:
            return False
        # 喝水会在update_daily中处理
        return True
    
    def heal(self, medicine_amount):
        """
        治疗
        
        Args:
            medicine_amount: 使用的药品量
        Returns:
            tuple: (是否成功, 剩余药品需求)
        """
        if self.is_dead:
            return False, medicine_amount
        
        remaining = medicine_amount
        healed = False
        
        # 治疗疾病
        if self.diseases:
            # 优先治疗伤害最大的疾病
            self.diseases.sort(key=lambda d: DISEASE_DAMAGE.get(d, 3), reverse=True)
            disease_to_heal = self.diseases[0]
            cost = DISEASE_MEDICINE_COST.get(disease_to_heal, 3)
            
            if remaining >= cost:
                self.diseases.remove(disease_to_heal)
                remaining -= cost
                healed = True
        
        # 恢复健康
        if remaining > 0 and self.health < MAX_HEALTH:
            health_restore = min(remaining * 5, MAX_HEALTH - self.health)
            self.health += health_restore
            remaining -= health_restore // 5
            healed = True
        
        # 恢复受伤状态
        if self.is_injured and remaining > 0:
            self.is_injured = False
            healed = True
        
        return healed, remaining
    
    def contract_disease(self):
        """
        感染疾病
        
        Returns:
            str: 感染的疾病名称
        """
        if self.is_dead:
            return None
        
        # 检查是否已经感染过该疾病
        available_diseases = [d for d in DISEASE_NAMES if d not in self.diseases]
        if available_diseases:
            disease = random.choice(available_diseases)
            self.diseases.append(disease)
            return disease
        return None
    
    def take_damage(self, amount):
        """
        受到伤害
        
        Args:
            amount: 伤害值
        """
        if self.is_dead:
            return
        
        self.health = max(MIN_HEALTH, self.health - amount)
        if amount > 10:
            self.is_injured = True
        
        if self.health <= MIN_HEALTH:
            self.is_dead = True
    
    def improve_morale(self, amount):
        """
        提升士气
        
        Args:
            amount: 提升量
        """
        if self.is_dead:
            return
        self.morale = min(MAX_MORALE, self.morale + amount)
    
    def reduce_morale(self, amount):
        """
        降低士气
        
        Args:
            amount: 降低量
        """
        if self.is_dead:
            return
        self.morale = max(MIN_MORALE, self.morale - amount)
    
    def get_skill_level(self, skill_name):
        """
        获取技能等级
        
        Args:
            skill_name: 技能名称
        
        Returns:
            int: 技能等级，0表示没有该技能
        """
        return self.skills.get(skill_name, 0)
    
    def get_status_text(self):
        """
        获取状态文本描述
        
        Returns:
            str: 状态描述
        """
        if self.is_dead:
            return "已死亡"
        
        status_parts = []
        
        # 健康状态
        if self.health >= 80:
            status_parts.append("健康")
        elif self.health >= 50:
            status_parts.append("虚弱")
        elif self.health >= 30:
            status_parts.append("受伤")
        else:
            status_parts.append("濒死")
        
        # 饥饿状态
        if self.hunger >= 80:
            status_parts.append("极度饥饿")
        elif self.hunger >= 50:
            status_parts.append("饥饿")
        
        # 口渴状态
        if self.thirst >= 80:
            status_parts.append("极度口渴")
        elif self.thirst >= 50:
            status_parts.append("口渴")
        
        # 疾病状态
        if self.diseases:
            status_parts.append("患病: " + ", ".join(self.diseases))
        
        if self.is_injured:
            status_parts.append("受伤")
        
        return " | ".join(status_parts) if status_parts else "良好"
    
    def __str__(self):
        """字符串表示"""
        return f"{self.name} ({self.age}岁) - 健康: {self.health}, 士气: {self.morale}"
    
    def __repr__(self):
        """调试表示"""
        return self.__str__()
