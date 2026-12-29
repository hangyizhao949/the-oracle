type PromptSuggestionsProps = { onChoose: (prompt: string) => void };

const prompts = [
  "A gentler beginning",
  "What deserves my attention?",
  "How can I move with more clarity?",
];

export function PromptSuggestions({ onChoose }: PromptSuggestionsProps) {
  return (
    <div className="prompt-suggestions" aria-label="Gentle writing prompts">
      <span className="eyebrow">Or begin with a prompt</span>
      <div className="prompt-suggestions__list">
        {prompts.map((prompt) => (
          <button className="prompt-chip" key={prompt} onClick={() => onChoose(prompt)} type="button">
            {prompt}
          </button>
        ))}
      </div>
    </div>
  );
}
