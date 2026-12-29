import type { CSSProperties } from "react";

export type SealStyle = "vermilion" | "reversed";
export type SealShape = "square" | "vertical" | "horizontal" | "circle";
export type SealLayout = "auto" | "single-line" | "multiline";

export type PersonalSealConfig = {
  text: string;
  style: SealStyle;
  shape: SealShape;
  layout?: SealLayout;
  color: "vermilion" | "dark-red" | "ink";
  size: number;
  x: number;
  y: number;
  visible: boolean;
};

export const defaultPersonalSeal: PersonalSealConfig = {
  text: "G",
  style: "vermilion",
  shape: "square",
  layout: "auto",
  color: "vermilion",
  size: 1,
  x: 0.78,
  y: 0.82,
  visible: true,
};

const CJK_RE = /[\u3400-\u9fff\uf900-\ufaff]/u;

function isCjkText(value: string): boolean {
  const characters = Array.from(value.replace(/\s/gu, ""));
  return characters.length > 0 && characters.every((character) => CJK_RE.test(character));
}

export function sealTextLimit(value: string): number {
  return isCjkText(value) ? 6 : 32;
}

export function normalizeSealText(value: string, mode?: "zh" | "latin"): string {
  const characters = Array.from(value);
  const limit = mode === "zh" ? 6 : mode === "latin" ? 32 : sealTextLimit(value);
  return characters.slice(0, limit).join("");
}

function cjkSealLines(text: string): string[] {
  const characters = Array.from(text);
  if (characters.length <= 1) return [text];
  if (characters.length === 2) return characters;
  if (characters.length <= 4) return [characters.slice(0, 2).join(""), characters.slice(2).join("")];
  if (characters.length <= 6) return [characters.slice(0, 3).join(""), characters.slice(3).join("")];
  return [characters.slice(0, 4).join(""), characters.slice(4, 8).join(""), characters.slice(8).join("")];
}

/** Latin text stays intact by default; multiline wrapping is opt-in. */
export function sealLines(text: string, layout: SealLayout = "auto"): string[] {
  if (!text) return [""];
  if (layout === "single-line") return [text.replace(/[\r\n]+/gu, " ")];
  if (layout === "multiline") {
    const explicitLines = text.split(/\r?\n/gu).filter(Boolean);
    if (explicitLines.length > 1) return explicitLines;
    if (!isCjkText(text)) {
      const words = text.trim().split(/\s+/u).filter(Boolean);
      return words.length > 1 ? words : [text];
    }
  }
  return isCjkText(text) ? cjkSealLines(text) : [text];
}

function sealUnits(text: string): number {
  return Array.from(text).reduce((total, character) => total + (CJK_RE.test(character) ? 1 : character === " " ? 0.35 : 0.62), 0);
}

type PersonalSealProps = {
  config: PersonalSealConfig;
  className?: string;
};

/** A contemporary, user-provided stamp mark. It is not presented as a historically authentic seal. */
export function PersonalSeal({ config, className = "" }: PersonalSealProps) {
  if (!config.visible || !config.text.trim()) return null;
  const size = Math.max(0.65, Math.min(1.35, config.size));
  const text = normalizeSealText(config.text);
  const layout = config.layout ?? "auto";
  const lines = sealLines(text, layout);
  const isCjk = isCjkText(text);
  const effectiveShape: SealShape = config.shape === "square" && !isCjk && lines.length === 1 && text.length > 4 ? "horizontal" : config.shape;
  const maxLineUnits = Math.max(...lines.map(sealUnits), 1);
  const baseFontSize = Math.max(11, Math.min(28, effectiveShape === "horizontal" ? 270 / maxLineUnits : 28 / maxLineUnits));
  const fontSize = baseFontSize * size;
  const lineHeight = fontSize * 1.05;
  const letterSpacing = Math.max(-0.35, Math.min(1.4, (effectiveShape === "horizontal" ? 270 - maxLineUnits * baseFontSize : 44 - maxLineUnits * baseFontSize) / Math.max(1, Array.from(lines.join("")).length - 1)));
  const width = effectiveShape === "horizontal"
    ? Math.max(76, Math.min(320, (maxLineUnits * fontSize + 30) * size))
    : effectiveShape === "vertical" ? 52 * size : 62 * size;
  const height = effectiveShape === "vertical"
    ? 86 * size
    : effectiveShape === "horizontal"
      ? Math.max(52 * size, lines.length * lineHeight + 20 * size)
      : 62 * size;
  const left = config.x * 900 - width / 2;
  const top = config.y * 1200 - height / 2;
  const firstBaseline = height / 2 - ((lines.length - 1) * lineHeight) / 2 + fontSize * 0.35;
  const textStyle: CSSProperties = { fontFamily: "var(--font-seal, serif)", fontSize, letterSpacing: `${letterSpacing}px` };
  const shapeProps = effectiveShape === "circle"
    ? <circle cx={width / 2} cy={height / 2} r={Math.min(width, height) / 2 - 2} />
    : <rect height={height - 4} rx={effectiveShape === "vertical" ? 4 : 5} width={width - 4} x="2" y="2" />;
  return (
    <g
      aria-label={`Personal seal: ${config.text}`}
      className={`growth-artwork__personal-seal growth-artwork__personal-seal--${config.style} growth-artwork__personal-seal--${config.color} ${className}`.trim()}
      data-seal-layout={layout}
      data-seal-shape={effectiveShape}
      data-seal-style={config.style}
      data-seal-letter-spacing={letterSpacing}
      data-seal-font-size={fontSize}
      data-testid="personal-seal"
      transform={`translate(${left} ${top})`}
    >
      <g className="growth-artwork__personal-seal-frame">{shapeProps}</g>
      <text style={textStyle} textAnchor="middle" x={width / 2} y={firstBaseline}>
        {lines.map((line, index) => <tspan dy={index === 0 ? 0 : lineHeight} key={`${line}-${index}`} x={width / 2}>{line}</tspan>)}
      </text>
    </g>
  );
}
