import random
from typing import TYPE_CHECKING
import effects
if TYPE_CHECKING:
    from pokemon import Pokemon


class Skill:
    name: str

    def __init__(self) -> None:
        pass

    def execute(self, user: "Pokemon", opponent: "Pokemon") -> None:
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
        if opponent.dodge():
            return
        # 造成伤害
        user.deal_damage(opponent, self.damage)

        # 判断是否触发状态效果
        if not opponent.alive:
            return
        if random.randint(1, 100) <= self.activation_chance:
            damage=int(opponent.max_hp*0.1)
            opponent.add_status_effect(effects.PoisonEffect(damage=damage))
            print(f"{opponent.name} is poisoned by {self.name}!")
        else:
            print(f"{self.name} did not poison {opponent.name} this time.")


class ParasiticSeeds(Skill):
    name = "Parasitic Seeds"
    def __init__(self) -> None:
        super().__init__()

    def execute(self, user: "Pokemon", opponent: "Pokemon" ) -> None:
        if opponent.dodge():
            return
        # 给对手添加寄生效果
        amount = int(opponent.max_hp * 0.1)
        opponent.add_status_effect(
            effects.PoisonEffect(damage=amount, user=user)
        )
        print(f"{opponent.name} was seeded by {self.name}!")

class Thunderbolt(Skill):
    name="Thunderbolt"
    def __init__(self,damage:int,activation_chance:int=10) -> None:
        super().__init__()
        self.damage=damage
        self.activation_chance=activation_chance
    def execute(self,user:"Pokemon",opponent:"Pokemon") -> None:
        if opponent.dodge():
            return
        user.deal_damage(opponent, self.damage)
        if opponent.alive and random.randint(1,100)<=self.activation_chance:
            opponent.add_status_effect(effects.ParalysisEffect())
            print(f"{opponent.name} is paralyzed by {self.name}!")
        else:
            print(f"{self.name} did not paralyze {opponent.name} this time.")
class Quick_Attack(Skill):
    name="Quick Attack"

    def __init__(self,damage:int,activation_chance: int = 10) -> None:
        super().__init__()
        self.damage=damage
        self.activation_chance=activation_chance
    def execute(self,user:"Pokemon",opponent:"Pokemon") -> None:
        if opponent.dodge():
            return
        user.deal_damage(opponent, self.damage)
        if opponent.alive and random.randint(1, 100) <= self.activation_chance:
            print(f"{user.name} used {self.name} again! ")
            if not opponent.dodge():
                user.deal_damage(opponent,self.damage)
class Aqua_Jet(Skill):
    name="Aqua Jet"
    def __init__(self,damage: int) -> None:
        self.damage=damage
    def execute(self,user:"Pokemon",opponent:"Pokemon") -> None:
        if opponent.dodge():
            return
        user.deal_damage(opponent, self.damage)
class Shield(Skill):
    name="Shield"
    def __init__(self,reduce_rate:int) -> None:
        super().__init__()
        self.reduce_rate=reduce_rate
    def execute(self,user:"Pokemon",opponent:"Pokemon") -> None:
        user.add_status_effect(effects.ShieldEffect(self.reduce_rate))
        print(f"{user.name} add Shield with {self.name}! ")
class Ember(Skill):
    name="Ember"
    def __init__(self,damage:int,activation_chance:int=10) -> None:
        super().__init__()
        self.damage=damage
        self.activation_chance=activation_chance
    def execute(self,user:"Pokemon",opponent:"Pokemon") -> None:
        if opponent.dodge():
            return
        user.deal_damage(opponent, self.damage)
        if opponent.alive and random.randint(1,100)<=self.activation_chance:
            opponent.add_status_effect(effects.BurnEffect())
            print(f"{opponent.name} is burned by {self.name}!")
class Flame_Charge(Skill):
    name="Flame Charge"

    def __init__(self,burn_chance:int,dodge_chance:int) -> None:
        super().__init__()
        self.burn_chance=burn_chance
        self.dodge_chance=dodge_chance
    def execute(self,user:"Pokemon",opponent:"Pokemon") -> None:
        if user.is_charging():
            self.release(user,opponent)
            return
        user.add_status_effect(effects.ChargingEffect(duration=2))
        print(f"{user.name} is charging {self.name}!")
    def release(self,user:"Pokemon",opponent:"Pokemon") -> None:
        user.statuses = [status for status in user.statuses if not isinstance(status,effects.ChargingEffect)]
        print(f"{user.name} releases {self.name}!")
        if opponent.dodge(self.dodge_chance):
            return
        user.deal_damage(opponent,user.attack*3)
        if opponent.alive and random.randint(1,100)<=self.burn_chance:
            opponent.add_status_effect(effects.BurnEffect())
            print(f"{opponent.name} is burned by {self.name}!")


class FlameBite(Skill):
    name = "Flame Bite"

    def __init__(self, damage: int, activation_chance: int = 20) -> None:
        super().__init__()
        self.damage = damage
        self.activation_chance = activation_chance

    def execute(self, user: "Pokemon", opponent: "Pokemon") -> None:
        if opponent.dodge():
            return
        user.deal_damage(opponent, self.damage)
        if opponent.alive and random.randint(1, 100) <= self.activation_chance:
            opponent.add_status_effect(effects.BurnEffect())
            print(f"{opponent.name} is burned by {self.name}!")


class LastStand(Skill):
    name = "Last Stand"

    def execute(self, user: "Pokemon", opponent: "Pokemon") -> None:
        if opponent.dodge():
            return
        damage = int(user.attack * (2 - user.hp / user.max_hp))
        user.deal_damage(opponent, damage)
