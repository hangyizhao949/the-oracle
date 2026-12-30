import { Link } from "react-router-dom";
import { BilingualText } from "../components/ui/BilingualText";

const archiveEntries = [
  { date: "Today", question: "How can I move with more clarity?", cards: "The Mountain · The Emerald Tablet · The Star" },
  { date: "Demo record", question: "What wants a gentler beginning?", cards: "The Fool · The Moon · The Sun" },
];

export function ArchivePage() {
  return <div className="page page--archive"><section className="archive-page container"><BilingualText as="p" className="eyebrow" english="A private library" chinese="私人的文化库" /><BilingualText as="h1" english={<>Questions<br /><em>you have kept.</em></>} chinese="你留下的问题。" /><BilingualText as="p" className="lede" english="A visual preview of the Archive. Authentication and saved Reading persistence are not active in this public demo." chinese="这是档案的视觉预览。公开演示尚未启用身份验证或阅读保存功能。" /><div className="archive-list">{archiveEntries.map((entry) => <article className="archive-entry" key={entry.question}><BilingualText as="span" english={entry.date} chinese={entry.date === "Today" ? "今天" : "演示记录"} /><h2>{entry.question}</h2><p>{entry.cards}</p><Link className="text-link" to="/reading"><BilingualText english="Open demo Reading ↗" chinese="打开演示阅读 ↗" /></Link></article>)}</div></section></div>;
}
