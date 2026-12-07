# -*- coding: utf-8 -*-
"""把合成音效按拍点铺到 BGM 床上，同时输出 mix.wav（全轨）与 sfx.wav（纯音效，供量片做 --nobgm）。

用法：
  python mix_sfx.py --film C:\\Users\\xxx\\zm-work\\zm-promo-freedom\\films\\<slug> [--cues cues.json]

约定：
  <film>\\video\\public\\bed_norm.wav   已做 loudnorm 的节奏床（-14 LUFS 左右）
  <film>\\audio\\sfx\\                    zm_sfx_synth.py 生成的音效
  <film>\\out\\cues.json                本次写出的音效点位表（下次可用 --cues 覆盖）
"""
import argparse
import json
import os
import wave

import numpy as np

SR = 48000

DEFAULT_CUES = [
    (0.10, 'fly_big.wav', 0.55, '片头推入', False),
    (2.90, 'fly_long.wav', 0.70, '第一处甩切', True),
    (7.90, 'drop.wav', 0.80, '转折重击', True),
    (10.90, 'fly_big.wav', 0.85, '主体飞入', True),
    (13.90, 'click.wav', 0.50, '落定', False),
    (15.90, 'drop_s.wav', 0.60, '段落开场', True),
    (21.90, 'drop_s.wav', 0.65, '数字段开场', True),
    (26.55, 'drop.wav', 0.85, '大数字定住', True),
    (27.90, 'drop.wav', 0.70, '落版', True),
]


def read_wav(p):
    w = wave.open(p, 'rb')
    n, ch, sw = w.getnframes(), w.getnchannels(), w.getsampwidth()
    raw = w.readframes(n)
    w.close()
    x = np.frombuffer(raw, '<i2').astype(np.float32) / 32768
    return x.reshape(-1, ch).mean(1) if ch > 1 else x


def write(p, y):
    w = wave.open(p, 'wb')
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((y * 32767).astype('<i2').tobytes())
    w.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--film', required=True, help='films/<slug> 目录')
    ap.add_argument('--cues', help='已有 cues.json；不给就用 DEFAULT_CUES')
    a = ap.parse_args()

    base = os.path.abspath(a.film)
    pub = os.path.join(base, 'video', 'public')
    sfx_dir = os.path.join(base, 'audio', 'sfx')
    out_dir = os.path.join(base, 'out')
    os.makedirs(out_dir, exist_ok=True)

    if a.cues and os.path.exists(a.cues):
        raw = json.load(open(a.cues, encoding='utf-8'))['音效']
        cues = [(c['时间'], c['音效'], c.get('增益', 0.6), c.get('画面', ''), bool(c.get('同步点')))
                for c in raw]
    else:
        cues = DEFAULT_CUES

    bed = read_wav(os.path.join(pub, 'bed_norm.wav'))
    n_total = len(bed)
    sfx = np.zeros(n_total, np.float32)
    used = 0
    for t, fn, gain, label, _ in cues:
        p = os.path.join(sfx_dir, fn)
        if not os.path.exists(p):
            print('缺音效，跳过：', fn)
            continue
        x = read_wav(p)
        i0 = int(t * SR)
        seg = x[: max(0, n_total - i0)]
        if len(seg):
            sfx[i0:i0 + len(seg)] += seg * gain
            used += 1

    raw_mix = bed + sfx
    peak = float(np.abs(raw_mix).max())
    scale = 0.89 / peak if peak > 0.89 else 1.0
    mix = raw_mix * scale
    write(os.path.join(pub, 'mix.wav'), mix)
    write(os.path.join(pub, 'sfx.wav'), sfx * scale)

    json.dump({'音效': [
        {'时间': t, '音效': fn, '画面': label, '同步点': sync, '增益': gain}
        for t, fn, gain, label, sync in cues
    ]}, open(os.path.join(out_dir, 'cues.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    print(f'铺了 {used}/{len(cues)} 条音效；mix 峰值 {float(np.abs(mix).max()):.3f}；'
          f'缩放 {scale:.3f}；同步点 {sum(1 for c in cues if c[4])} 个')


if __name__ == '__main__':
    main()
