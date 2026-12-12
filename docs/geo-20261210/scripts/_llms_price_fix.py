# -*- utf-8 -*-
"""llms.txt 去旧价格档位（服务器端）"""
import sys
P = "/srv/leadgen/llms.txt"
s = open(P, encoding="utf-8").read()
pairs = [
    ("AI 本地化部署：9800 / 29800 / 68000。", "AI 本地化部署：按配置报价。"),
    ("内容代运营：2800 / 4800 / 8800 每月。", "内容代运营：按月报价，条数写进合同。"),
    ("AI 本地化部署（9800 / 29800 / 68000 元）、内容代运营（2800 / 4800 / 8800 元每月）",
     "AI 本地化部署（按配置报价）、内容代运营（按月报价）"),
]
for a, b in pairs:
    if a in s:
        s = s.replace(a, b)
        print("替换:", a[:18])
    else:
        print("未命中:", a[:18])
left = [n for n in ["2800", "4800", "8800", "9800", "29800", "68000", "12800"] if n in s]
print("残留:", left, "字节:", len(s.encode()))
if "--all" in sys.argv and not left:
    open(P, "w", encoding="utf-8").write(s)
    print("已写入")
