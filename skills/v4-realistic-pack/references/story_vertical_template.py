# =====================================================================
# 竖版 1080×1920 · v4 写实包装 story 骨架模板（参考件，不直接入库运行）
# ---------------------------------------------------------------------
# 用法：每期把本文件复制到 vendor 工程 `_工程代码\story.py`，再：
#   1) 把所有 w('<识别词>') 占位换成 `_work/timeline.txt` 里的真实识别原文（错字也照抄）；
#   2) 替换文案、素材名、颜色；坐标/字号已按竖版区域预填，一般只改文案不动坐标；
#   3) 跑 `python make.py build` 校验锚点全命中，再 preview/sheet 目检，最后 final。
# 区域与字号硬规则见同目录 `vertical-9x16.md`；组件签名见 `vertical-story-template.md`。
#
# 竖版不是横版缩放：人 + 下方一条卡片带；不要并排左右两张卡；底部 220px 永远空。
# 颜色：YEL 黄 / WHITE 白 / BLUE 蓝 / GREEN 绿 / RED 红 / GREY 灰 / CHIP 深胶囊 / INK 墨色（引擎已定义）。
# =====================================================================

# ---------- 结尾卡占位（正式期接竖版 Outro；探针期用空 stub）----------
DUR = SRC_DUR


class _NoOpOutro:
    dur = 0.0
    def sfx(self): return []
    def draw_dot(self, c, t): pass
    def draw(self, c, t): pass


OUTRO = _NoOpOutro()

# =====================================================================
# H 钩子段（0 → 钩子尾词）：身后大字 + 下方单张卡 + 顶部小标
# 竖版：大字中心 x=540 / y≈1180，宽 ≤880；卡片带 y950–1150，单卡宽 880。
# =====================================================================
T_HOOK = w('<钩子关键词>')                       # 换成识别原文
H1 = (0.0, T_HOOK - 0.1)


def beh_hook(c, t):
    # 身后层：先压暗背景墙，再画两行大字（小行白 + 主行黄）
    top_scrim(c, beh_alpha(t, 0.0, H1[1] + 0.3), 1000)
    bigword(c, '<引子短句>', W / 2, 1080, 44, WHITE, t, 0.1, H1[1] + 0.3, 'v4', align='c', sh=0.8)
    bigword(c, '<主钩子大字>', W / 2, 1180, 180, YEL, t, T_HOOK - 0.5, H1[1] + 0.3, 'chars',
            align='c', stg=0.05, sh=0.9)


def front_hook(c, t):
    q = pi2(P(t, H1[1] - 0.3, 0.3))
    al, sc, dy = card_in(t, 0.15, H1[1], 0.5)
    if al <= 0.003: return
    # 竖版单卡横铺：x=100, y=980, w=880, h=220（落在卡片带 950–1150）
    x, y, w_, h_ = 100, 980, 880, 220
    begin(c, x + w_ / 2, y + h_ / 2, sc, 0, dy)
    dcard(c, x, y, w_, h_, 1.0, fill=(0.085, 0.088, 0.1))
    rr(c, x, y, w_, 8, 4); src(c, YEL, al); c.fill()
    mono(c, 'HOOK EN', x + 30, y + 44, 22, YEL, al)            # 英文标签只 ASCII
    text(c, '<卡片标题>', x + 30, y + 104, 50, WHITE, al, align='l')
    text(c, '<卡片要点一行>', x + 30, y + 168, 40, GREY, al, align='l')
    end(c, al)


BEHIND.append((0.0, H1[1] + 0.3, beh_hook))
FRONT.append((0.0, H1[1], front_hook))
pill(0.1, H1[1], 0, YEL, 'Hook', '<顶部小标中文>')
flash(0.0, WHITE, 0.6, 7)
sfx(0.0, 'riser', 0.45); sfx(0.05, 'hit', 0.8); shake(0.05, 9)
sfx(T_HOOK - 0.5, 'whoosh', 0.4); shake(T_HOOK + 0.2, 10)

