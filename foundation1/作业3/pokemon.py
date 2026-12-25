from __future__ import annotations
import skills
from skills import Skill
from effects import Effect, ChargingEffect, ShieldEffect, PoisonEffect, BurnEffect, ParalysisEffect
import random

class Pokemon:
    name: str
    type: str

    def __init__(self, hp: int, attack: int, defense: int,dodge_chance:int) -> None:
        # 初始化 Pokemon 的属性
        self.dodge_chance=dodge_chance
        self.hp = hp
        self.max_hp = hp
        self.attack = attack
        self.defense = defense
        self.skills = self.initialize_skills()
        self.alive = True
        self.statuses: list[Effect] = []
        self.paralyzed = False
        self.extra_action=False
    def initialize_skills(self) -> list[Skill]:
        # 抽象方法，子类应实现具体技能初始化
        raise NotImplementedError
    def dodge(self,extra_chance: int=0) -> bool:
        if random.randint(1,100)<=self.dodge_chance+extra_chance:
            print(f"{self.name} dodged the attack ")
            return True
        return False
    
    def use_skill(self, skill: Skill, opponent: Pokemon) -> None:
        # 使用技能
        print(f"{self.name} uses {skill.name}")
        skill.execute(self, opponent)

    def heal_self(self, amount: int) -> None:
        # 为自身恢复生命值
        amount=int(amount)
        amount = min(amount,self.max_hp-self.hp)
        self.hp += amount

        print(f"{self.name} heals {amount} HP! Current HP: {self.hp}/{self.max_hp}")
    def deal_damage(self,opponent:Pokemon,damage:int) -> None:
        effectiveness=self.type_effectiveness(opponent)
        damage=int(damage*effectiveness)
        opponent.receive_damage(damage)
    def reduce_damage(self,damage: int) -> int:
        for status in self.statuses:
            if isinstance(status, ShieldEffect) and status.active:
                damage = int(damage * (1 - status.reduce_rate / 100))
        return damage

    def is_charging(self) -> bool:
        return any(isinstance(status, ChargingEffect) for status in self.statuses)

    def use_charging_skill(self, opponent: Pokemon) -> bool:
        if not self.is_charging():
            return False
        for skill in self.skills:
            if isinstance(skill, skills.Flame_Charge):
                self.use_skill(skill, opponent)
                return True
        return False

    def receive_damage(self, damage: int) -> None:
        # 计算伤害并减去防御力，更新 HP
        if not isinstance(damage, int):
            damage = int(damage)

        damage -= self.defense
        if damage <= 0:
            print(f"{self.name}'s defense absorbed the attack!")
            return
        damage=self.reduce_damage(damage)
        damage=min(self.hp,damage)
        self.hp -= damage
        print(
            f"{self.name} received {damage} damage! Remaining HP: {self.hp}/{self.max_hp}"
        )
        if self.hp <= 0:
            self.alive = False
            print(f"{self.name} has fainted!")

    def add_status_effect(self, effect: Effect) -> None:
        # 添加状态效果
        if isinstance(effect,(PoisonEffect,BurnEffect,ParalysisEffect)):
            for i, status in enumerate(self.statuses):
                if type(status) is not type(effect):
                    continue
                if isinstance(effect,PoisonEffect):
                    if (status.user is None) != (effect.user is None):
                        continue
                self.statuses[i] = effect
                return

        self.statuses.append(effect)

    def apply_status_effect(self) -> None:
        # 应用所有当前的状态效果，并移除持续时间结束的效果
        for status in self.statuses[:]:  # 使用切片防止列表在遍历时被修改
            status.apply(self)
            if not self.alive:
                break
            status.decrease_duration()
            if status.duration <= 0:
                print(f"{self.name}'s {status.name} effect has worn off.")
                self.statuses.remove(status)

    def type_effectiveness(self, opponent: Pokemon) -> float:
        # 计算属性克制的抽象方法，具体实现由子类提供
        raise NotImplementedError

    def begin(self) -> None:
        # 新回合开始时触发的方法
        pass

    def __str__(self) -> str:
        return f"{self.name} type: {self.type}"


# GrassPokemon 类
class GrassPokemon(Pokemon):
    type = "Grass"

    def type_effectiveness(self, opponent: Pokemon) -> float:
        # 针对敌方 Pokemon 的类型，调整效果倍率
        effectiveness = 1.0
        opponent_type = opponent.type

        if opponent_type in ("Water","Electric"):
            effectiveness = 2.0
        elif opponent_type == "Fire":
            effectiveness = 0.5
        return effectiveness

    def begin(self) -> None:
        # 每个回合开始时执行草属性特性
        self.grass_attribute()

    def grass_attribute(self) -> None:
        # 草属性特性：每回合恢复最大 HP 的 10%
        amount = int(self.max_hp * 0.1)
        self.heal_self(amount)
