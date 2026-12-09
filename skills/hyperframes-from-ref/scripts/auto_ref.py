import sys, os, json, re, subprocess

TOOLS = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
NODE = r'F:\cc\products\_dsh_home\tools\node-v22.23.2-win-x64\node.exe'
HF = r'F:\cc\products\_dsh_home\hf\node_modules\hyperframes\bin\hyperframes.mjs'
BROWSER = r'C:\Program Files\Google\Chrome\Application\chrome.exe'


def run(cmd, cwd=None):
    env = dict(os.environ)
    env['HYPERFRAMES_BROWSER_PATH'] = BROWSER
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', env=env)
    return p.returncode, ((p.stdout or '') + (p.stderr or ''))


UI_NOISE = re.compile(
    r'静音|播放|全屏|倍速|访问|观看|评论|点赞|分享|关注|私信|设置|更多|'
    r'watch|tier list|ranking|existence|messenger', re.I)
CJK = re.compile(r'[\u4e00-\u9fff]')


def score(c):
    return c['h_ratio'] * 900 + min(c['hits'], 3) * 120 + c['area'] / 1500


def pick(cands):
    ok = [c for c in cands if not c['sub'] and not UI_NOISE.search(c['text'])
          and 3 <= len(c['text']) <= 10 and 0.06 <= c['sy'] <= 0.78]
    zh = [c for c in ok if CJK.search(c['text'])]
    if zh:
        ok = zh
    if not ok:
        return None
    ok.sort(key=score, reverse=True)
    t = re.split(r'[+＋：:]', ok[0]['text'])[0].strip()
    t = re.sub(r'[（(].*$|[，,。.、！!]$', '', t).strip()
    return t[:8] if t else None


def main():
    structure, mp4, proj = sys.argv[1], sys.argv[2], sys.argv[3]
    do_render = '--render' in sys.argv
    fps = '30'

    # 1. 先出一版骨架工程（此时段名是默认名，只用来拿边界）
    rc, log = run([PY, os.path.join(TOOLS, 'ref_to_project.py'), structure, proj])
    if rc != 0:
        print('[X] step1 ref_to_project failed\n' + log[-800:])
        return 2
    segs = os.path.join(proj, 'segments.json')

    # 2. 抽帧 OCR 出段名候选
    cand_json = os.path.join(proj, 'label_candidates.json')
    rc, log = run([PY, os.path.join(TOOLS, 'segment_label.py'), structure, mp4, cand_json, segs])
    if rc != 0:
        print('[X] step2 segment_label failed\n' + log[-800:])
        return 2

    # 3. 自动选名（草稿）；给了 --names 就用指定名
    data = json.load(open(cand_json, encoding='utf-8'))
    overrides = None
    if '--names' in sys.argv:
        overrides = json.load(open(sys.argv[sys.argv.index('--names') + 1], encoding='utf-8'))
    names = []
    for i, s in enumerate(data['segments']):
        if overrides and i < len(overrides) and overrides[i]:
            names.append(overrides[i])
        else:
            names.append(pick(s['candidates']) or f'段{s["id"]}')
    print('NAMES', json.dumps(names, ensure_ascii=False))
    auto_path = os.path.join(proj, 'segs_auto.json')
    json.dump(names, open(auto_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    # 4. 用真实段名重生成
    rc, log = run([PY, os.path.join(TOOLS, 'ref_to_project.py'), structure, proj, '--segments', auto_path])
    if rc != 0:
        print('[X] step3 rebuild failed\n' + log[-800:])
        return 2
    print(log.strip().splitlines()[-8:] and '\n'.join(log.strip().splitlines()[-8:]))

    # 5. check
    rc, log = run([NODE, HF, 'check', '.'], cwd=proj)
    verdict = 'passed' if 'Check passed' in log else 'FAILED'
    print(f'CHECK {verdict}')

    # 6. 渲染
    outmp4 = os.path.join(proj, 'renders', os.path.basename(proj) + '.mp4')
    if do_render:
        st = json.load(open(structure, encoding='utf-8'))
        fps = str(int(round(st.get('fps') or 30)))
        rc, log = run([NODE, HF, 'render', '.', '-o', outmp4, '-q', 'draft', '-w', '1', '--fps', fps], cwd=proj)
        print('RENDER rc=%d %s' % (rc, outmp4 if os.path.exists(outmp4) else 'missing'))
    return 0


sys.exit(main())
