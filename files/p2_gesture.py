# -*- coding: utf-8 -*-
"""
《手势遥控器》第 1 课时 · 手形判定与「换人」复测（教师用参考实现）

这节课的落点不是「训练一个好模型」，而是：
同一个手势，换一只手 / 换一个距离，判定结果还稳不稳。
所以代码只做三件事：
    1. 把 21 个手部关键点，变成「几根手指伸直了」；
    2. 手指数量 → 石头 / 剪刀 / 布 / 不认识；
    3. 换一组关键点再判一次，把「掉了」的那次拎出来给学生看。

两套跑法：
    有摄像头（装了 mediapipe + opencv-python）：
        python p2_gesture.py --camera
    没有摄像头也能验证判定逻辑（课堂前先自检）：
        python p2_gesture.py --selftest

关键点编号沿用 MediaPipe：
    0 手腕；拇指 1-4；食指 5-8；中指 9-12；无名指 13-16；小指 17-20
    每根手指的 0/1/2/3 号＝根部(MCP)、第一关节(PIP)、第二关节(DIP)、指尖(TIP)

版本：
    v1  阈值写成绝对差（0.02 / 0.10），剪刀要求「恰好 2 根伸直」
        → 换个人、退远一点都掉（见 --selftest 的第一张表）
    v2  阈值改成掌宽的比例；剪刀只看食指和中指有没有都伸直；
        「布」允许拇指被手掌挡住（四指全伸也判布）
        → 同样 6 组用例 6/6（第二张表）
    改的只有 palm_scale / is_extended / classify，判定口径没变：仍是「数手指」。
"""

import sys

# 每根手指的四个关键点编号（根部 → 指尖）
FINGERS = {
    "thumb": (1, 2, 3, 4),
    "index": (5, 6, 7, 8),
    "middle": (9, 10, 11, 12),
    "ring": (13, 14, 15, 16),
    "pinky": (17, 18, 19, 20),
}

# 除拇指外的四指，判「布」时用得上
FOUR = ("index", "middle", "ring", "pinky")

NAMES = {"rock": "石头", "scissors": "剪刀", "paper": "布"}

# 阈值＝掌宽的百分比。掌宽取「食指根部 5 → 小指根部 17」这一横段，
# 它是手上最不容易被姿势带偏的一段：手大、手小、离镜头远近，它都跟着变。
MARGIN_RATIO = 0.055


def dist(a, b):
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5


def palm_scale(points):
    """掌宽（归一化坐标下的长度）：食指根部 → 小指根部。

    用 0→9（手腕到中指根部）量的是掌长，姿势一压手腕就变；
    5→17 是横着量掌骨，握拳、张开都基本不变，更适合当分母。
    """
    return dist(points[5], points[17])


def is_extended(points, finger, palm=None):
    """指尖比第一关节更高，就算伸直了。

    图像坐标 y 向下增大，所以「高」＝ y 更小：
        gap = 第一关节 y - 指尖 y，伸直时为正，弯曲时为负。
    阈值写成 palm * MARGIN_RATIO，不写死固定差——手小或离得远时，
    整只手的坐标一起收缩，阈值跟着收缩，不会因此全判成弯的。
    拇指方向斜，改用比例判据：指尖到食指根部的距离 vs 拇指根部到食指根部的距离。
    """
    if palm is None:
        palm = palm_scale(points)
    mcp, pip, dip, tip = FINGERS[finger]
    if finger == "thumb":
        d_tip = dist(points[tip], points[5])
        d_base = dist(points[2], points[5])
        return d_tip > 1.3 * d_base
    gap = points[pip][1] - points[tip][1]      # 正＝指尖在上
    return gap > palm * MARGIN_RATIO


def count_fingers(points, palm=None):
    if palm is None:
        palm = palm_scale(points)
    return sum(1 for f in FINGERS if is_extended(points, f, palm))


def classify(points, palm=None):
    """手指数量 → 手形。

    0 根＝石头；
    布＝五根都伸直，或者除拇指外的四根都伸直（手掌正对镜头时拇指常被挡住，
    实测里「布」就是因此被数成 4 根判成「不认识」，这条已进自检第 6 组）；
    剪刀只看食指和中指有没有都伸直——不要求「恰好 2 根」，
    是因为孩子比剪刀时无名指常跟着翘起来。
    """
    if palm is None:
        palm = palm_scale(points)
    n = count_fingers(points, palm)
    if n == 0:
        return "rock", n
    four_up = all(is_extended(points, f, palm) for f in FOUR)
    if n == 5 or four_up:
        return "paper", n
    if is_extended(points, "index", palm) and is_extended(points, "middle", palm) and n <= 3:
        return "scissors", n
    return "unknown", n


# ---------------------------------------------------------------------------
# v1：留作对照。绝对阈值 + 恰好 2 根，是上课前那一版
# ---------------------------------------------------------------------------
def v1_is_extended(points, finger, margin=0.02):
    """v1 的原样：四指用 0.02 的固定差，拇指用 1.3 倍的比例。"""
    mcp, pip, dip, tip = FINGERS[finger]
    if finger == "thumb":
        d_tip = dist(points[tip], points[5])
        d_base = dist(points[2], points[5])
        return d_tip > 1.3 * d_base
    gap = points[pip][1] - points[tip][1]
    return gap > margin


def v1_count(points, margin=0.02):
    return sum(1 for f in FINGERS if v1_is_extended(points, f, margin))


def v1_classify(points, margin=0.02):
    n = v1_count(points, margin)
    if n == 0:
        return "rock", n
    if n == 2:
        idx = v1_is_extended(points, "index", margin)
        mid = v1_is_extended(points, "middle", margin)
        return ("scissors", n) if (idx and mid) else ("unknown", n)
    if n == 5:
        return "paper", n
    return "unknown", n