# WaterPokemon
class WaterPokemon(Pokemon):
    type="Water"
    def type_effectiveness(self, opponent: Pokemon) -> float:
                # 针对敌方 Pokemon 的类型，调整效果倍率
        effectiveness = 1.0
        opponent_type = opponent.type
        
        if opponent_type == "Fire":
            effectiveness = 2.0
        elif opponent_type in ("Electric","Grass"):
            effectiveness = 0.5
        return effectiveness

    def reduce_damage(self, damage: int) -> int:
        if random.random() < 0.5:
            damage = int(damage * 0.7)
            print(f"{self.name} activated its water passive!")
        return super().reduce_damage(damage)
#FirePokemon
class FirePokemon(Pokemon):
    type="Fire"
    stack_count=0
    def type_effectiveness(self, opponent: Pokemon) -> float:
                # 针对敌方 Pokemon 的类型，调整效果倍率
        effectiveness = 1.0
        opponent_type = opponent.type
        
        if opponent_type == "Grass":
            effectiveness = 2.0
        elif opponent_type == "Water":
            effectiveness = 0.5
        return effectiveness
    def deal_damage(self,opponent:Pokemon,damage:int) -> None:
        damage=int(damage*(1+self.stack_count*0.1))
        old_hp=opponent.hp
        super().deal_damage(opponent,damage)
        if opponent.hp<old_hp and self.stack_count<4:
            self.stack_count+=1

#ElectricPokemon
class ElectricPokemon(Pokemon):
    type="Electric"
    def type_effectiveness(self, opponent: Pokemon) -> float:
                # 针对敌方 Pokemon 的类型，调整效果倍率
        effectiveness = 1.0
        opponent_type = opponent.type
        
        if opponent_type == "Water":
            effectiveness = 2.0
        elif opponent_type == "Grass":
            effectiveness = 0.5
        return effectiveness
    def dodge(self,extra_chance: int=0) -> bool:
        success=super().dodge(extra_chance)
        if(success):
            self.extra_action=True
            print(f"{self.name} gained extra action")
        return success




# Bulbasaur 类，继承自 GrassPokemon
class Bulbasaur(GrassPokemon):
    name = "Bulbasaur"

    def __init__(self, hp: int=100, attack: int=50, defense: int=10,dodge_chance:int=10) -> None:
        # 初始化 Bulbasaur 的属性
        super().__init__(hp, attack, defense,dodge_chance)

    def initialize_skills(self) -> list[Skill]:
        skill_list: list[Skill]=[]
        skill_list.append(skills.SeedBomb(damage=self.attack,activation_chance=15))
        skill_list.append(skills.ParasiticSeeds())
        # 初始化技能，具体技能是 SeedBomb 和 ParasiticSeeds
            
        return skill_list
class PikaChu(ElectricPokemon):
    name="PikaChu"
    def __init__(self,hp :int=80,attack :int = 35,defense :int = 5,dodge_chance :int =30) -> None:
        super().__init__(hp,attack,defense,dodge_chance)
    def initialize_skills(self) -> list[Skill]:
        return [
            skills.Thunderbolt(damage=int(self.attack * 1.4)),
            skills.Quick_Attack(damage=self.attack)
        ]

class Squirtle(WaterPokemon):
    name = "Squirtle"
    def __init__(self, hp: int = 80, attack: int = 25, defense: int = 20, dodge_chance: int = 20) -> None:
        super().__init__(hp, attack, defense, dodge_chance)
    def initialize_skills(self) -> list[Skill]:
        return [
            skills.Aqua_Jet(damage=int(self.attack * 1.4)),
            skills.Shield(reduce_rate=50)
        ]

class Charmander(FirePokemon):
    name = "Charmander"
    def __init__(self, hp: int = 80, attack: int = 35, defense: int = 15, dodge_chance: int = 10) -> None:
        super().__init__(hp, attack, defense, dodge_chance)
    def initialize_skills(self) -> list[Skill]:
        return [
            skills.Ember(damage=self.attack),
            skills.Flame_Charge(burn_chance=80, dodge_chance=20)
        ]


class Flamewolf(FirePokemon):
    name = "Flamewolf"

    def __init__(self, hp: int = 90, attack: int = 30, defense: int = 10, dodge_chance: int = 15) -> None:
        super().__init__(hp, attack, defense, dodge_chance)

    def initialize_skills(self) -> list[Skill]:
        return [
            skills.FlameBite(damage=int(self.attack * 1.2), activation_chance=20),
            skills.LastStand()
        ]
