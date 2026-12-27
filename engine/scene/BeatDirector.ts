// Beat sequencing (PRD §8.3, M4). Owns only *which beat is current* and
// *autoplay on/off* — applying that state to the camera and layer
// visibility is ScenePlayer's job (a `useEffect` reacting to the index),
// kept separate so this class needs no Pixi/GSAP/DOM to test.
//
// Shaped as a subscribe/getSnapshot store on purpose, matching
// transitionStore.ts and CloudSweep's reducedMotion — the pairing
// useSyncExternalStore expects, without pulling in Zustand for
// something this small and locally owned (one instance per mounted
// scene, not cross-tree state).
import { computeAutoplayDwellMs } from "./dwell";
import type { SceneBeat } from "./types";
import type { NarrationStatus } from "../audio/NarrationTrack";

export const NARRATION_END_HOLD_MS = 1000;

/** A question needs longer on screen than a finished sentence does. */
export const CHOICE_HOLD_MS = 9000;

export interface BeatDirectorSnapshot {
  index: number;
  autoplay: boolean;
}

export class BeatDirector {
  private readonly beats: readonly SceneBeat[];
  private snapshot: BeatDirectorSnapshot;
  private readonly listeners = new Set<() => void>();
  private dwellTimer: ReturnType<typeof setTimeout> | null = null;
  private held = false;
  private narrationStatus: NarrationStatus = "fallback";

  constructor(beats: readonly SceneBeat[], startIndex = 0) {
    if (beats.length === 0) throw new Error("BeatDirector requires at least one beat");
    this.beats = beats;
    const start = Number.isInteger(startIndex) && startIndex > 0 && startIndex < beats.length ? startIndex : 0;
    this.snapshot = { index: start, autoplay: false };
  }

  getSnapshot = (): BeatDirectorSnapshot => this.snapshot;

  subscribe = (listener: () => void): (() => void) => {
    this.listeners.add(listener);
    return () => this.listeners.delete(listener);
  };

  next(): void {
    if (this.snapshot.index >= this.beats.length - 1) return;
    this.applySnapshot({ index: this.snapshot.index + 1 });
  }

  previous(): void {
    if (this.snapshot.index <= 0) return;
    this.applySnapshot({ index: this.snapshot.index - 1 });
  }

  jumpTo(index: number): void {
    if (index < 0 || index >= this.beats.length || index === this.snapshot.index) return;
    this.applySnapshot({ index });
  }

  setAutoplay(autoplay: boolean): void {
    if (autoplay === this.snapshot.autoplay) return;
    this.applySnapshot({ autoplay });
  }

  /** Keeps autoplay on this beat while the reader has something open. */
  setHeld(held: boolean): void {
    if (held === this.held) return;
    this.held = held;
    this.clearDwellTimer();
    if (this.snapshot.autoplay) this.armDwellTimer();
  }

  setNarrationStatus(beatId: string, status: NarrationStatus): void {
    if (this.beats[this.snapshot.index].id !== beatId || status === this.narrationStatus) return;
    this.narrationStatus = status;
    this.clearDwellTimer();
    if (this.snapshot.autoplay) this.armDwellTimer();
  }

  /**
   * Cancels any pending dwell timer and drops all listeners. Deliberately
   * *not* a one-way "poisoned" flag that disables next()/previous()/etc.
   * forever after — ScenePlayer's owning component is created once via
   * `useState` so it survives React StrictMode's dev-only
   * mount->cleanup->mount, and that cleanup calls this same destroy()
   * on the very instance the following remount keeps using. An earlier
   * version gated every method on a permanent `destroyed` flag set here,
   * which left a BeatDirector that looked mounted but silently ignored
   * every next()/previous() call for the rest of its life — caught via
   * a real Playwright click that produced no state change, not guessed.
   * The timer clear is what actually prevents a leak (a stray dwell
   * firing into a beat that no longer has a live ScenePlayer around
   * it); nothing else here holds a resource worth protecting twice.
   */
  destroy(): void {
    this.clearDwellTimer();
    this.listeners.clear();
  }

  private applySnapshot(patch: Partial<BeatDirectorSnapshot>): void {
    if (patch.index !== undefined && patch.index !== this.snapshot.index) this.narrationStatus = "fallback";
    this.snapshot = { ...this.snapshot, ...patch };
    this.clearDwellTimer();
    if (this.snapshot.autoplay) this.armDwellTimer();
    for (const listener of this.listeners) listener();
  }

  private armDwellTimer(): void {
    if (this.held || this.narrationStatus === "loading" || this.narrationStatus === "playing" || this.narrationStatus === "paused") return;
    const beat = this.beats[this.snapshot.index];
    const dwellMs = this.narrationStatus === "ended" ? (beat.choice ? CHOICE_HOLD_MS : NARRATION_END_HOLD_MS) : computeAutoplayDwellMs(beat.body);
    this.dwellTimer = setTimeout(() => {
      // At the last beat there's nowhere left to advance to — stop
      // autoplay instead of silently doing nothing forever.
      if (this.snapshot.index >= this.beats.length - 1) {
        this.applySnapshot({ autoplay: false });
      } else {
        this.next();
      }
    }, dwellMs);
  }

  private clearDwellTimer(): void {
    if (this.dwellTimer !== null) {
      clearTimeout(this.dwellTimer);
      this.dwellTimer = null;
    }
  }
}
