type PlaceholderPageProps = { eyebrow: string; title: string; body: string };

export function PlaceholderPage({ eyebrow, title, body }: PlaceholderPageProps) {
  return (
    <div className="page page--placeholder container">
      <section className="placeholder-panel surface-paper">
        <span className="placeholder-panel__seal" aria-hidden="true">◌</span>
        <p className="eyebrow">{eyebrow}</p>
        <h1>{title}</h1>
        <p className="lede">{body}</p>
        <p className="field-hint">This is a visual placeholder for a later Phase 5 batch.</p>
      </section>
    </div>
  );
}
