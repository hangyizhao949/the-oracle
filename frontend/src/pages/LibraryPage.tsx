import { Link } from "react-router-dom";

const traditions = [
  { key: "iching", name: "I Ching", descriptor: "Change & balance", line: "Classical line texts and images of stillness, movement, and timing." },
  { key: "alchemy", name: "Alchemy / Hermetic", descriptor: "Transformation", line: "Laboratory traditions, philosophical texts, and the language of correspondence." },
  { key: "tarot", name: "Tarot", descriptor: "Reflection", line: "Early card-game history alongside later visual and divinatory developments." },
  { key: "nordic", name: "Nordic Runes", descriptor: "Strength & path", line: "Rune poems, inscriptions, and medieval mythological literature." },
  { key: "astrology", name: "Western Astrology", descriptor: "Cycles & timing", line: "Astronomical observation and historically situated astrological doctrines." },
];

export function LibraryPage() {
  return <div className="page page--library"><section className="library-page container"><p className="eyebrow">Five ways of seeing</p><h1>A living<br /><em>library.</em></h1><p className="lede">Explore the traditions behind the demo cards. Historical evidence, later interpretation, and original editorial writing are kept distinct.</p><div className="library-grid">{traditions.map((tradition) => <article className={`library-entry library-entry--${tradition.key}`} key={tradition.key}><span className="library-entry__index">0{traditions.indexOf(tradition) + 1}</span><div><h2>{tradition.name}</h2><p className="library-entry__descriptor">{tradition.descriptor}</p><p>{tradition.line}</p></div><Link aria-label={`Explore ${tradition.name}`} className="text-link" to="/archive">Explore ↗</Link></article>)}</div><p className="field-hint library-page__note">Demo overview · cultural records remain governed by the knowledge foundation.</p></section></div>;
}
