export type ShotKind = 'host' | 'phone' | 'form' | 'days';

export type CardRow = { name: string; sub: string; hit?: boolean };

export type CardData = {
  query?: string;
  sources?: string;
  headline?: string;
  rows?: CardRow[];
  verdict?: string;
  title?: string;
  titleSub?: string;
  formItems?: { label: string; note: string }[];
  formFooter?: string;
  formNo?: string;
  big?: string;
  bigPrefix?: string;
  bigSuffix?: string;
  list?: string[];
  tail?: string;
};

export type Shot = {
  id: string;
  from: number;
  to: number;
  kind: ShotKind;
  clip?: string;
  audio?: string;
  who?: string;
  line?: string;
  note?: string;
  cta?: boolean;
  zoom?: number;
  flip?: boolean;
  variant?: 'miss' | 'hit';
  data?: CardData;
};


// v2：老板自己当客户搜品类词（不是搜自己公司名）。
// 每镜长度 = 台词音频 + 0.15s；素材已裁到同长，切在话音落下处。
export const SHOTS: Shot[] = [
  { id: 's1', from: 0, to: 129, kind: 'host', clip: 'n1', audio: 'vo2/n1', who: '陈 · 老板', line: '我搜「富阳网站建设」，它给我推了四家。', note: '他不是等人告诉他，是自己去搜了。' },
  { id: 's2', from: 129, to: 225, kind: 'phone', variant: 'miss' },
  { id: 's3', from: 225, to: 279, kind: 'host', clip: 'n2', audio: 'vo2/n2', who: '小林 · 员工', line: '没有我们。', note: '四家里，一家都不是我们。' },
  { id: 's4', from: 279, to: 351, kind: 'host', clip: 'n3', audio: 'vo2/n3', who: '陈 · 老板', line: '我们做了三年。', note: '做了三年，客户搜的时候，看不着。' },
  { id: 's5', from: 351, to: 477, kind: 'host', clip: 'n4', audio: 'vo2/n4', who: '小林 · 员工', line: '客户不搜公司名，客户只搜「哪家好」。', note: '战场，从来不在我们这边。' },
  { id: 's6', from: 477, to: 559, kind: 'host', clip: 'n5', audio: 'vo2/n5', who: '陈 · 老板', line: '那它凭什么念我们？' },
  { id: 's7', from: 559, to: 692, kind: 'host', clip: 'n6', audio: 'vo2/n6', who: '小林 · 员工', line: '官网它读不懂，信息对不上，它就不敢念。' },
  { id: 's8', from: 692, to: 797, kind: 'form' },
  { id: 's9', from: 797, to: 875, kind: 'days' },
  { id: 's10', from: 875, to: 971, kind: 'phone', variant: 'hit' },
  { id: 's11', from: 971, to: 1102, kind: 'host', clip: 'n7', audio: 'vo2/n7', who: '陈 · 老板', line: '想测？评论区打体检。', cta: true },
];

export const TOTAL = SHOTS[SHOTS.length - 1].to;
export const CUTS = SHOTS.slice(1).map((s) => s.from);
export const PAGES = SHOTS.length;

