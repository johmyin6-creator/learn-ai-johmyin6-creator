from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pokemon import Pokemon


class Effect:
    name: str

    def __init__(self, duration: int) -> None:
        # 初始化效果持续时间
        self.duration = duration

    def apply(self, pokemon: "Pokemon") -> None:
        # 应用效果的抽象方法，子类需要实现
        raise NotImplementedError

    def decrease_duration(self) -> None:
        # 减少效果持续时间
        self.duration -= 1
        print(f"{self.name} effect duration decreased. Remaining: {self.duration}")


class PoisonEffect(Effect):
    name = "Poison"

    def __init__(self, damage: int = 10, duration: int = 3,user: "Pokemon | None"=None) -> None:
        super().__init__(duration)
        self.damage = damage
        self.user=user

    def apply(self, pokemon: "Pokemon") -> None:
        damage=min(pokemon.hp,self.damage)
        pokemon.hp-=damage
        if self.user is not None and self.user.alive:
            self.user.heal_self(damage)
        print(f"{pokemon.name} takes {damage} poison damage!")
        if pokemon.hp<=0:
            pokemon.alive=False
            print(f"{pokemon.name} has fainted")


class BurnEffect(Effect):
    name="Burn"
    def __init__(self, damage:int=10,duration:int=2) -> None:
        super().__init__(duration)
        self.damage=damage

    def apply(self, pokemon: "Pokemon") -> None:
        damage = min(pokemon.hp, self.damage)
        pokemon.hp-=damage
        print(f"{pokemon.name} takes {damage} burn damage!")
        if pokemon.hp<=0:
            pokemon.alive=False
            print(f"{pokemon.name} has fainted!")

class ParalysisEffect(Effect):
    name="Paralysis"
    def __init__(self,duration:int=1) -> None:
        super().__init__(duration)
    def apply(self,pokemon:"Pokemon") -> None:
        pokemon.paralyzed=True
        print(f"{pokemon.name} is paralyzed")

class ShieldEffect(Effect):
    name = "Shield"

    def __init__(self, reduce_rate: int = 50, duration: int = 2) -> None:
        super().__init__(duration)
        self.reduce_rate = reduce_rate
        self.active = False

    def apply(self, pokemon: "Pokemon") -> None:
        # 下一回合开始时生效，持续时间覆盖下一整回合
        if not self.active:
            self.active = True
            print(f"{pokemon.name}'s Shield is active! Damage reduced by {self.reduce_rate}%")

class ChargingEffect(Effect):
    name = "Charging"

    def __init__(self, duration: int = 2) -> None:
        super().__init__(duration)

    def apply(self, pokemon: "Pokemon") -> None:
        # 蓄力效果本身不产生额外影响
        pass

    def decrease_duration(self) -> None:
        # 蓄力状态保留到自动释放技能时移除
        pass


