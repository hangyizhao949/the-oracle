import { Link } from "react-router-dom";

const archiveEntries = [
  { date: "Today", question: "How can I move with more clarity?", cards: "The Mountain · The Emerald Tablet · The Star" },
  { date: "Demo record", question: "What wants a gentler beginning?", cards: "The Fool · The Moon · The Sun" },
];

export function ArchivePage() {
  return <div className="page page--archive"><section className="archive-page container"><p className="eyebrow">A private library</p><h1>Questions<br /><em>you have kept.</em></h1><p className="lede">A visual preview of the Archive. Authentication and saved Reading persistence are not active in this demo.</p><div className="archive-list">{archiveEntries.map((entry) => <article className="archive-entry" key={entry.question}><span>{entry.date}</span><h2>{entry.question}</h2><p>{entry.cards}</p><Link className="text-link" to="/reading">Open demo Reading ↗</Link></article>)}</div></section></div>;
}
