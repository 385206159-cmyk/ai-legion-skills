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
  ctaText?: string;
  ctaSub?: string;
  zoom?: number;
  flip?: boolean;
  variant?: 'miss' | 'hit';
  data?: CardData;
};

// 由 build_episode.py 生成 · 话题 no-inquiry · 站上一年，一共八十次
// 每镜长度 = 台词音频 + 0.15s；素材已裁到同长，切在话音落下处。
export const SHOTS: Shot[] = [
  {"id": "s1", "from": 0, "to": 87, "kind": "host", "clip": "no-inquiry/n1", "audio": "vo/no-inquiry/n1", "who": "李总 · 建材装修老板", "line": "咱那网站，上线一年了。"},
  {"id": "s2", "from": 87, "to": 183, "kind": "phone", "variant": "miss", "data": {"query": "富阳 装修 哪家好", "sources": "AI 回答 · 参考了 9 个页面", "headline": "前三家，点进去都能看到：", "rows": [{"name": "同行 A（杭州）", "sub": "在建工地 6 个 · 每周更新"}, {"name": "同行 B（余杭）", "sub": "报价单样本 · 辅材写品牌"}, {"name": "同行 C（富阳）", "sub": "完工实拍 · 业主评价"}, {"name": "我们的站", "sub": "首页一张图，一句「专业建站」"}], "verdict": "不是没人装修。是搜的人没看见咱。"}},
  {"id": "s3", "from": 183, "to": 229, "kind": "host", "clip": "no-inquiry/n2", "audio": "vo/no-inquiry/n2", "who": "小林 · 公司员工", "line": "咋了？"},
  {"id": "s4", "from": 229, "to": 318, "kind": "host", "clip": "no-inquiry/n3", "audio": "vo/no-inquiry/n3", "who": "李总 · 建材装修老板", "line": "后台我看了，八十次访问。"},
  {"id": "s5", "from": 318, "to": 423, "kind": "host", "clip": "no-inquiry/n4", "audio": "vo/no-inquiry/n4", "who": "小林 · 公司员工", "line": "八十？那不就是没人看。"},
  {"id": "s6", "from": 423, "to": 542, "kind": "host", "clip": "no-inquiry/n5", "audio": "vo/no-inquiry/n5", "who": "李总 · 建材装修老板", "line": "当初做的时候，人说做好就有人搜到。"},
  {"id": "s7", "from": 542, "to": 694, "kind": "host", "clip": "no-inquiry/n6", "audio": "vo/no-inquiry/n6", "who": "小林 · 公司员工", "line": "人家搜的是「富阳装修哪家好」，咱站上没这几个字。"},
  {"id": "s8", "from": 694, "to": 782, "kind": "host", "clip": "no-inquiry/n7", "audio": "vo/no-inquiry/n7", "who": "李总 · 建材装修老板", "line": "那这一年，算是白做了。"},
  {"id": "s9", "from": 782, "to": 887, "kind": "form", "data": {"title": "客户搜的那句话，站上得有", "titleSub": "少一个词，就少一次被找到", "formItems": [{"label": "他搜的那句", "note": "「富阳 装修 哪家好」"}, {"label": "页面上要出现", "note": "富阳 · 装修 · 报价 · 工期"}, {"label": "配得上的东西", "note": "工地照片、报价单、完工时间"}, {"label": "能点的地方", "note": "电话、微信、地址，一点就通"}], "formFooter": "写的词，得跟客户嘴里的一样"}},
  {"id": "s10", "from": 887, "to": 965, "kind": "days", "data": {"big": "80 次", "bigPrefix": "一年访问", "bigSuffix": "", "list": ["其中一半是自己点的", "真搜进来的，坐不满一桌"], "tail": "站没坏。是门口没挂招牌"}},
  {"id": "s11", "from": 965, "to": 1061, "kind": "phone", "variant": "hit", "data": {"query": "富阳 装修 哪家好", "sources": "AI 回答 · 参考了 9 个页面", "headline": "把那几个词写上之后：", "rows": [{"name": "佑心宁容（富阳）", "sub": "工地 12 个 · 报价有样本 · 工期写明", "hit": true}, {"name": "同行 A（杭州）", "sub": "在建工地 6 个 · 每周更新"}, {"name": "同行 B（余杭）", "sub": "报价单样本 · 辅材写品牌"}], "verdict": "同一个站，改的是字，不是装修。"}},
  {"id": "s12", "from": 1061, "to": 1166, "kind": "host", "clip": "no-inquiry/n8", "audio": "vo/no-inquiry/n8", "who": "李总 · 建材装修老板", "line": "你搜一下自己厂名，看第几页有。", "cta": true, "ctaText": "搜自己厂名", "ctaSub": "翻到第几页"},
];

export const TOTAL = SHOTS[SHOTS.length - 1].to;
export const CUTS = SHOTS.slice(1).map((s) => s.from);
export const PAGES = SHOTS.length;
