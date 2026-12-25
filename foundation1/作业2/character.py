from story import DIALOGUES, GIFT_EFFECTS, ending


class Character:
    def __init__(self, name: str, role: str, affinity: int=0) -> None:
        self.name = name
        self.role = role
        self.affinity = affinity

    def talk(self) -> None:
        print(f"你正在和{self.name}对话...")
        # TODO: 补充具体对话，对话内容可以从剧本里面截取 根据主人公的不同，使用不同的对话（你也可以根据好感度的不同/对话次数的不同 改变对话和选项）
        dialogues = DIALOGUES[self.name]
        i = int(self.affinity / 20)
        print(f"{self.name}：{dialogues[i]['text']}")
        print(f"请输入你的回答：")
        print(f"选择A:{dialogues[i]['optionA']}")
        print(f"选择B:{dialogues[i]['optionB']}")
        print("请输入A/B")
        option = input()
        if option == "A":
            print(f"你：{dialogues[i]['optionA']}")
            print(f"{self.name}对你的回答很满意，好感度增加")
        elif option == "B":
            print(f"你是个直男，{self.name}对你的好感并没有增加")
            return
        else:
            print("没有这个选项哦骚年")
            return
        self.change_affinity(5)

    def give_gift(self, gift: str) -> None:
        print(f"你送给 {self.name} 一份 {gift}。")
        # TODO: 完成礼物好感度逻辑（送出不同礼物加不同的好感度） 并调用change_affinity（）函数 传入此次好感度变化的数值value
        if gift in GIFT_EFFECTS:
            effects = GIFT_EFFECTS[gift]
            value = effects.get(self.name, effects.get("default", 0))
            if value < 0:
                print("oh no,少年你好像踩雷了")
            elif value == 0:
                print(f"{self.name}对你的礼物好像并不感冒，好感度没有变化")
            self.change_affinity(value)
        else:
            print(f"似乎这种礼物不适合送给{self.name}哦，好感度没有变化。")

    def change_affinity(self, value: int) -> None:
        if self.affinity + value > 100:
            value = 100 - self.affinity
            self.affinity += value
        elif self.affinity + value < 0:
            old_affinity = self.affinity
            self.affinity = 0
            value = self.affinity - old_affinity
        else:
            self.affinity += value
        print(f"{self.name} 的好感度变化 {value} -> 当前好感度：{self.affinity}")

    def check_ending(self) -> bool:
        if self.affinity >= 100:
            print(f"恭喜！你和 {self.name}{ending[self.name]}")
            return True
        return False
