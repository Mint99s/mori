#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
随机事件系统
"""

import random
from config import (
    EVENT_TYPES, EVENT_DESCRIPTIONS,
    RESOURCE_TYPES, RESOURCE_NAMES
)


class RandomEvent:
    """随机事件类"""
    
    def __init__(self, event_type=None, description=None):
        """
        初始化随机事件
        
        Args:
            event_type: 事件类型
            description: 事件描述
        """
        self.event_type = event_type if event_type else self._generate_event_type()
        self.description = description if description else self._generate_description()
        self.is_resolved = False
        self.consequences = {}
        self.choices = []  # 可选择的应对方式
        self.selected_choice = None
    
    def _generate_event_type(self):
        """
        随机生成事件类型
        
        Returns:
            str: 事件类型
        """
        # 事件权重
        type_weights = {
            'positive': 0.15,
            'negative': 0.25,
            'neutral': 0.35,
            'danger': 0.15,
            'opportunity': 0.10
        }
        
        rand_val = random.random()
        cumulative = 0.0
        for event_type, weight in type_weights.items():
            cumulative += weight
            if rand_val <= cumulative:
                return event_type
        
        return 'neutral'
    
    def _generate_description(self):
        """
        生成事件描述
        
        Returns:
            str: 事件描述
        """
        descriptions = EVENT_DESCRIPTIONS.get(self.event_type, [])
        if descriptions:
            return random.choice(descriptions)
        return "发生了一些事情..."
    
    def generate_consequences(self, game_state):
        """
        根据游戏状态生成事件后果
        
        Args:
            game_state: 游戏状态字典，包含幸存者、资源、基地等信息
        """
        survivors = game_state.get('survivors', [])
        resource_manager = game_state.get('resource_manager', None)
        base = game_state.get('base', None)
        
        self.consequences = {
            'resource_changes': {},
            'health_changes': {},
            'morale_changes': 0,
            'base_damage': 0,
            'new_survivor': None,
            'disease_outbreak': False
        }
        
        if self.event_type == 'positive':
            # 正面事件
            positive_effects = [
                self._positive_resource_bonus,
                self._positive_morale_boost,
                self._positive_heal_survivors
            ]
            effect = random.choice(positive_effects)
            effect(resource_manager, survivors)
        
        elif self.event_type == 'negative':
            # 负面事件
            negative_effects = [
                self._negative_resource_loss,
                self._negative_morale_drop,
                self._negative_health_damage
            ]
            effect = random.choice(negative_effects)
            effect(resource_manager, survivors)
        
        elif self.event_type == 'neutral':
            # 中性事件，通常没有实际影响
            self.consequences['morale_changes'] = random.randint(-2, 2)
        
        elif self.event_type == 'danger':
            # 危险事件
            danger_effects = [
                self._danger_attack,
                self._danger_radiation,
                self._danger_fire
            ]
            effect = random.choice(danger_effects)
            effect(resource_manager, survivors, base)
        
        elif self.event_type == 'opportunity':
            # 机会事件
            opportunity_effects = [
                self._opportunity_new_survivor,
                self._opportunity_hidden_cache,
                self._opportunity_trade
            ]
            effect = random.choice(opportunity_effects)
            effect(resource_manager, survivors)
        
        # 生成选择项
        self._generate_choices(game_state)
    
    def _generate_choices(self, game_state):
        """
        生成应对选择
        
        Args:
            game_state: 游戏状态
        """
        self.choices = []
        
        if self.event_type == 'danger':
            # 危险事件的选择
            self.choices.append({
                'id': 'fight',
                'text': '正面应对',
                'description': '直接面对危险，可能造成更大伤害但也可能获得奖励',
                'risk': 0.4,
                'reward': True
            })
            self.choices.append({
                'id': 'hide',
                'text': '躲避等待',
                'description': '尽量避免冲突，减少伤害但可能错过机会',
                'risk': 0.1,
                'reward': False
            })
        
        elif self.event_type == 'opportunity':
            # 机会事件的选择
            self.choices.append({
                'id': 'investigate',
                'text': '调查探索',
                'description': '深入调查这个机会，可能获得丰厚奖励但有风险',
                'risk': 0.3,
                'reward': True
            })
            self.choices.append({
                'id': 'ignore',
                'text': '谨慎观望',
                'description': '保持警惕，不冒险，安全但可能错过机会',
                'risk': 0.0,
                'reward': False
            })
        
        else:
            # 其他事件，默认选择
            self.choices.append({
                'id': 'accept',
                'text': '接受现实',
                'description': '事件按正常发展',
                'risk': 0.0,
                'reward': False
            })
    
    def apply_choice(self, choice_id, game_state):
        """
        应用选择并执行后果
        
        Args:
            choice_id: 选择ID
            game_state: 游戏状态
        
        Returns:
            str: 结果描述
        """
        self.selected_choice = choice_id
        survivors = game_state.get('survivors', [])
        resource_manager = game_state.get('resource_manager', None)
        base = game_state.get('base', None)
        
        # 找到选择
        choice = None
        for c in self.choices:
            if c['id'] == choice_id:
                choice = c
                break
        
        if not choice:
            return "无效的选择"
        
        result_text = f"选择了: {choice['text']}\n"
        
        # 根据选择调整后果
        risk_factor = 1.0
        reward_factor = 1.0
        
        if choice['risk'] > 0.2:
            # 高风险选择
            if random.random() < choice['risk']:
                # 坏事发生
                risk_factor = 1.5
                result_text += "遭遇了一些困难...\n"
            else:
                # 成功
                reward_factor = 1.5
                result_text += "一切顺利！\n"
        
        elif choice['reward']:
            # 追求奖励的选择
            reward_factor = 1.2
            risk_factor = 0.8
        
        # 应用资源变化
        for resource_type, change in self.consequences.get('resource_changes', {}).items():
            adjusted_change = int(change * reward_factor if change > 0 else change * risk_factor)
            if resource_manager:
                if adjusted_change > 0:
                    resource_manager.add_resource(resource_type, adjusted_change)
                    result_text += f"{RESOURCE_NAMES.get(resource_type, resource_type)} +{adjusted_change}\n"
                elif adjusted_change < 0:
                    resource_manager.consume_resource(resource_type, abs(adjusted_change))
                    result_text += f"{RESOURCE_NAMES.get(resource_type, resource_type)} {adjusted_change}\n"
        
        # 应用健康变化
        for survivor_name, health_change in self.consequences.get('health_changes', {}).items():
            for survivor in survivors:
                if survivor.name == survivor_name:
                    adjusted_change = int(health_change * reward_factor if health_change > 0 else health_change * risk_factor)
                    if adjusted_change > 0:
                        survivor.health = min(100, survivor.health + adjusted_change)
                    else:
                        survivor.take_damage(abs(adjusted_change))
                    result_text += f"{survivor.name} 生命值 {'+' if adjusted_change > 0 else ''}{adjusted_change}\n"
        
        # 应用士气变化
        morale_change = self.consequences.get('morale_changes', 0)
        adjusted_morale = int(morale_change * reward_factor if morale_change > 0 else morale_change * risk_factor)
        for survivor in survivors:
            if adjusted_morale > 0:
                survivor.improve_morale(adjusted_morale)
            else:
                survivor.reduce_morale(abs(adjusted_morale))
        if adjusted_morale != 0:
            result_text += f"整体士气 {'+' if adjusted_morale > 0 else ''}{adjusted_morale}\n"
        
        # 应用基地伤害
        base_damage = self.consequences.get('base_damage', 0)
        adjusted_damage = int(base_damage * risk_factor)
        if base and adjusted_damage > 0:
            base.take_damage(adjusted_damage)
            result_text += f"基地受损 -{adjusted_damage}\n"
        
        # 新幸存者加入
        new_survivor = self.consequences.get('new_survivor')
        if new_survivor:
            result_text += f"新幸存者 {new_survivor.name} 加入了队伍！\n"
        
        # 疾病爆发
        if self.consequences.get('disease_outbreak', False):
            for survivor in survivors:
                if random.random() < 0.3:
                    disease = survivor.contract_disease()
                    if disease:
                        result_text += f"{survivor.name} 感染了 {disease}\n"
        
        self.is_resolved = True
        return result_text
    
    # 各种事件效果方法
    def _positive_resource_bonus(self, resource_manager, survivors):
        """正面事件：资源奖励"""
        bonus_resources = random.choice(RESOURCE_TYPES)
        bonus_amount = random.randint(5, 15)
        self.consequences['resource_changes'][bonus_resources] = bonus_amount
    
    def _positive_morale_boost(self, resource_manager, survivors):
        """正面事件：士气提升"""
        self.consequences['morale_changes'] = random.randint(10, 20)
    
    def _positive_heal_survivors(self, resource_manager, survivors):
        """正面事件：治疗幸存者"""
        for survivor in survivors:
            if survivor.health < 100:
                heal_amount = random.randint(10, 30)
                self.consequences['health_changes'][survivor.name] = heal_amount
                break  # 只治疗一个
    
    def _negative_resource_loss(self, resource_manager, survivors):
        """负面事件：资源损失"""
        loss_resource = random.choice(RESOURCE_TYPES)
        loss_amount = random.randint(3, 10)
        self.consequences['resource_changes'][loss_resource] = -loss_amount
    
    def _negative_morale_drop(self, resource_manager, survivors):
        """负面事件：士气下降"""
        self.consequences['morale_changes'] = random.randint(-15, -5)
    
    def _negative_health_damage(self, resource_manager, survivors):
        """负面事件：健康伤害"""
        if survivors:
            target = random.choice(survivors)
            damage = random.randint(5, 15)
            self.consequences['health_changes'][target.name] = -damage
    
    def _danger_attack(self, resource_manager, survivors, base):
        """危险事件：袭击"""
        # 资源损失
        for resource_type in RESOURCE_TYPES:
            loss = random.randint(5, 15)
            self.consequences['resource_changes'][resource_type] = -loss
        
        # 人员伤害
        if survivors:
            targets = random.sample(survivors, min(2, len(survivors)))
            for target in targets:
                damage = random.randint(10, 25)
                self.consequences['health_changes'][target.name] = -damage
        
        # 基地伤害
        self.consequences['base_damage'] = random.randint(10, 30)
    
    def _danger_radiation(self, resource_manager, survivors, base):
        """危险事件：辐射"""
        # 所有人生病风险
        self.consequences['disease_outbreak'] = True
        # 士气下降
        self.consequences['morale_changes'] = random.randint(-20, -10)
    
    def _danger_fire(self, resource_manager, survivors, base):
        """危险事件：火灾"""
        # 食物和药品损失
        self.consequences['resource_changes']['food'] = -random.randint(10, 25)
        self.consequences['resource_changes']['medicine'] = -random.randint(5, 15)
        # 基地伤害
        self.consequences['base_damage'] = random.randint(15, 35)
    
    def _opportunity_new_survivor(self, resource_manager, survivors):
        """机会事件：新幸存者"""
        # 创建新幸存者
        from survivor import Survivor
        new_survivor = Survivor()
        self.consequences['new_survivor'] = new_survivor
    
    def _opportunity_hidden_cache(self, resource_manager, survivors):
        """机会事件：隐藏物资"""
        for resource_type in RESOURCE_TYPES:
            bonus = random.randint(8, 20)
            self.consequences['resource_changes'][resource_type] = bonus
    
    def _opportunity_trade(self, resource_manager, survivors):
        """机会事件：交易"""
        # 用一些资源换更多其他资源
        self.consequences['resource_changes']['food'] = -5
        self.consequences['resource_changes']['water'] = 15
        self.consequences['morale_changes'] = 5
    
    def __str__(self):
        """字符串表示"""
        return f"[{self.event_type.upper()}] {self.description}"
    
    def __repr__(self):
        """调试表示"""
        return self.__str__()
