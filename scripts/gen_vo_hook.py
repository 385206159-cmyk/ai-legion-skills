import asyncio, os, subprocess
import edge_tts

OUT = r"F:\cc\products\_dsh_home\out\screen\vo_open"
os.makedirs(OUT, exist_ok=True)
LINES = {
 "o1": "这条视频不讲价格。",
 "o2": "讲一个页面里到底装了什么。",
}
async def main():
    for k, t in LINES.items():
        mp3 = os.path.join(OUT, k + ".mp3")
        c = edge_tts.Communicate(t, "zh-CN-YunxiNeural", rate="+8%")
        await c.save(mp3)
        d = subprocess.run([r"C:\Tools\ffmpeg\bin\ffprobe.exe","-v","error","-show_entries","format=duration",
                            "-of","csv=p=0",mp3], capture_output=True, text=True).stdout.strip()
        print(k, round(float(d),2), t)
asyncio.run(main())
