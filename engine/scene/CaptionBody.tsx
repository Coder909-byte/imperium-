import { useEffect, useMemo, useState } from "react";
import { sentenceAt, splitSentences } from "./sentences";
import styles from "./ScenePlayer.module.css";

const POLL_MS = 150;

/** The beat's prose, with the sentence being spoken picked out. */
export function CaptionBody({ body, speaking, progress }: { body: string; speaking: boolean; progress: () => number }) {
  const sentences = useMemo(() => splitSentences(body), [body]);
  const [active, setActive] = useState(0);
  useEffect(() => {
    if (!speaking) return;
    const timer = setInterval(() => setActive(sentenceAt(sentences, progress())), POLL_MS);
    return () => clearInterval(timer);
  }, [speaking, sentences, progress]);
  return (
    <p className={styles.body} data-speaking={speaking}>
      {sentences.map((sentence, index) => <span key={index} data-active={speaking && index === active}>{sentence}</span>)}
    </p>
  );
}
