import { BilingualText } from "../components/ui/BilingualText";

type PlaceholderPageProps = { eyebrow: string; eyebrowZh: string; title: string; titleZh: string; body: string; bodyZh: string };

export function PlaceholderPage({ eyebrow, eyebrowZh, title, titleZh, body, bodyZh }: PlaceholderPageProps) {
  return (
    <div className="page page--placeholder container">
      <section className="placeholder-panel surface-paper">
        <span className="placeholder-panel__seal" aria-hidden="true">◌</span>
        <BilingualText as="p" className="eyebrow" english={eyebrow} chinese={eyebrowZh} />
        <BilingualText as="h1" english={title} chinese={titleZh} />
        <BilingualText as="p" className="lede" english={body} chinese={bodyZh} />
        <BilingualText as="p" className="field-hint" english="This is a visual placeholder for a later Phase 5 batch." chinese="这是后续阶段的视觉占位页面。" />
      </section>
    </div>
  );
}
