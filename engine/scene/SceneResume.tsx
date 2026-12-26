import { useEffect, useState } from "react";
import type { BeatDirector } from "./BeatDirector";
import styles from "./ScenePlayer.module.css";

/** Explains why a scene opened part-way through, until the reader moves on. */
export function SceneResume({ beatDirector, total }: { beatDirector: BeatDirector; total: number }) {
  const [startIndex] = useState(() => beatDirector.getSnapshot().index);
  const [visible, setVisible] = useState(startIndex > 0);

  useEffect(() => beatDirector.subscribe(() => {
    if (beatDirector.getSnapshot().index !== startIndex) setVisible(false);
  }), [beatDirector, startIndex]);

  if (!visible) return null;
  return (
    <div className={styles.resume} data-testid="scene-resume">
      <p role="status">Resumed at {startIndex + 1} of {total}.</p>
      <button type="button" className={styles.autoplayButton} onClick={() => beatDirector.jumpTo(0)}>Start from the beginning</button>
    </div>
  );
}
