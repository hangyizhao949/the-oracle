import { Link } from "react-router-dom";
import { BilingualText } from "../components/ui/BilingualText";

const traditions = [
  { key: "iching", name: "I Ching", nameZh: "易经", descriptor: "Change & balance", descriptorZh: "变化与平衡", line: "Classical line texts and images of stillness, movement, and timing.", lineZh: "经典爻辞与关于静止、行动和时机的意象。" },
  { key: "alchemy", name: "Alchemy / Hermetic", nameZh: "炼金术与赫尔墨斯传统", descriptor: "Transformation", descriptorZh: "转化", line: "Laboratory traditions, philosophical texts, and the language of correspondence.", lineZh: "实验传统、哲学文本，以及关于对应关系的语言。" },
  { key: "tarot", name: "Tarot", nameZh: "塔罗", descriptor: "Reflection", descriptorZh: "反思", line: "Early card-game history alongside later visual and divinatory developments.", lineZh: "早期纸牌游戏史，以及后来的视觉与占卜发展。" },
  { key: "nordic", name: "Nordic Runes", nameZh: "北欧符文", descriptor: "Strength & path", descriptorZh: "力量与道路", line: "Rune poems, inscriptions, and medieval mythological literature.", lineZh: "符文诗、铭文，以及中世纪神话文学。" },
  { key: "astrology", name: "Western Astrology", nameZh: "西方占星", descriptor: "Cycles & timing", descriptorZh: "周期与时机", line: "Astronomical observation and historically situated astrological doctrines.", lineZh: "天文观察与置于历史语境中的占星学说。" },
];

export function LibraryPage() {
  return <div className="page page--library"><section className="library-page container"><BilingualText as="p" className="eyebrow" english="Five ways of seeing" chinese="五种观看方式" /><BilingualText as="h1" english={<>A living<br /><em>library.</em></>} chinese="一座活的文化库。" /><BilingualText as="p" className="lede" english="Explore the traditions behind the demo cards. Historical evidence, later interpretation, and original editorial writing are kept distinct." chinese="探索演示卡片背后的传统。历史证据、后来的解释与原创编辑文字彼此分开。" /><div className="library-grid">{traditions.map((tradition) => <article className={`library-entry library-entry--${tradition.key}`} key={tradition.key}><span className="library-entry__index">0{traditions.indexOf(tradition) + 1}</span><div><BilingualText as="h2" english={tradition.name} chinese={tradition.nameZh} /><BilingualText as="p" className="library-entry__descriptor" english={tradition.descriptor} chinese={tradition.descriptorZh} /><BilingualText as="p" english={tradition.line} chinese={tradition.lineZh} /></div><Link aria-label={`Explore ${tradition.name} / 探索${tradition.nameZh}`} className="text-link" to="/archive"><BilingualText english="Explore ↗" chinese="探索 ↗" /></Link></article>)}</div><BilingualText as="p" className="field-hint library-page__note" english="Public demo overview · cultural records remain governed by the knowledge foundation." chinese="公开演示概览 · 文化记录仍由知识基础治理。" /></section></div>;
}
