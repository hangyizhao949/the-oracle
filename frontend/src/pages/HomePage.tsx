import { Link } from "react-router-dom";

import { growthAssetManifest } from "../data/talismanLab";

const examples = ["steady-growth", "mountain-sanctuary", "lotus-harmony"] as const;
const exampleAssets = ["bamboo_001", "mountain_001", "lotus_001"] as const;

export function HomePage() {
  return (
    <div className="page page--home studio-home">
      <section className="studio-home__hero container">
        <div className="studio-home__copy">
          <p className="eyebrow">THE TALISMAN STUDIO</p>
          <h1>Give your wish<br /><em>a form.</em></h1>
          <p className="lede">Begin with what is moving through you. The Oracle offers a culturally grounded starting point, then leaves the artistic decisions in your hands.</p>
          <Link className="button button--primary studio-home__cta" to="/studio/intention">Create Your Talisman <span aria-hidden="true">→</span></Link>
          <p className="studio-home__note">A reflective creative practice, not divination or prediction.</p>
        </div>
        <div className="studio-home__art" aria-label="Finished Talisman Studio artwork examples">
          {examples.map((example, index) => <div className={`studio-home__example studio-home__example--${index + 1}`} key={example}><img alt="" src={growthAssetManifest[exampleAssets[index]]?.file ?? ""} /><span>{example.replaceAll("-", " ")}</span></div>)}
        </div>
      </section>
      <section className="studio-home__journey container"><div><p className="eyebrow">THE JOURNEY</p><h2>From intention to an original mark.</h2></div><p>Share a wish or situation. A recommendation draws from six reviewed-in-progress I Ching starting points, and the Studio turns that starting point into a personal portrait composition you can shape and download.</p></section>
      <section className="studio-home__examples container"><div className="studio-home__section-heading"><p className="eyebrow">FINISHED ARTWORK EXAMPLES</p><span>Prototype compositions · draft cultural content</span></div><div className="studio-home__example-strip">{exampleAssets.map((asset) => <img alt="" key={asset} src={growthAssetManifest[asset]?.file ?? ""} />)}</div></section>
    </div>
  );
}
