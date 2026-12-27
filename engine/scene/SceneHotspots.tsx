import { useEffect, useRef, useState } from "react";
import type { SceneRenderer } from "./SceneRenderer";
import { artToScene } from "./living/artSpace";
import type { SceneHotspot } from "./types";
import styles from "./SceneHotspots.module.css";

const EDGE = 30;

interface SceneHotspotsProps {
  hotspots: readonly SceneHotspot[];
  renderer: SceneRenderer | null;
  found: ReadonlySet<string>;
  onOpen: (hotspot: SceneHotspot) => void;
  /** Autoplay waits while something is being read. */
  onHold: (held: boolean) => void;
}

/** Real buttons laid over the canvas, so they work with a keyboard and a
 * screen reader. Each follows its point in the painting as the camera moves. */
export function SceneHotspots({ hotspots, renderer, found, onOpen, onHold }: SceneHotspotsProps) {
  const buttons = useRef(new Map<string, HTMLButtonElement>());
  const [openId, setOpenId] = useState<string | null>(null);
  const open = hotspots.find(hotspot => hotspot.id === openId);

  useEffect(() => {
    if (!renderer || renderer.getStatus() !== "ready") return;
    const ticker = renderer.getTicker();
    const place = () => {
      const { width, height } = renderer.getStageSize();
      for (const hotspot of hotspots) {
        const button = buttons.current.get(hotspot.id);
        if (!button) continue;
        const at = renderer.cameraContainer.toGlobal(artToScene(hotspot.x, hotspot.y));
        // A narrow screen crops the painting. Points past the edge wait at it.
        const x = Math.min(width - EDGE, Math.max(EDGE, at.x));
        const y = Math.min(height - EDGE, Math.max(EDGE + 40, at.y));
        button.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`;
      }
    };
    place();
    ticker.add(place);
    return () => { if (renderer.getStatus() === "ready") ticker.remove(place); };
  }, [hotspots, renderer]);

  const isOpen = Boolean(open);
  useEffect(() => { onHold(isOpen); return () => onHold(false); }, [isOpen, onHold]);

  useEffect(() => {
    if (!isOpen) return;
    // Escape closes the note first; a second press leaves the scene.
    const close = (event: KeyboardEvent) => {
      if (event.key !== "Escape") return;
      event.preventDefault();
      event.stopImmediatePropagation();
      buttons.current.get(openId ?? "")?.focus();
      setOpenId(null);
    };
    window.addEventListener("keydown", close, true);
    return () => window.removeEventListener("keydown", close, true);
  }, [isOpen, openId]);

  return (
    <div className={styles.layer}>
      {hotspots.map(hotspot => (
        <button key={hotspot.id} type="button" className={styles.point} data-found={found.has(hotspot.id)}
          ref={node => { if (node) buttons.current.set(hotspot.id, node); else buttons.current.delete(hotspot.id); }}
          aria-expanded={openId === hotspot.id} aria-label={`Look closer: ${hotspot.title}`}
          onClick={() => { setOpenId(openId === hotspot.id ? null : hotspot.id); if (openId !== hotspot.id) onOpen(hotspot); }}>
          <span className={styles.ring} aria-hidden="true" />
          <span className={styles.label} aria-hidden="true">{hotspot.title}</span>
        </button>
      ))}
      <div role="status">
        {open && <div className={styles.note} data-testid="hotspot-note">
          <h3>{open.title}</h3>
          <p>{open.text}</p>
          <button type="button" onClick={() => { buttons.current.get(open.id)?.focus(); setOpenId(null); }}>Close</button>
        </div>}
      </div>
    </div>
  );
}
