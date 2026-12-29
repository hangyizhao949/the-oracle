type TraditionSelectorProps = { value: string; onChange: (value: string) => void };

const traditions = [
  ["oracle_decide", "Let the Oracle Choose"],
  ["iching", "I Ching"],
  ["alchemy-hermetic", "Alchemy / Hermetic"],
  ["tarot", "Tarot"],
  ["nordic-runes-mythology", "Nordic Runes / Mythology"],
  ["western-astrology", "Western Astrology"],
] as const;

export function TraditionSelector({ value, onChange }: TraditionSelectorProps) {
  return (
    <div className="field-group">
      <label className="field-label" htmlFor="tradition">Tradition</label>
      <select className="select-field" id="tradition" onChange={(event) => onChange(event.target.value)} value={value}>
        {traditions.map(([id, label]) => <option key={id} value={id}>{label}</option>)}
      </select>
      <p className="field-hint">Mixed-tradition readings are the default intention. This preview does not call the Reading API.</p>
    </div>
  );
}
