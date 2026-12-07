export const FPS = 30;

export type Shot =
  | { from: number; to: number; kind: 'host'; clip: string; caption: string; tag: string }
  | { from: number; to: number; kind: 'hook'; lines: string[]; accent: string }
  | { from: number; to: number; kind: 'mech'; title: string }
  | { from: number; to: number; kind: 'bignum'; title: string; target: number; unit: string; note: string }
  | { from: number; to: number; kind: 'step'; no: string; title: string; note: string; icon: 'list' | 'ask' }
  | { from: number; to: number; kind: 'scale'; title: string; labels: string[]; cur: number }
  | { from: number; to: number; kind: 'reasons'; title: string; items: { no: string; text: string; note: string }[] }
  | { from: number; to: number; kind: 'hostout'; clip: string; caption: string; cmd: string; note: string };

/** 时间线由旁白实测时长驱动：每页 6 帧入画 + ceil(dur*30) + 10 帧收尾 */
export const SHOTS: Shot[] = [
  { from: 0, to: 169, kind: 'host', clip: 'host_n1', caption: '你的公司，在 AI 眼里可能根本不存在', tag: '01 — 判断' },
  { from: 169, to: 433, kind: 'mech', title: '它只念三个名字' },
  { from: 433, to: 664, kind: 'bignum', title: '可全国有这么多家企业在争', target: 61226, unit: '万户登记在册企业', note: '市场监管总局 2024 年底数据 · 它一次只念三个' },
  { from: 664, to: 796, kind: 'step', no: '01', title: '写下十个问题', note: '客户最常问的，写采购问题，不写产品词', icon: 'list' },
  { from: 796, to: 924, kind: 'step', no: '02', title: '一个一个去问', note: '同一个问题只问一次，出现一次记一笔', icon: 'ask' },
  { from: 924, to: 1122, kind: 'scale', title: '出现次数，就是你的位置', labels: ['0 次', '1–2 次', '3 次以上'], cur: 1 },
  { from: 1122, to: 1302, kind: 'reasons', title: '读不到，就这三个原因', items: [
      { no: '01', text: '抓不走', note: '结构乱，参数是图' },
      { no: '02', text: '对不上', note: '官网地图各说各' },
      { no: '03', text: '没人提', note: '没有第三方背书' },
    ] },
  { from: 1302, to: 1464, kind: 'hostout', clip: 'host_n8', caption: '想自己测一遍？', cmd: '可见性', note: '把这份 10 问句体检表发你' },
];

export const TOTAL = 1464;
export const PAGES = SHOTS.length;
export const pageOf = (frame: number) => {
  const i = SHOTS.findIndex((s) => frame >= s.from && frame < s.to);
  return i < 0 ? PAGES - 1 : i;
};
