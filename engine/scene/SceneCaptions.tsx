import Link from "next/link";
import { CaptionBody } from "./CaptionBody";
import { SceneChoicePanel } from "./SceneChoicePanel";
import { BeatSources } from "./BeatSources";
import type { SceneBeat, SceneRegion } from "./types";
import styles from "./ScenePlayer.module.css";
import type { useSceneAudio } from "../audio/useSceneAudio";

interface SceneCaptionsProps {
  region: SceneRegion;
  beat: SceneBeat;
  index: number;
  autoplay: boolean;
  audio: ReturnType<typeof useSceneAudio>;
  previous: () => void;
  next: () => void;
  jumpTo: (index: number) => void;
  toggleAutoplay: () => void;
  onChoice: () => void;
  discovered?: { found: number; total: number };
  onQuiz?: () => void;
  textHref?: string;
}

export function SceneCaptions({ region, beat, index: activeIndex, autoplay, audio, previous, next, jumpTo, toggleAutoplay, onChoice, discovered, onQuiz, textHref }: SceneCaptionsProps) {
  return (
      <div className={styles.bottomBar}>
        <div className={styles.captionBlock} aria-live="polite">
          <p className={styles.eyebrow}>{beat.year}</p>
          <h2 className={styles.headline}>{beat.headline}</h2>
          <CaptionBody key={beat.id} body={beat.body} speaking={audio.narrationStatus === "playing" || audio.narrationStatus === "paused"} progress={audio.progress} />
        </div>
        {beat.choice && <SceneChoicePanel key={`choice-${beat.id}`} choice={beat.choice} onAnswer={onChoice} />}

        <BeatSources key={beat.id} sources={beat.sources} />
        {onQuiz && activeIndex === region.beats.length - 1 && <button type="button" className={styles.quizButton} onClick={event => { event.stopPropagation(); onQuiz(); }}>Test yourself on {region.name}</button>}

        <div className={styles.controls}>
          <button
            type="button"
            className={styles.navButton}
            onClick={previous}
            disabled={activeIndex === 0}
            aria-label="Previous beat"
          >
            ‹
          </button>

          <div className={styles.pips} role="tablist" aria-label="Beats">
            {region.beats.map((b, index) => (
              <button
                key={b.id}
                type="button"
                className={styles.pip}
                role="tab"
                aria-selected={index === activeIndex}
                aria-current={index === activeIndex}
                aria-label={`Go to beat ${index + 1}: ${b.headline}`}
                onClick={() => jumpTo(index)}
              />
            ))}
          </div>

          <button
            type="button"
            className={styles.navButton}
            onClick={next}
            disabled={activeIndex === region.beats.length - 1}
            aria-label="Next beat"
          >
            ›
          </button>

          <button
            type="button"
            className={`${styles.autoplayButton} ${styles.playButton}`}
            aria-pressed={autoplay}
            onClick={toggleAutoplay}
          >
            {autoplay ? "❚❚ Pause" : "▶ Play"}
          </button>
          <button type="button" className={styles.autoplayButton} aria-pressed={audio.muted} onClick={audio.toggleMute}>
            {audio.muted ? "Unmute" : "Mute"}
          </button>
          <button type="button" className={styles.autoplayButton} aria-pressed={audio.narrationEnabled}
            disabled={!audio.narrationAvailable} onClick={audio.toggleNarration}>
            Narration {audio.narrationEnabled ? "on" : "off"}
          </button>
          <button type="button" className={styles.autoplayButton} aria-pressed={audio.ambienceEnabled} onClick={audio.toggleAmbience}>
            Ambience {audio.ambienceEnabled ? "on" : "off"}
          </button>
          {discovered && discovered.total > 0 && <span className={styles.found} data-testid="discoveries">Found {discovered.found} of {discovered.total}</span>}
          {textHref && <Link href={textHref} prefetch={false} className={styles.textLink}>Read as text</Link>}
          {audio.narrationPending && !audio.narrationAvailable && <span className={styles.sources}>Narration pending</span>}
          {audio.narrationStatus === "failed" && <span role="status" className={styles.sources}>Narration unavailable. Reading time is active; switch narration off and on to retry.</span>}
          {!audio.available && <span className={styles.sources}>Audio pending</span>}
          {audio.failed && <span role="status" className={styles.sources}>Audio unavailable. Toggle sound to retry.</span>}
        </div>
      </div>
  );
}
