# -*- coding: utf-8 -*-
"""CosyVoice2 零样本克隆：把真人一段 10~20s 录音，克隆成同样音色、可换文案的配音。

为什么需要它：H3 输出的音轨是 audio VAE 重建的（与原声相关 r≈0），
TTS 素材又必然带 AI 味。克隆不是「换一个人」，是把真人音色留下来、
把韵律换成播音习惯，这是口播片听起来像人的唯一稳的路。

环境要求（踩过坑，务必照做）：
  1. tts_venv 里 transformers 必须是 4.51.3 + tokenizers 0.21.1。
     装成 transformers 5.x 会把 LLM 权重按 bf16 加载，输出全是「河河河」的乱码。
  2. 参考音按整句切，文字与音频严格对应；长度 9~17 秒最佳。
  3. 不要用 inference_instruct2 —— 这个版本的 instruct2 会把指令念出来。
     韵律靠 speed + 标点控制。

用法：
  python clone_voice_cosy.py --ref a.wav --ref-text "参考音原话" \
      --text "要念的文案" --out x.wav --speed 0.92 [--dsp]
"""
import argparse
import os
import subprocess
import sys

SRC = r"F:\cc\vp\models\CosyVoice-main"
sys.path.insert(0, os.path.join(SRC, "third_party", "Matcha-TTS"))
sys.path.insert(0, SRC)

MODEL = r"F:\cc\vp\models\CosyVoice2-0.5B"
FF = r"C:\Tools\ffmpeg\bin\ffmpeg.exe"

# 磁性链：胸腔 +2.2dB@130 / 去闷 -1.5dB@430 / 通透 +2dB@3k / 空气 +1.2dB@9k
# 并行压缩 0.55 提高密度 + 11/23ms 早期反射给空间
DSP = ("equalizer=f=130:t=1.1:w=1.4:g=2.2,"
       "equalizer=f=430:t=1.1:w=1.6:g=-1.5,"
       "equalizer=f=3000:t=1.0:w=1.8:g=2.0,"
       "equalizer=f=9000:t=1.0:w=2.0:g=1.2,"
       "asplit=2[main][c];"
       "[c]acompressor=threshold=-28dB:ratio=4:attack=6:release=180:makeup=1.0[a];"
       "[main][a]amix=inputs=2:weights=1 0.55:normalize=0,"
       "aecho=1.0:0.9:11|23:0.10|0.05,"
       "loudnorm=I=-16:TP=-1.5:LRA=9")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", required=True, help="参考音（任意格式，任意采样率）")
    ap.add_argument("--ref-text", required=True, help="参考音逐字稿，必须与音频严格对应")
    ap.add_argument("--text", required=True, help="要生成的文案")
    ap.add_argument("--out", required=True, help="输出路径，.wav 或 .m4a")
    ap.add_argument("--speed", type=float, default=0.92)
    ap.add_argument("--dsp", action="store_true", help="再过一遍磁性链")
    a = ap.parse_args()

    tmp = os.path.splitext(a.out)[0] + ".raw24k.wav"
    import torch
    import torchaudio
    from cosyvoice.cli.cosyvoice import CosyVoice2

    m = CosyVoice2(MODEL, load_jit=False, load_trt=False, load_vllm=False, fp16=False)
    dt = next(m.model.llm.parameters()).dtype
    if str(dt) != "torch.float32":
        m.model.llm.float()
        print("WARN llm dtype %s -> cast float32" % dt, file=sys.stderr)

    outs = list(m.inference_zero_shot(a.text, a.ref_text, a.ref, stream=False, speed=a.speed))
    if not outs:
        print("ERROR: 模型没有产生音频", file=sys.stderr)
        return 2
    audio = torch.cat([o["tts_speech"] for o in outs], dim=1)
    torchaudio.save(tmp, audio, 24000)

    af = "afftdn=nf=-40:tn=1," + (DSP if a.dsp else "loudnorm=I=-16:TP=-1.5:LRA=9")
    codec = ["-c:a", "aac", "-b:a", "192k"] if a.out.lower().endswith(".m4a") else ["-c:a", "pcm_s16le"]
    subprocess.run([FF, "-y", "-v", "error", "-i", tmp, "-af", af,
                    "-ac", "1", "-ar", "48000"] + codec + [a.out], check=True)
    os.remove(tmp)
    print("OK %s %.2fs" % (a.out, audio.shape[1] / 24000))
    return 0


if __name__ == "__main__":
    sys.exit(main())
