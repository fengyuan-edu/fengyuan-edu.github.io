# -*- coding: utf-8 -*-
"""
《会聊天的机器人》第 4 课时 · 规则版机器人（教师用参考实现）

和 Scratch 脚本一一对应（6 条关键词 + 1 条兜底）：
    当绿旗被点击
    重复执行
        询问 [你：] 并等待
        如果 <(回答) 包含 [你好]> 那么
            说 [你好]
        否则
            如果 <(回答) 包含 [叫什么]> 那么 说 [我叫小方]
            否则
                如果 <(回答) 包含 [名字]> …  （依次往下）
                否则
                    说 [我今年八岁]

这节课要让学生亲手发现：
规则写得再多，也只是「碰上了」，不是「听懂了」。

用法：
    python p1_robot.py            交互模式，你自己一句一句问它
    python p1_robot.py --demo     跑一遍固定问题（课堂投屏用，输出稳定）
"""

import sys

# ---------------------------------------------------------------------------
# 规则表：左边是关键词，右边是它「碰上了」就说的那句话
# 学生每加一个问题，就要在这里加一行 —— 这正是课上要让他们「加到加不动」的地方
# ---------------------------------------------------------------------------
RULES = [
    ("你好", "你好"),
    ("叫什么", "我叫小方"),
    ("名字", "我叫小方"),
    ("几岁", "我今年八岁"),
    ("天气", "今天天气不错"),
    ("再见", "再见，下次聊"),
]

FALLBACK = "我今年八岁"    # Scratch 里最后那条「否则」兜底

# 课堂用的三连击：三个意思相近的问法，看它是不是都回同一句
DEMO_QUESTIONS = [
    "你好吗",
    "你好呀",
    "你今天好吗",
    "你叫什么名字",
    "我饿了",
    "为什么天是蓝的",
]


def reply(text):
    """把一句输入变成一句回复：从上往下逐条比对关键词，碰到第一条就返回。"""
    for key, answer in RULES:
        if key in text:
            return answer, key
    return FALLBACK, None


def demo():
    print("规则数：%d 条关键词 + 1 条兜底（学生版的机器人只记得住这些）" % len(RULES))
    print("=" * 46)
    answers = []
    for q in DEMO_QUESTIONS:
        ans, hit = reply(q)
        answers.append(ans)
        mark = "命中「%s」" % hit if hit else "没有命中，走兜底"
        print("你：%s" % q)
        print("它：%s        （%s）" % (ans, mark))
        print("-" * 46)

    same = max(set(answers), key=answers.count)
    print("6 句话，它一共只说了 %d 种回答，其中「%s」出现 %d 次。"
          % (len(set(answers)), same, answers.count(same)))
    print("—— 看起来答上了，其实它只是在同样的地方掉了下去。")


def chat():
    print("规则版机器人已启动。输入「退出」结束。")
    while True:
        try:
            text = input("你：").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if text in ("退出", "exit", "quit"):
            break
        ans, hit = reply(text)
        print("它：%s%s" % (ans, "" if hit else "        （没有命中，走兜底）"))


if __name__ == "__main__":
    if "--demo" in sys.argv:
        demo()
    else:
        chat()
