export type DemoCard = {
  id: string;
  title: string;
  tradition: string;
  traditionKey: string;
  position: "The Root" | "The Veil" | "The Way";
  mark: string;
  note: string;
  artworkId: string;
  essence: string;
  light: string;
  shadow: string;
  guidance: string;
  reflectionQuestion: string;
  interpretation: string;
  verse: string;
  themes: string[];
};

export const demoCards: DemoCard[] = [
  {
    id: "mountain",
    title: "The Mountain",
    tradition: "I Ching",
    traditionKey: "iching",
    position: "The Root",
    mark: "艮",
    note: "A pause can be an active form of care.",
    artworkId: "mountain_card_art",
    essence: "Not every moment asks you to move forward. The Mountain invites you to recognize the wisdom of stillness, but also the importance of timing. To pause is not necessarily to surrender, just as moving forward is not always progress.",
    light: "Patience, composure, discernment, restraint, and thoughtful action.",
    shadow: "Rigidity, avoidance, or remaining still after the moment has changed.",
    guidance: "Consider what deserves your attention now and what can wait. Make space for stillness without turning it into permanent hesitation.",
    reflectionQuestion: "What in my life calls for stillness, and what is ready for movement?",
    interpretation: "The Mountain arrives as a steadying presence. Your question may not need another burst of effort; it may need a clearer boundary around what matters. Notice where your attention is being pulled by urgency, and ask whether the next wise act is simply to remain with one honest thing. Stillness here is not withdrawal from life. It is a way of letting noise settle until you can feel the difference between a true invitation and a reflex. When the ground is clear, movement becomes more deliberate—and easier to trust.",
    verse: "Where the world grows loud, let one true thing become still enough to hear.",
    themes: ["Stillness", "Timing", "Boundaries"],
  },
  {
    id: "emerald-tablet",
    title: "The Emerald Tablet",
    tradition: "Alchemy / Hermetic",
    traditionKey: "alchemy",
    position: "The Veil",
    mark: "☿",
    note: "Look for patterns without erasing difference.",
    artworkId: "emerald_tablet_card_art",
    essence: "The Emerald Tablet asks you to notice correspondence without flattening difference. Meaning can travel between inner and outer worlds, but every echo still belongs to its own place and texture.",
    light: "Pattern, translation, curiosity, integration.",
    shadow: "Over-reading, projection, and forcing every detail to agree.",
    guidance: "Look for the pattern that clarifies rather than the pattern that merely confirms what you already believe.",
    reflectionQuestion: "Where is a useful echo asking me to look again?",
    interpretation: "The Emerald Tablet brings the gift of a wider frame. A conversation at work may mirror something unfolding in a relationship; a small repeated choice may reveal the shape of a larger season. Let those correspondences help you orient, but keep their differences intact. The point is not to turn life into a code with one final answer. It is to recognize which patterns make you more attentive, more honest, and more capable of change. Meaning becomes useful when it opens the room rather than closing it.",
    verse: "Let the same light touch different rooms, and let each room keep its own name.",
    themes: ["Correspondence", "Pattern", "Integration"],
  },
  {
    id: "the-star",
    title: "The Star",
    tradition: "Tarot",
    traditionKey: "tarot",
    position: "The Way",
    mark: "✶",
    note: "A small light can make the next step visible.",
    artworkId: "the_star_card_art",
    essence: "The Star offers a small, clear light after uncertainty—a reminder that hope can be practiced as attention, not demanded as certainty.",
    light: "Renewal, perspective, generosity, quiet confidence.",
    shadow: "Idealizing the future, waiting for rescue, or confusing optimism with avoidance.",
    guidance: "Choose one modest act that makes the future more inhabitable, then let that act be enough for today.",
    reflectionQuestion: "What small source of hope can I tend without asking it to solve everything?",
    interpretation: "The Star does not ask you to leap past uncertainty. It asks you to keep a thread of possibility visible while you make the next careful choice. You may be recovering your sense of direction, or remembering that your work and relationships can hold tenderness without becoming fragile. Let hope be practical: a conversation, a boundary, a morning walk, a return to the work that feels quietly yours. The future does not need to be guaranteed before you can offer it your attention.",
    verse: "A small light is still a direction when the horizon has gone quiet.",
    themes: ["Renewal", "Perspective", "Hope"],
  },
];
