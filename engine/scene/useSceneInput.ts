import { useEffect, type RefObject } from "react";

/** Reports the pointer as -1..1 on each axis. Under reduced motion (PRD §12)
 * no listener is attached at all, so nothing is paid for it. */
export function usePointerParallax(hostRef: RefObject<HTMLElement | null>, enabled: boolean, onMove: (nx: number, ny: number) => void) {
  useEffect(() => {
    const host = hostRef.current;
    if (!enabled || !host) return;
    const handleMove = (event: PointerEvent) => {
      const rect = host.getBoundingClientRect();
      if (rect.width === 0 || rect.height === 0) return;
      onMove(((event.clientX - rect.left) / rect.width) * 2 - 1, ((event.clientY - rect.top) / rect.height) * 2 - 1);
    };
    host.addEventListener("pointermove", handleMove);
    return () => host.removeEventListener("pointermove", handleMove);
  }, [enabled, hostRef, onMove]);
}

interface SceneKeys {
  next: () => void;
  previous: () => void;
  /** A key press is a gesture, so it may also unlock sound. */
  activate: (event: KeyboardEvent) => void;
  exit: () => void;
}

export function useSceneKeys({ next, previous, activate, exit }: SceneKeys) {
  useEffect(() => {
    const handleKey = (event: KeyboardEvent) => {
      if (event.key === "ArrowRight") { event.preventDefault(); next(); activate(event); }
      else if (event.key === "ArrowLeft") { event.preventDefault(); previous(); activate(event); }
      else if (event.key === "Escape") { event.preventDefault(); exit(); }
    };
    window.addEventListener("keydown", handleKey);
    return () => window.removeEventListener("keydown", handleKey);
  }, [next, previous, activate, exit]);
}
