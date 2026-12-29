import { useMemo, useState } from "react";

import { GrowthArtwork } from "../components/talisman/GrowthArtwork";
import { compositions, getComposition, growthDefaults, growthLayers, palettes, type CompositionKey, type LayerKey, type PaletteKey } from "../data/talismanLab";

export function TalismanLabPage() {
  const [palette, setPalette] = useState<PaletteKey>(growthDefaults.palette);
  const [composition, setComposition] = useState<CompositionKey>(growthDefaults.composition);
  const [inscription, setInscription] = useState(growthDefaults.inscription);
  const [seal, setSeal] = useState(growthDefaults.seal);
  const [visibleLayers, setVisibleLayers] = useState<Set<LayerKey>>(() => new Set(growthLayers.map((layer) => layer.key)));
  const selectedComposition = useMemo(() => getComposition(composition), [composition]);

  const toggleLayer = (layer: LayerKey) => {
    setVisibleLayers((current) => {
      const next = new Set(current);
      if (next.has(layer)) next.delete(layer); else next.add(layer);
      return next;
    });
  };

  const reset = () => {
    setPalette(growthDefaults.palette);
    setComposition(growthDefaults.composition);
    setInscription(growthDefaults.inscription);
    setSeal(growthDefaults.seal);
    setVisibleLayers(new Set(growthLayers.map((layer) => layer.key)));
  };

  return (
    <div className="talisman-lab page">
      <header className="talisman-lab__header container">
        <div>
          <p className="eyebrow">INTERNAL VISUAL RENDERING LAB</p>
          <h1>Growth <em>/ 升</em></h1>
          <p className="talisman-lab__intro">A deterministic composition study for Sheng, Hexagram 46. Provisional cultural content; not a published historical artifact.</p>
        </div>
        <div className="talisman-lab__meta"><span>SHENG · 46</span><span>FIXTURE V1</span><span>NO AI / NO PERSISTENCE</span></div>
      </header>

      <main className="talisman-lab__workspace container">
        <aside className="talisman-panel talisman-panel--controls" aria-label="Artwork controls">
          <section className="talisman-control-section">
            <div className="talisman-panel__heading"><span>01</span><h2>Layers</h2></div>
            <div className="layer-list">{growthLayers.map((layer) => <label className="layer-toggle" key={layer.key}><input checked={visibleLayers.has(layer.key)} onChange={() => toggleLayer(layer.key)} type="checkbox" /><span className="layer-toggle__box" aria-hidden="true" /><span><strong>{layer.label}</strong><small>{layer.description}</small></span></label>)}</div>
          </section>
          <section className="talisman-control-section">
            <div className="talisman-panel__heading"><span>02</span><h2>Composition</h2></div>
            <div className="choice-list">{compositions.map((item) => <button className={`choice-button${composition === item.key ? " is-selected" : ""}`} key={item.key} onClick={() => setComposition(item.key)} type="button"><span>{item.label}</span><small>{item.description}</small></button>)}</div>
          </section>
        </aside>

        <section className="talisman-preview" aria-label="Growth artwork preview">
          <div className="talisman-preview__topline"><span>LIVE PREVIEW</span><span>{selectedComposition.label.toUpperCase()}</span></div>
          <GrowthArtwork classicalInscription={inscription} composition={composition} inscription="" palette={palette} seal={seal} visibleLayers={visibleLayers} />
          <p className="talisman-preview__note">The renderer is authoritative structured SVG. The tree is a temporary integration fixture awaiting approved production artwork.</p>
        </section>

        <aside className="talisman-panel talisman-panel--finish" aria-label="Artwork finishing controls">
          <section className="talisman-control-section">
            <div className="talisman-panel__heading"><span>03</span><h2>Palette</h2></div>
            <div className="palette-list">{palettes.map((item) => <button aria-label={item.label} className={`palette-button${palette === item.key ? " is-selected" : ""}`} key={item.key} onClick={() => setPalette(item.key)} type="button"><span className="palette-swatch" style={{ background: `linear-gradient(135deg, ${item.colors.paper} 0 38%, ${item.colors.wash} 38% 63%, ${item.colors.ink} 63% 82%, ${item.colors.accent} 82%)` }} /><strong>{item.label}</strong></button>)}</div>
          </section>
          <section className="talisman-control-section">
            <div className="talisman-panel__heading"><span>04</span><h2>Inscription</h2></div>
            <label className="control-field"><span>Classical text <em>provisional</em></span><textarea aria-label="Classical inscription" maxLength={120} onChange={(event) => setInscription(event.target.value)} value={inscription} /></label>
            <label className="control-field"><span>Personal seal</span><input aria-label="Personal seal" maxLength={3} onChange={(event) => setSeal(event.target.value)} value={seal} /></label>
          </section>
          <button className="button button--quiet talisman-reset" onClick={reset} type="button">Reset configuration</button>
        </aside>
      </main>
    </div>
  );
}