# =====================================================================
# A 卡片段（口播 + 前景卡片，卡在人物空侧下方卡片带）
# 竖版：单张卡横铺宽 880；同侧压暗用卡片带上方渐变，不画左右 scrim。
# =====================================================================
T_A = w('<本段锚点词>')
A1 = (H1[1], T_A - 0.1)


def front_card(c, t):
    q = pi2(P(t, A1[1] - 0.3, 0.3))
    r = P(t, A1[0] + 0.05, 0.45)
    if r <= 0: return
    a = cl(r * 3) * (1 - q)
    x, y, w_, h_ = 100, 980, 880, 220
    dcard(c, x, y, w_, h_, a, fill=(0.085, 0.088, 0.1))
    rr(c, x, y, w_, 6, 3); src(c, BLUE, a); c.fill()
    mono(c, 'POINT EN', x + 30, y + 40, 22, BLUE, a)
    text(c, '<卡片标题>', x + 30, y + 100, 48, WHITE, a, align='l')
    text(c, '<正文要点>', x + 30, y + 162, 40, WHITE, a, align='l')


FRONT.append((A1[0], A1[1], front_card))
sfx(A1[0] + 0.05, 'pop', 0.45); sfx(A1[0] + 0.45, 'click', 0.6)

# =====================================================================
# B 讲解板（全屏深色板 + 标题 + 逐条累加；竖版最多 2 块，每块 3–6s）
# 竖版：header 顶标 y≈220 起；条目纵向排列在 y320–1150；人像小窗置板内右下，不压字幕。
# =====================================================================
T_B = w('<板内锚点词>')
B1 = (A1[1], T_B - 0.1)
ITEMS = [
    (T_B - 0.2, '01', '<要点一>', BLUE),
    (T_B + 0.5, '02', '<要点二>', YEL),
]


def b_board(c, t, a, b):
    header(c, t, a, 'Step · that clear', '<板标题>')
    for i, (tt, n, s, col) in enumerate(ITEMS):
        r = P(t, tt, 0.45)
        if r <= 0: continue
        aa = cl(r * 3)
        x, y = 100, 360 + i * 200
        dcard(c, x, y, 880, 170, aa, border=mix(WHITE, col, 1.0) if aa > 0.05 else None, lw=2)
        numbadge(c, n, x + 30, y + 52, aa, col, INK, 0.85)
        text(c, s, x + 120, y + 56, 46, WHITE, aa, align='l')


BOARDS.append((B1[0], B1[1], b_board, ('Real board', '讲解板')))
sfx(B1[0], 'swoosh', 0.6); sfx(B1[0] + 0.05, 'hit', 0.5)
for tt, *_ in ITEMS: sfx(tt, 'pop', 0.4)

# =====================================================================
# C 身后字段（超大黄字在人物身后，RVM 遮罩把人盖回；间隔 ≥6s，全片 2–3 次）
# 竖版：主大字中心 y≈1180、size 150–230、≤6 字；上方小白字 y≈1080、size 44。
# =====================================================================
T_C = w('<身后字锚点词>')
C1 = (B1[1], T_C - 0.1)


def beh_c(c, t):
    top_scrim(c, beh_alpha(t, C1[0], C1[1] + 0.3), 1000)
    bigword(c, '<上方短句>', W / 2, 1080, 44, WHITE, t, C1[0] + 0.1, C1[1] + 0.3, 'v4', align='c', sh=0.8)
    bigword(c, '<身后大字>', W / 2, 1180, 200, YEL, t, T_C - 0.4, C1[1] + 0.3, 'slam', align='c', sh=0.9)


BEHIND.append((C1[0], C1[1] + 0.3, beh_c))
pill(C1[0] + 0.05, C1[1], 0, RED, 'Behind', '<身后字小标>')
sfx(T_C - 0.4, 'hit', 1.0); shake(T_C - 0.35, 12); flash(T_C - 0.4, YEL, 0.14, 9)
