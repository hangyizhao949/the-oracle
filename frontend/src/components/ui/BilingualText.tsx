import type { ReactNode } from "react";

type BilingualTextProps = {
  english: ReactNode;
  chinese: ReactNode;
  className?: string;
  as?: "span" | "p" | "strong" | "small" | "h1" | "h2";
};

/** Keeps public-demo copy readable in both supported languages without a mode switch. */
export function BilingualText({ english, chinese, className = "", as: Tag = "span" }: BilingualTextProps) {
  return (
    <Tag className={`bilingual-text ${className}`.trim()}>
      <span className="bilingual-text__english">{english}</span>
      <span className="bilingual-text__chinese" lang="zh-Hans">{chinese}</span>
    </Tag>
  );
}
