type TraditionSelectorProps = { value: string; onChange: (value: string) => void };

const traditions = [
  ["oracle_decide", "Let the Oracle Choose / 让神谕选择"],
  ["iching", "I Ching / 易经"],
  ["alchemy-hermetic", "Alchemy / Hermetic / 炼金术与赫尔墨斯传统"],
  ["tarot", "Tarot / 塔罗"],
  ["nordic-runes-mythology", "Nordic Runes / Mythology / 北欧符文与神话"],
  ["western-astrology", "Western Astrology / 西方占星"],
] as const;

export function TraditionSelector({ value, onChange }: TraditionSelectorProps) {
  return (
    <div className="field-group">
      <label className="field-label" htmlFor="tradition"><BilingualText english="Tradition" chinese="传统" /></label>
      <select className="select-field" id="tradition" onChange={(event) => onChange(event.target.value)} value={value}>
        {traditions.map(([id, label]) => <option key={id} value={id}>{label}</option>)}
      </select>
      <p className="field-hint"><BilingualText english="Mixed-tradition readings are the default. This public demo uses local mock guidance and does not call the Reading API." chinese="混合传统阅读是默认选择。本公开演示使用本地模拟引导，不会调用阅读接口。" /></p>
    </div>
  );
}
import { BilingualText } from "../ui/BilingualText";