# ---------------------------------------------------------------------------
# 自检数据：手工标定的三组关键点（归一化坐标，原点在画面左上角）
# 课堂上让学生自己拍，这里只是保证判定逻辑没写错
# ---------------------------------------------------------------------------
def _hand(extended):
    """按「哪几根手指伸直」生成一组关键点。"""
    pts = [(0.50, 0.86)]                        # 0 手腕
    layout = {                                  # 根部 x 位置
        "thumb": 0.40, "index": 0.455, "middle": 0.500,
        "ring": 0.545, "pinky": 0.590,
    }
    for finger in ("thumb", "index", "middle", "ring", "pinky"):
        x = layout[finger]
        up = finger in extended
        if finger == "thumb":
            pts += [(x, 0.72), (x - 0.035, 0.655), (x - 0.065, 0.605), (x - 0.095, 0.565)] \
                if up else [(x, 0.72), (x + 0.02, 0.70), (x + 0.01, 0.72), (x - 0.005, 0.715)]
        else:
            step = {"index": 0.0, "middle": 0.0, "ring": 0.0, "pinky": 0.0}[finger]
            base = 0.62 + step
            if up:                              # 伸直：一路向上
                pts += [(x, base), (x, base - 0.10), (x, base - 0.18), (x, base - 0.26)]
            else:                               # 蜷起：过了第一关节就折回来
                pts += [(x, base), (x, base - 0.09), (x, base - 0.05), (x, base - 0.005)]
    return pts


SELFTEST = [
    ("同一只手 · 石头", _hand(set()), "rock"),
    ("同一只手 · 剪刀", _hand({"index", "middle"}), "scissors"),
    ("同一只手 · 布", _hand({"thumb", "index", "middle", "ring", "pinky"}), "paper"),
    # 换一个人：他的无名指关节偏硬，被多判成伸直了一根
    ("换一个人 · 剪刀", _hand({"index", "middle", "ring"}), "scissors"),
    # 换一个距离：手离镜头太远，关键点被压缩，指尖只比关节高一点点
    ("离镜头太远 · 剪刀",
     [(x * 0.10 + 0.45, y * 0.10 + 0.54) for x, y in _hand({"index", "middle"})], "scissors"),
    # 实测发现的第 6 组：手掌正对镜头，拇指被手掌挡住，四根非拇指手指伸直。
    # 课堂口径：这算「布」，不追责拇指——否则一半孩子做不出这个手势。
    ("拇指被挡 · 布", _hand({"index", "middle", "ring", "pinky"}), "paper"),
]


def _run(judge, title):
    print(title)
    print("-" * 62)
    ok = 0
    for name, pts, expect in SELFTEST:
        key, n = judge(pts)
        label = NAMES.get(key, "不认识")
        good = key == expect
        ok += good
        print(" %-13s 伸直 %d 根 → 判为：%-4s  期望：%-4s  %s"
              % (name, n, label, NAMES[expect], "✓" if good else "✗ 掉了"))
    return ok


def selftest():
    total = len(SELFTEST)
    print("自检：同一套判定逻辑，换手 / 换距离 / 拇指被挡，还认得出吗？")
    print("=" * 62)
    ok1 = _run(v1_classify, "v1  固定差 0.02，剪刀要求「恰好 2 根」，布只认 5 根")
    print()
    ok2 = _run(classify, "v2  阈值＝掌宽 × %.3f，剪刀只看食指和中指，四指全伸也算布"
               % MARGIN_RATIO)
    print("=" * 62)
    print("v1：%d/%d　v2：%d/%d" % (ok1, total, ok2, total))
    if ok2 == total:
        print("三处改动都在判定口径上，不在数据上：")
        print("  1. 阈值从固定差改成掌宽的比例 —— 手小、离得远时阈值一起缩小；")
        print("  2. 掌宽改量 5→17 这一横段 —— 0→9 量的是掌长，压手腕就变；")
        print("  3. 剪刀不再要求「恰好 2 根」，布不再要求「必须 5 根」——")
        print("     无名指跟着翘、拇指被手掌挡住，都不再被判「不认识」。")
    print("课上要给学生看的，是 v1 那张表：同一段代码，换个人、退后一米，错成两个相反的方向。")


def camera():
    try:
        import cv2
        import mediapipe as mp
    except ImportError:
        print("没装依赖。先执行：pip install opencv-python mediapipe")
        print("或者先跑 python p2_gesture.py --selftest 验证判定逻辑。")
        return

    hands = mp.solutions.hands.Hands(max_num_hands=1, min_detection_confidence=0.6)
    cap = cv2.VideoCapture(0)
    print("摄像头已开。按 q 退出。")
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frame = cv2.flip(frame, 1)
        h, w = frame.shape[:2]
        res = hands.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        text = "no hand"
        if res.multi_hand_landmarks:
            pts = [(p.x, p.y) for p in res.multi_hand_landmarks[0].landmark]
            palm = palm_scale(pts)
            if palm < 0.06:                     # 掌宽不足画面 6%，关键点已经糊了，先别给答案
                text = "too far - step closer"
            else:
                key, n = classify(pts)
                text = "%s (%d fingers)" % (NAMES.get(key, "unknown"), n)
            for i, (x, y) in enumerate(pts):
                cv2.circle(frame, (int(x * w), int(y * h)), 4, (0, 200, 180), -1)
        cv2.putText(frame, text, (24, 48), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (30, 90, 80), 3)
        cv2.imshow("gesture", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    if "--camera" in sys.argv:
        camera()
    else:
        selftest()
