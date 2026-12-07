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

// 由 build_episode.py 生成 · 话题 ai-replace · 客户走之前问了一句
// 每镜长度 = 台词音频 + 0.15s；素材已裁到同长，切在话音落下处。
export const SHOTS: Shot[] = [
  {"id": "s1", "from": 0, "to": 118, "kind": "host", "clip": "ai-replace/n1", "audio": "vo/ai-replace/n1", "who": "陈 · 五金厂老板", "line": "昨天客户走之前，问了我一句。"},
  {"id": "s2", "from": 118, "to": 214, "kind": "phone", "variant": "miss", "data": {"query": "富阳 网站建设 哪家靠谱", "sources": "AI 回答 · 参考了 11 个页面", "headline": "它念了这四家：", "rows": [{"name": "同行 A（杭州）", "sub": "12 年 · 案例 60 个 · 有评价"}, {"name": "同行 B（余杭）", "sub": "流程写清 · 有交付样本"}, {"name": "同行 C（富阳）", "sub": "地址电话都挂在官网上"}, {"name": "我们（建站三年）", "sub": "就一句「专业建站」"}], "verdict": "四家都有东西可念。就咱没有。"}},
  {"id": "s3", "from": 214, "to": 264, "kind": "host", "clip": "ai-replace/n2", "audio": "vo/ai-replace/n2", "who": "小林 · 公司员工", "line": "问啥？"},
  {"id": "s4", "from": 264, "to": 390, "kind": "host", "clip": "ai-replace/n3", "audio": "vo/ai-replace/n3", "who": "陈 · 五金厂老板", "line": "AI 都会做网站了，还找你们干啥。"},
  {"id": "s5", "from": 390, "to": 445, "kind": "host", "clip": "ai-replace/n4", "audio": "vo/ai-replace/n4", "who": "小林 · 公司员工", "line": "你咋说的？"},
  {"id": "s6", "from": 445, "to": 568, "kind": "host", "clip": "ai-replace/n5", "audio": "vo/ai-replace/n5", "who": "陈 · 五金厂老板", "line": "我说你别听我讲，你自己搜一句。"},
  {"id": "s7", "from": 568, "to": 624, "kind": "host", "clip": "ai-replace/n6", "audio": "vo/ai-replace/n6", "who": "小林 · 公司员工", "line": "搜的啥？"},
  {"id": "s8", "from": 624, "to": 786, "kind": "host", "clip": "ai-replace/n7", "audio": "vo/ai-replace/n7", "who": "陈 · 五金厂老板", "line": "富阳网站建设哪家靠谱。它念了四家。"},
  {"id": "s9", "from": 786, "to": 891, "kind": "form", "data": {"title": "被念到的几家，都有这几样", "titleSub": "不是文案好，是有东西可查", "formItems": [{"label": "做过谁", "note": "案例页，带行业和年份"}, {"label": "多少钱", "note": "写区间，别只写「面议」"}, {"label": "谁负责", "note": "出问题找谁，写名字"}, {"label": "多久", "note": "交付工期，写天数"}], "formFooter": "四样占三样，才会被念"}},
  {"id": "s10", "from": 891, "to": 969, "kind": "days", "data": {"big": "4 样", "bigPrefix": "客户开口之前，先看", "bigSuffix": "", "list": ["案例", "价格", "人", "工期"], "tail": "缺一样，就少一次被念到的机会"}},
  {"id": "s11", "from": 969, "to": 1065, "kind": "phone", "variant": "hit", "data": {"query": "富阳 网站建设 哪家靠谱", "sources": "AI 回答 · 参考了 11 个页面", "headline": "补齐之后，同一句搜索：", "rows": [{"name": "佑心宁容（富阳）", "sub": "3 年 40 单 · 报价有区间 · 工期写明", "hit": true}, {"name": "同行 A（杭州）", "sub": "12 年 · 案例 60 个 · 有评价"}, {"name": "同行 B（余杭）", "sub": "流程写清 · 有交付样本"}], "verdict": "AI 不缺会干活的，缺能查的。"}},
  {"id": "s12", "from": 1065, "to": 1164, "kind": "host", "clip": "ai-replace/n8", "audio": "vo/ai-replace/n8", "who": "陈 · 五金厂老板", "line": "没一家是光会做网站的。", "cta": true, "ctaText": "搜一次自己公司名", "ctaSub": "看第几页出现"},
];

export const TOTAL = SHOTS[SHOTS.length - 1].to;
export const CUTS = SHOTS.slice(1).map((s) => s.from);
export const PAGES = SHOTS.length;
