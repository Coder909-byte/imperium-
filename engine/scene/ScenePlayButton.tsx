import styles from "./ScenePlayButton.module.css";

/** The first thing a visitor should press. Leaves the captions and every other
 * control usable, and goes away once the story has been started. */
export function ScenePlayButton({ narrated, minutes, onPlay }: { narrated: boolean; minutes: number; onPlay: () => void }) {
  return (
    <div className={styles.wrap}>
      <button type="button" className={styles.play} onClick={onPlay}>
        <span className={styles.icon} aria-hidden="true" />
        <span>
          <strong>Play the story</strong>
          <small>{narrated ? `Narrated, about ${minutes} minutes` : `About ${minutes} minutes`}</small>
        </span>
      </button>
    </div>
  );
}
