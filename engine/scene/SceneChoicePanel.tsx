import { useState } from "react";
import type { SceneChoice } from "./types";
import styles from "./SceneChoicePanel.module.css";

/** Asks what the reader would have done, then says what happened. Not scored:
 * the quiz is a separate thing, graded on the server. */
export function SceneChoicePanel({ choice, onAnswer }: { choice: SceneChoice; onAnswer: () => void }) {
  const [picked, setPicked] = useState<number | null>(null);
  return (
    <section className={styles.panel} aria-label="What would you do?">
      <p className={styles.prompt}>{choice.prompt}</p>
      <div className={styles.options}>
        {choice.options.map((option, index) => (
          <button key={option.label} type="button" aria-pressed={picked === index} data-happened={picked !== null && option.happened}
            onClick={() => { setPicked(index); onAnswer(); }}>{option.label}</button>
        ))}
      </div>
      <div role="status">{picked !== null && <p className={styles.reply}>{choice.options[picked].reply}</p>}</div>
    </section>
  );
}
