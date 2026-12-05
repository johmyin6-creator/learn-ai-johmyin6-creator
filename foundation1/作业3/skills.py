import random
from typing import TYPE_CHECKING
import effects
if TYPE_CHECKING:
    from pokemon import Pokemon


class Skill:
    name: str

    def __init__(self) -> None:
        pass

    def execute(self, user: "Pokemon", opponent: "Pokemon"):
        raise NotImplementedError

    def __str__(self) -> str:
        return f"{self.name}"


class SeedBomb(Skill):
    name = "Seed Bomb"

    def __init__(self, damage: int, activation_chance: int = 15) -> None:
        super().__init__()
        self.damage = damage
        self.activation_chance = activation_chance  # 确保激活几率被正确初始化
    def execute(self, user: "Pokemon", opponent: "Pokemon") -> None:
        # 造成伤害
        opponent.receive_damage(self.damage)
        print(
            f"{user.name} used {self.name}, dealing {self.damage} damage to {opponent.name}"
        )

        # 判断是否触发状态效果
        if random.randint(1, 100) <= self.activation_chance:
            opponent.add_status_effect(effects.PoisonEffect())
            print(f"{opponent.name} is poisoned by {self.name}!")
        else:
            print(f"{self.name} did not poison {opponent.name} this time.")


class ParasiticSeeds(Skill):
    name = "Parasitic Seeds"
    amount=0
    def __init__(self) -> None:
        super().__init__()

    def execute(self, user: "Pokemon", opponent: "Pokemon" ,amount :int) -> None:
        # 给使用者添加治疗效果
        self.amount=amount
        user.add_status_effect(effects.HealEffect(self.amount))
        print(f"{user.name} heals {self.amount} HP with {self.name}")

        # 给对手添加中毒效果
        opponent.add_status_effect(effects.PoisonEffect())
        print(f"{opponent.name} is poisoned by {self.name}!")

class Thunderbolt(Skill):
    name="Thunderbolt"
    def __init__(self,damage:int,activation_chance:int=10):
        super().__init__()
        self.damage=damage
        self.activation_chance=activation_chance
    def execute(self,user:"Pokemon",opponent:"Pokemon"):
        opponent.receive_damage(self.damage)
        print(f"{user.name} used {self.name},dealing {self.damage} damage to {opponent.name}")

        if random.randint(1,100)<=self.activation_chance:
            opponent.add_status_effect(effects.ParalysisEffect())
            print(f"{opponent.name} is paralyzed by {self.name}!")
        else:
            print(f"{self.name} did not paralyze {opponent.name} this time.")
class Quick_Attack(Skill):
    name="Quick Attack"

    def __init__(self,damage:int,activation_chance: int = 10):
        super().__init__()
        self.damage=damage
        self.activation_chance=activation_chance
    def execute(self,user:"Pokemon",opponent:"Pokemon"):
        opponent.receive_damage(self.damage)
        print(f"{user.name} used {self.name}, dealing {self.damage} damage to {opponent.name}")
        if random.randint<=self.activation_chance:
            self.execute(self,user,opponent)
            print(f"{user.name} used {self.name} again! ")
class Aqua_Jet(Skill):
    name="Aqua Jet"
    def __init__(self,damage):
        self.damage=damage
    def execute(self,user:"Pokemon",opponent:"Pokemon"):
        opponent.receive_damage(self.damage)
        print(f"{user.name} used {self.name}, dealing {self.damage} damage to {opponent.name}")
class Shield(Skill):
    name="Shield"
    def __init__(self,reduce_rate:int):
        super().__init__()
        self.reduce_rate=reduce_rate
    def execute(self,user:"Pokemon",opponent:"Pokemon"):
        user.add_status_effect(effects.ShieldEffect(self.reduce_rate))
        print(f"{user.name} add Shield with {self.name}! ")
class Ember(Skill):
    name="Ember"
    def __init__(self,damage:int,activation_chance:int=10):
        super().__init__()
        self.damage=damage
        self.activation_chance=activation_chance
    def execute(self,user:"Pokemon",opponent:"Pokemon"):
        opponent.receiver_damage(self.damage)
        print(f"{user.name} used {self.name}, dealing {self.damage} damage to {opponent.name}")
        if random.randint(1,100):
            opponent.add_status_effect(effects.BurnEffect())
            print(f"{opponent.name} is burned by {self.name}!")
class Flame_Charge(Skill):
    name="Flame Charge"

    def __init__(self,burn_chance:int,dodge_chance:int):
        self.burn_chance=burn_chance
        self.dodge_chance=dodge_chance
    def execute(self,user:"Pokemon",opponent:"Pokemon",damage:int=105):
        effects_list=user.statuses
        exists = any(isinstance(status,ChargingEffect) for status in effects_list)
        self.add_status_effect(effects.ChargingEffect(duration=2))
        opponent.add_status_effects(effects.DodgingEffect(duration=2))




        
        
