import { describe, expect, it } from "vitest";

import { normalizeSealText, sealTextLimit } from "./PersonalSeal";
import { sealLines } from "./PersonalSeal";

describe("PersonalSeal text rules", () => {
  it("uses Unicode-aware limits for Chinese and Latin seal text", () => {
    expect(sealTextLimit("安")).toBe(6);
    expect(sealTextLimit("平安喜乐")).toBe(6);
    expect(sealTextLimit("Hangyi")).toBe(32);
    expect(normalizeSealText("Sample玲", "latin")).toBe("Sample玲");
    expect(sealTextLimit("Sample玲")).toBe(32);
    expect(normalizeSealText("平安喜乐天地玄", "zh")).toBe("平安喜乐天地");
    expect(normalizeSealText("The Oracle Studio", "latin")).toBe("The Oracle Studio");
  });

  it("keeps a seal value in the requested range without collapsing Unicode characters", () => {
    expect(normalizeSealText("安", "zh")).toBe("安");
    expect(normalizeSealText("", "zh")).toBe("");
    expect(Array.from(normalizeSealText("赵安", "zh"))).toHaveLength(2);
  });

  it("keeps Latin names on one line unless multiline is explicitly selected", () => {
    expect(sealLines("Sample", "auto")).toEqual(["Sample"]);
    expect(sealLines("Sample Name", "auto")).toEqual(["Sample Name"]);
    expect(sealLines("Sample Name", "multiline")).toEqual(["Sample", "Name"]);
  });

  it("uses traditional Chinese one-, two-, and four-character arrangements", () => {
    expect(sealLines("山", "auto")).toEqual(["山"]);
    expect(sealLines("平安", "auto")).toEqual(["平", "安"]);
    expect(sealLines("平安喜乐", "auto")).toEqual(["平安", "喜乐"]);
  });
});
