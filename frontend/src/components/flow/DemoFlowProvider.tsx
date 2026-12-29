import { createContext, useContext, useMemo, useState, type ReactNode } from "react";

type DemoFlowValue = {
  question: string;
  tradition: string;
  revealedIds: string[];
  focusedCardId: string | null;
  setQuestion: (question: string) => void;
  setTradition: (tradition: string) => void;
  reveal: (cardId: string) => void;
  focusCard: (cardId: string | null) => void;
  resetReading: () => void;
};

const DemoFlowContext = createContext<DemoFlowValue | null>(null);

export function DemoFlowProvider({ children }: { children: ReactNode }) {
  const [question, setQuestion] = useState("");
  const [tradition, setTradition] = useState("oracle_decide");
  const [revealedIds, setRevealedIds] = useState<string[]>([]);
  const [focusedCardId, setFocusedCardId] = useState<string | null>(null);

  const value = useMemo<DemoFlowValue>(() => ({
    question,
    tradition,
    revealedIds,
    focusedCardId,
    setQuestion,
    setTradition,
    reveal: (cardId) => setRevealedIds((current) => current.includes(cardId) ? current : [...current, cardId]),
    focusCard: setFocusedCardId,
    resetReading: () => {
      setQuestion("");
      setTradition("oracle_decide");
      setRevealedIds([]);
      setFocusedCardId(null);
    },
  }), [question, tradition, revealedIds, focusedCardId]);

  return <DemoFlowContext.Provider value={value}>{children}</DemoFlowContext.Provider>;
}

export function useDemoFlow() {
  const context = useContext(DemoFlowContext);
  if (!context) throw new Error("useDemoFlow must be used inside DemoFlowProvider");
  return context;
}
