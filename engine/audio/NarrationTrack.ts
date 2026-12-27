import { Howl } from "howler";

export interface BeatNarration { asset: string; durationMs: number }
export type NarrationStatus = "fallback" | "loading" | "playing" | "paused" | "ended" | "failed";
export const NARRATION_LOAD_TIMEOUT_MS = 8000;

/** One disposable Howl per beat visit. Unloading also removes queued
 * playback, so a slow previous download cannot become a second speaker. */
export class NarrationTrack {
  private sound: Howl | undefined;
  private timer: ReturnType<typeof setTimeout> | undefined;
  private generation = 0;
  private beatId = "";
  private recording: BeatNarration | undefined;
  private activated = false;
  private enabled = true;
  private destroyed = false;

  constructor(private readonly assets: Readonly<Record<string, string>>,
    private readonly onStatus: (beatId: string, status: NarrationStatus) => void = () => {}) {}

  applyBeat(id: string, recording?: BeatNarration): void {
    if (this.destroyed || id === this.beatId) return;
    this.cancel();
    this.beatId = id;
    this.recording = recording;
    this.start();
  }

  activate(): void {
    if (this.destroyed || this.activated) return;
    this.activated = true;
    this.start();
  }

  setEnabled(enabled: boolean): void {
    if (this.destroyed || enabled === this.enabled) return;
    this.enabled = enabled;
    this.cancel();
    this.start();
  }

  /** Holds the voice mid-sentence. The lost-end guard waits with it. */
  pause(): void {
    if (this.destroyed || !this.sound?.playing()) return;
    this.sound.pause();
    clearTimeout(this.timer);
    this.onStatus(this.beatId, "paused");
  }

  /** Picks up where pause() stopped. False when nothing was waiting. */
  resume(): boolean {
    if (this.destroyed || !this.sound || this.sound.state() !== "loaded" || this.sound.playing()) return false;
    this.sound.play();
    return true;
  }

  /** Share of the current recording already spoken, 0 to 1. */
  progress(): number {
    if (!this.sound || !this.recording) return 0;
    const at: unknown = this.sound.seek();
    return typeof at === "number" ? Math.min(1, (at * 1000) / this.recording.durationMs) : 0;
  }

  private start(): void {
    const recording = this.recording;
    const url = recording && this.assets[recording.asset];
    if (!this.activated || !this.enabled || !recording || !url) {
      this.onStatus(this.beatId, "fallback");
      return;
    }
    const generation = this.generation;
    const current = () => !this.destroyed && generation === this.generation;
    const failed = () => {
      if (!current()) return;
      this.cancel();
      this.onStatus(this.beatId, "failed");
    };
    this.onStatus(this.beatId, "loading");
    this.timer = setTimeout(failed, NARRATION_LOAD_TIMEOUT_MS);
    const sound = new Howl({
      src: [url], loop: false, autoplay: false, volume: 1,
      onplay: () => {
        if (!current()) return;
        clearTimeout(this.timer);
        this.onStatus(this.beatId, "playing");
        // A lost end event must not suspend autoplay indefinitely.
        this.timer = setTimeout(failed, recording.durationMs + 5000);
      },
      onend: () => {
        if (!current()) return;
        this.cancel();
        this.onStatus(this.beatId, "ended");
      },
      onloaderror: failed,
      onplayerror: failed,
    });
    this.sound = sound;
    sound.play();
  }

  private cancel(): void {
    this.generation += 1;
    clearTimeout(this.timer);
    this.timer = undefined;
    this.sound?.off();
    this.sound?.stop();
    this.sound?.unload();
    this.sound = undefined;
  }

  destroy(): void {
    if (this.destroyed) return;
    this.destroyed = true;
    this.cancel();
  }
}
