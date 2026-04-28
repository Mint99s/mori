#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
探索系统
"""

import random
from config import (
    EXPLORATION_OUTCOMES, EXPLORATION_NAMES,
    EXPLORATION_REWARDS, EXPLORATION_RISK,
    EXPLORATION_LOCATIONS, SKILL_NAMES
)


class Exploration:
    """探索类"""
    
    def __init__(self, survivor, location=None):
        """
        初始化探索
        
        Args:
            survivor: 探索的幸存者
            location: 探索地点
        """
        self.survivor = survivor
        self.location = location if location else random.choice(EXPLORATION_LOCATIONS)
        self.days_required = random.randint(1, 3)
        self.days_remaining = self.days_required
        self.is_complete = False
        self.outcome = None
        self.rewards = None
        self.damage_taken = 0
    
    def progress_day(self):
        """
        推进一天探索
        
        Returns:
            tuple: (是否完成, 结果描述)
        """
        if self.is_complete:
            return True, "探索已完成"
        
        self.days_remaining -= 1
        
        if self.days_remaining <= 0:
            self._resolve_exploration()
            return True, self._get_result_description()
        
        return False, f"探索进行中，剩余 {self.days_remaining} 天"
    
    def _resolve_exploration(self):
        """解析探索结果"""
        # 计算探索成功率修正
        search_skill = self.survivor.get_skill_level('搜索')
        combat_skill = self.survivor.get_skill_level('战斗')
        stealth_skill = self.survivor.get_skill_level('潜行')
        
        # 技能加成
        success_bonus = (search_skill * 0.05) + (stealth_skill * 0.03)
        risk_reduction = (combat_skill * 0.05) + (stealth_skill * 0.04)
        
        # 随机结果
        outcome_weights = {
            'success': 0.2 + success_bonus,
            'partial_success': 0.3 + success_bonus * 0.5,
            'failure': 0.25,
            'danger': 0.15 - risk_reduction,
            'nothing': 0.1
        }
        
        # 归一化权重
        total = sum(outcome_weights.values())
        normalized_weights = {k: v/total for k, v in outcome_weights.items()}
        
        # 选择结果
        rand_val = random.random()
        cumulative = 0.0
        for outcome, weight in normalized_weights.items():
            cumulative += weight
            if rand_val <= cumulative:
                self.outcome = outcome
                break
        
        if self.outcome is None:
            self.outcome = 'nothing'
        
        # 计算奖励
        self.rewards = self._calculate_rewards()
        
        # 计算伤害
        self._calculate_damage(risk_reduction)
    
    def _calculate_rewards(self):
        """
        计算探索奖励
        
        Returns:
            dict: 奖励字典
        """
        if self.outcome not in EXPLORATION_REWARDS:
            return {'food': 0, 'water': 0, 'medicine': 0}
        
        reward_ranges = EXPLORATION_REWARDS[self.outcome]
        rewards = {}
        
        for resource_type, (min_val, max_val) in reward_ranges.items():
            if min_val == 0 and max_val == 0:
                rewards[resource_type] = 0
            else:
                # 技能加成
                skill_bonus = self.survivor.get_skill_level('搜索') * 0.1
                base_amount = random.randint(min_val, max_val)
                final_amount = int(base_amount * (1 + skill_bonus))
                rewards[resource_type] = final_amount
        
        return rewards
    
    def _calculate_damage(self, risk_reduction):
        """
        计算探索伤害
        
        Args:
            risk_reduction: 风险降低系数
        """
        if self.outcome not in EXPLORATION_RISK:
            self.damage_taken = 0
            return
        
        base_risk = EXPLORATION_RISK[self.outcome]
        actual_risk = max(0, base_risk - risk_reduction)
        
        if random.random() < actual_risk:
            # 受到伤害
            base_damage = {
                'success': 5,
                'partial_success': 10,
                'failure': 15,
                'danger': 25,
                'nothing': 5
            }
            
            combat_skill = self.survivor.get_skill_level('战斗')
            damage_reduction = combat_skill * 2
            
            self.damage_taken = max(1, base_damage.get(self.outcome, 10) - damage_reduction)
            
            # 应用伤害
            self.survivor.take_damage(self.damage_taken)
            
            # 可能感染疾病
            if random.random() < 0.3:
                self.survivor.contract_disease()
        else:
            self.damage_taken = 0
    
    def _get_result_description(self):
        """
        获取结果描述
        
        Returns:
            str: 结果描述
        """
        if not self.is_complete and self.days_remaining > 0:
            return f"正在探索 {self.location}，还需 {self.days_remaining} 天"
        
        outcome_name = EXPLORATION_NAMES.get(self.outcome, "未知结果")
        description = f"探索 {self.location} 结果: {outcome_name}\n"
        
        if self.rewards:
            reward_parts = []
            for resource_type, amount in self.rewards.items():
                if amount > 0:
                    from config import RESOURCE_NAMES
                    reward_parts.append(f"{RESOURCE_NAMES.get(resource_type, resource_type)}: +{amount}")
            if reward_parts:
                description += "获得: " + ", ".join(reward_parts) + "\n"
        
        if self.damage_taken > 0:
            description += f"受到伤害: -{self.damage_taken} 生命值\n"
        
        if self.survivor.diseases:
            description += f"感染疾病: {', '.join(self.survivor.diseases)}\n"
        
        return description
    
    def get_rewards(self):
        """
        获取探索奖励
        
        Returns:
            dict: 奖励字典
        """
        return self.rewards.copy() if self.rewards else {}
    
    def __str__(self):
        """字符串表示"""
        status = "完成" if self.is_complete else f"进行中 ({self.days_remaining}/{self.days_required}天)"
        return f"探索: {self.location} - {status}"
    
    def __repr__(self):
        """调试表示"""
        return self.__str__()
