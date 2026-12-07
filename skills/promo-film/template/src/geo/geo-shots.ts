export type Shot =
  | { from: number; to: number; kind: 'open'; brand: string; sub: string }
  | { from: number; to: number; kind: 'assert'; lines: string[]; accent: string }
  | { from: number; to: number; kind: 'step'; no: string; title: string; note: string }
  | { from: number; to: number; kind: 'scale'; title: string; labels: string[]; cur: number }
  | { from: number; to: number; kind: 'cols'; title: string; cols: { no: string; text: string; note: string }[] }
  | { from: number; to: number; kind: 'flow'; title: string; steps: string[] }
  | { from: number; to: number; kind: 'outro'; brand: string; cmd: string; note: string };

export const FPS = 30;

// 时间线由旁白实测时长驱动（voice.json），改旁白必须重跑 build_shots.py
export const SHOTS: Shot[] = [
  { from: 0, to: 142, kind: 'open', brand: 'AI 可见性自测', sub: 'GEO · 全国 / 全球通用' },
  { from: 142, to: 246, kind: 'assert', lines: ['客户不再只搜百度', '他们直接问 AI'], accent: '问 AI' },
  { from: 246, to: 409, kind: 'assert', lines: ['AI 只念几个名字', '没念到你，单就没了'], accent: '单就没了' },
  { from: 409, to: 562, kind: 'step', no: '01', title: '写下 10 个问题', note: '客户最常问的，写采购问题，不写产品词' },
  { from: 562, to: 704, kind: 'step', no: '02', title: '数你出现几次', note: '同一个问题只问一次，出现一次记一笔' },
  { from: 704, to: 907, kind: 'scale', title: '出现次数，就是你的位置', labels: ['0 次', '1–2 次', '3 次以上'], cur: 1 },
  { from: 907, to: 1090, kind: 'cols', title: '读不到，就这三个原因', cols: [
      { no: '01', text: '抓不走', note: '结构乱·参数是图' },
      { no: '02', text: '对不上', note: '官网地图各说各' },
      { no: '03', text: '没人提', note: '没有第三方背书' },
    ] },
  { from: 1090, to: 1282, kind: 'flow', title: '改，也分三步', steps: ['能抓', '一致', '铺量'] },
  { from: 1282, to: 1447, kind: 'outro', brand: 'GEO 可见性自测', cmd: '评论区打「可见性」', note: '把这份 10 问句体检表发你' },
];

export const TOTAL = 1447;

export const PAGES = SHOTS.length;

export const pageOf = (frame: number) => {
  const i = SHOTS.findIndex((s) => frame >= s.from && frame < s.to);
  return i < 0 ? PAGES - 1 : i;
};
