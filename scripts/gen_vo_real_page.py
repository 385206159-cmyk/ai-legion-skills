import asyncio, json, os, subprocess, sys
import edge_tts

OUT = r"F:\cc\products\_dsh_home\out\screen\vo"
os.makedirs(OUT, exist_ok=True)

LINES = [
 "这条视频不讲价格，讲一个页面里到底装了什么。",
 "这是给一家管件厂做的首页。第一屏只干一件事：他是做什么的，做了多久。",
 "数字不是装饰。二十二年，三台光谱仪，正负零点零五毫米。",
 "右边这块，是本批出厂记录：材质、规格、光谱、打压。",
 "采购下单之前，最先看的就是这里，能不能对得上。",
 "往下滚，客户最常问的三件事，被拆成了三张卡。",
 "再往下是工艺链：下料、成型、检验、出厂，一件一条。",
 "最后一行小字：支持来图打样。",
 "页面不负责好看。它负责让采购在三十秒里，相信你。",
]

VOICE = "zh-CN-YunxiNeural"

async def main():
    meta = []
    for i, t in enumerate(LINES, 1):
        mp3 = os.path.join(OUT, f"l{i}.mp3")
        c = edge_tts.Communicate(t, VOICE, rate="+8%", volume="+0%")
        await c.save(mp3)
        d = subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",mp3],
                           capture_output=True, text=True).stdout.strip()
        meta.append({"i": i, "text": t, "file": mp3, "dur": round(float(d), 3)})
        print(i, round(float(d),2), t)
    json.dump(meta, open(os.path.join(OUT, "meta.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)

asyncio.run(main())
