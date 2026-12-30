import { Link } from "react-router-dom";

import { growthAssetManifest } from "../data/talismanLab";
import { BilingualText } from "../components/ui/BilingualText";

const examples = ["steady-growth", "mountain-sanctuary", "lotus-harmony"] as const;
const exampleAssets = ["bamboo_001", "mountain_001", "lotus_001"] as const;
const exampleLabels = [
  ["steady growth", "稳定生长"],
  ["mountain sanctuary", "山中安所"],
  ["lotus harmony", "莲与和鸣"],
] as const;

export function HomePage() {
  return (
    <div className="page page--home studio-home">
      <section className="studio-home__hero container">
        <div className="studio-home__copy">
          <BilingualText as="p" className="eyebrow" english="THE TALISMAN STUDIO" chinese="护符艺术工作室" />
          <BilingualText as="h1" english={<>Give your wish<br /><em>a form.</em></>} chinese="让你的愿望成形。" />
          <BilingualText as="p" className="lede" english="Begin with what is moving through you. The Oracle offers a culturally grounded starting point, then leaves the artistic decisions in your hands." chinese="从正在经历的事情开始。神谕提供一个有文化背景的起点，而创作的选择始终在你手中。" />
          <Link className="button button--primary studio-home__cta" to="/studio/intention"><BilingualText english="Create Your Talisman" chinese="创作你的护符" /> <span aria-hidden="true">→</span></Link>
          <BilingualText as="p" className="studio-home__note" english="A reflective creative practice, not divination or prediction." chinese="这是用于反思的创作练习，而非占卜或预言。" />
        </div>
        <div className="studio-home__art" aria-label="Finished Talisman Studio artwork examples">
          {examples.map((example, index) => <div className={`studio-home__example studio-home__example--${index + 1}`} key={example}><img alt="" src={growthAssetManifest[exampleAssets[index]]?.file ?? ""} /><BilingualText english={exampleLabels[index][0]} chinese={exampleLabels[index][1]} /></div>)}
        </div>
      </section>
      <section className="studio-home__journey container"><div><BilingualText as="p" className="eyebrow" english="THE JOURNEY" chinese="旅程" /><BilingualText as="h2" english="From intention to an original mark." chinese="从意图到独特印记。" /></div><BilingualText as="p" english="Share a wish or situation. A recommendation draws from six reviewed-in-progress I Ching starting points, and the Studio turns that starting point into a personal portrait composition you can shape and download." chinese="说出一个愿望或处境。推荐会从六个正在审核中的《易经》起点中选择一个，工作室再把它变成你可以塑造并下载的个人构图。" /></section>
      <section className="studio-home__examples container"><div className="studio-home__section-heading"><BilingualText as="p" className="eyebrow" english="FINISHED ARTWORK EXAMPLES" chinese="完成的作品示例" /><BilingualText english="Prototype compositions · draft cultural content" chinese="原型构图 · 文化内容仍为草稿" /></div><div className="studio-home__example-strip">{exampleAssets.map((asset) => <img alt="" key={asset} src={growthAssetManifest[asset]?.file ?? ""} />)}</div></section>
    </div>
  );
}
