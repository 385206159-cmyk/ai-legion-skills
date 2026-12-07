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

// 由 build_episode.py 生成 · 话题 price · 客户拿着别人的报价单来压价
// 每镜长度 = 台词音频 + 0.15s；素材已裁到同长，切在话音落下处。
export const SHOTS: Shot[] = [
  {"id": "s1", "from": 0, "to": 159, "kind": "host", "clip": "price/n1", "audio": "vo/price/n1", "who": "陈 · 老板", "line": "客户把别人的报价单直接甩我脸上，三千八。", "note": "一条微信，连句客气话都没有。"},
  {"id": "s2", "from": 159, "to": 255, "kind": "phone", "variant": "miss", "data": {"query": "网站建设 报价 明细", "sources": "AI 回答 · 已检索 9 个来源", "headline": "同样的需求，搜出来的报价是这样：", "rows": [{"name": "模板站 · 3800 元", "sub": "含建站 · 不含内容 · 不含推广"}, {"name": "套餐站 · 5800 元", "sub": "含建站 · 送三个月维护"}, {"name": "定制站 · 12000 元起", "sub": "按页面计价 · 内容另算"}, {"name": "全包 · 19800 元", "sub": "建站 + 内容 + 推广"}], "verdict": "四种价 · 没有一种写清「谁负责结果」"}},
  {"id": "s3", "from": 255, "to": 319, "kind": "host", "clip": "price/n2", "audio": "vo/price/n2", "who": "小林 · 员工", "line": "我们报八千。", "note": "中间那四千二，客户看不见。"},
  {"id": "s4", "from": 319, "to": 425, "kind": "host", "clip": "price/n3", "audio": "vo/price/n3", "who": "陈 · 老板", "line": "我这价，一分都没多要。", "note": "他报的是建个站，我报的是能被人搜到。"},
  {"id": "s5", "from": 425, "to": 540, "kind": "host", "clip": "price/n4", "audio": "vo/price/n4", "who": "小林 · 员工", "line": "他不是嫌贵，他是看不出差在哪。", "note": "看不见的东西，就只能比价格。"},
  {"id": "s6", "from": 540, "to": 621, "kind": "host", "clip": "price/n5", "audio": "vo/price/n5", "who": "陈 · 老板", "line": "那怎么让他看出来？"},
  {"id": "s7", "from": 621, "to": 784, "kind": "host", "clip": "price/n6", "audio": "vo/price/n6", "who": "小林 · 员工", "line": "把交付摊开：谁写内容，谁盯结果，出不来怎么办。"},
  {"id": "s8", "from": 784, "to": 889, "kind": "form", "data": {"sources": "报价单 · 逐项对照", "title": "四千二的差", "titleSub": "到底差在哪三项", "formItems": [{"label": "内容谁来写", "note": "低价只给模板，字要你自己填"}, {"label": "结果谁来盯", "note": "没人看排名，做完就交差"}, {"label": "做不出来怎么办", "note": "合同里没有这一条"}], "formFooter": "这三项不写进合同，价格就只剩数字。"}},
  {"id": "s9", "from": 889, "to": 967, "kind": "days", "data": {"big": "21", "list": ["交付清单逐条签字", "每周一次排名截图", "做不出来的退哪部分"], "tail": "先谈清这三件，再谈钱"}},
  {"id": "s10", "from": 967, "to": 1063, "kind": "phone", "variant": "hit", "data": {"query": "网站建设 报价 明细", "sources": "AI 回答 · 已检索 9 个来源", "headline": "把交付写清楚之后，同一句搜索变成这样：", "rows": [{"name": "佑心宁容（富阳）", "sub": "报价单附交付清单 · 三项责任到人", "hit": true}, {"name": "模板站 · 3800 元", "sub": "含建站 · 不含内容 · 不含推广"}, {"name": "套餐站 · 5800 元", "sub": "含建站 · 送三个月维护"}], "verdict": "价格一样摆着，只有我们把责任写进去了。"}},
  {"id": "s11", "from": 1063, "to": 1198, "kind": "host", "clip": "price/n7", "audio": "vo/price/n7", "who": "陈 · 老板", "line": "想看我们怎么摊？评论区打报价。", "cta": true, "ctaText": "评论区打「报价」", "ctaSub": "把你的报价单发来 · 当场拆三项"},
];

export const TOTAL = SHOTS[SHOTS.length - 1].to;
export const CUTS = SHOTS.slice(1).map((s) => s.from);
export const PAGES = SHOTS.length;
