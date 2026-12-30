import type { FormEvent, ReactNode } from "react";

type QuestionFormProps = {
  value: string;
  onChange: (value: string) => void;
  onSubmit: () => void;
  submitLabel: string;
  label?: string;
  placeholder?: string;
  arrow?: string;
  maxLength?: number;
  showCharacterCount?: boolean;
  footerContent?: ReactNode;
  hint?: ReactNode;
  onFocus?: () => void;
  onBlur?: () => void;
};

export function QuestionForm({ value, onChange, onSubmit, submitLabel, label = "What is on your mind?", placeholder = "What is on your mind?", arrow = "↗", maxLength = 2000, showCharacterCount = false, footerContent, hint = "A question can be practical, personal, or still taking shape.", onFocus, onBlur }: QuestionFormProps) {
  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (value.trim()) onSubmit();
  };

  return (
    <form className="question-form" onSubmit={handleSubmit}>
      <label className="sr-only" htmlFor="question">{label}</label>
      <textarea
        aria-describedby={showCharacterCount ? "question-note question-count" : "question-note"}
        className="question-form__textarea"
        id="question"
        maxLength={maxLength}
        onChange={(event) => onChange(event.target.value)}
        onFocus={onFocus}
        onBlur={onBlur}
        placeholder={placeholder}
        value={value}
      />
      <div className="question-form__footer">
        <div className="question-form__meta">
          <span className="field-hint" id="question-note">{hint}</span>
          {showCharacterCount && <span aria-live="polite" className="question-form__count" id="question-count">{value.length} / {maxLength}</span>}
        </div>
        {footerContent}
        <button className="button button--primary" disabled={!value.trim()} type="submit">{submitLabel}<span aria-hidden="true"> {arrow}</span></button>
      </div>
    </form>
  );
}
