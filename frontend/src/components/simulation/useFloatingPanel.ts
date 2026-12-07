import {
  useCallback,
  useEffect,
  useRef,
  useState,
  type KeyboardEvent,
  type PointerEvent,
  type RefObject,
} from "react";

/** Where the floating step card sits, in pixels inside the full-screen workshop. */
export type PanelRect = { left: number; top: number; width: number; height: number };
type Size = { width: number; height: number };

export const PANEL_MIN = { width: 260, height: 160 };
const MARGIN = 8;
/** Clear of the full-screen buttons at the top and the view controls at the bottom. */
const DEFAULT_TOP = 64;
const STORAGE_KEY = "opedu.workshop.stepPanel";

/** Top right, like a stream's chat: clear of the controls, and most of the bench in view. */
export function defaultPanelRect(container: Size): PanelRect {
  const width = Math.min(360, Math.max(PANEL_MIN.width, container.width * 0.3));
  const height = Math.min(520, container.height - DEFAULT_TOP - 72);
  return clampPanelRect(
    { left: container.width - width - 16, top: DEFAULT_TOP, width, height },
    container,
  );
}

/** Keeps the panel whole and on screen, for example after a tablet is turned round. */
export function clampPanelRect(rect: PanelRect, container: Size): PanelRect {
  const width = Math.min(
    Math.max(rect.width, PANEL_MIN.width),
    Math.max(PANEL_MIN.width, container.width - MARGIN * 2),
  );
  const height = Math.min(
    Math.max(rect.height, PANEL_MIN.height),
    Math.max(PANEL_MIN.height, container.height - MARGIN * 2),
  );
  return {
    width,
    height,
    left: Math.min(Math.max(rect.left, MARGIN), Math.max(MARGIN, container.width - width - MARGIN)),
    top: Math.min(Math.max(rect.top, MARGIN), Math.max(MARGIN, container.height - height - MARGIN)),
  };
}

function readStored(): PanelRect | null {
  try {
    const value = JSON.parse(localStorage.getItem(STORAGE_KEY) ?? "null") as PanelRect | null;
    return value && [value.left, value.top, value.width, value.height].every(Number.isFinite)
      ? value
      : null;
  } catch {
    return null;
  }
}

function store(rect: PanelRect) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(rect));
  } catch {
    // Private browsing or a full store: the panel simply starts in its default place next time.
  }
}

type Gesture = { kind: "move" | "resize"; x: number; y: number; start: PanelRect };

/**
 * A panel the learner drags by its title bar and resizes from its corner, with a mouse, a finger
 * or the arrow keys. Its place is remembered on this device and kept on screen.
 */
export function useFloatingPanel(container: RefObject<HTMLElement | null>, enabled: boolean) {
  const [rect, setRect] = useState<PanelRect | null>(null);
  const gesture = useRef<Gesture | null>(null);
  // The latest place, for saving when a drag ends (state in a handler can lag a frame behind).
  const latest = useRef<PanelRect | null>(null);

  const size = useCallback((): Size | null => {
    const element = container.current;
    return element ? { width: element.clientWidth, height: element.clientHeight } : null;
  }, [container]);

  // Placed once the full-screen layout exists, then kept inside it as the window changes.
  useEffect(() => {
    if (!enabled) return;
    const fit = () => {
      const bounds = size();
      if (!bounds || bounds.width === 0) return;
      setRect((current) => {
        const wanted = current ?? readStored() ?? defaultPanelRect(bounds);
        latest.current = clampPanelRect(wanted, bounds);
        return latest.current;
      });
    };
    const frame = requestAnimationFrame(fit);
    window.addEventListener("resize", fit);
    const observer = typeof ResizeObserver === "undefined" ? null : new ResizeObserver(fit);
    if (container.current) observer?.observe(container.current);
    return () => {
      cancelAnimationFrame(frame);
      window.removeEventListener("resize", fit);
      observer?.disconnect();
    };
  }, [enabled, container, size]);

  const commit = useCallback(
    (next: PanelRect) => {
      const bounds = size();
      const fitted = bounds ? clampPanelRect(next, bounds) : next;
      latest.current = fitted;
      setRect(fitted);
      return fitted;
    },
    [size],
  );

  const begin = (kind: Gesture["kind"]) => (event: PointerEvent<HTMLElement>) => {
    if (!rect || event.button > 0) return;
    // Buttons on the title bar (fold) keep working; only the bar itself drags.
    if (kind === "move" && (event.target as HTMLElement).closest("button")) return;
    event.preventDefault();
    event.currentTarget.setPointerCapture?.(event.pointerId);
    gesture.current = { kind, x: event.clientX, y: event.clientY, start: rect };
  };

  const onPointerMove = (event: PointerEvent<HTMLElement>) => {
    const active = gesture.current;
    if (!active) return;
    const dx = event.clientX - active.x;
    const dy = event.clientY - active.y;
    commit(
      active.kind === "move"
        ? { ...active.start, left: active.start.left + dx, top: active.start.top + dy }
        : { ...active.start, width: active.start.width + dx, height: active.start.height + dy },
    );
  };

  const end = (event: PointerEvent<HTMLElement>) => {
    if (!gesture.current) return;
    gesture.current = null;
    event.currentTarget.releasePointerCapture?.(event.pointerId);
    if (latest.current) store(latest.current);
  };

  const keyboard = (kind: Gesture["kind"]) => (event: KeyboardEvent<HTMLElement>) => {
    const step = event.shiftKey ? 60 : 20;
    const delta = {
      ArrowLeft: [-step, 0],
      ArrowRight: [step, 0],
      ArrowUp: [0, -step],
      ArrowDown: [0, step],
    }[event.key];
    if (!delta || !rect) return;
    event.preventDefault();
    const [dx, dy] = delta;
    store(
      commit(
        kind === "move"
          ? { ...rect, left: rect.left + dx, top: rect.top + dy }
          : { ...rect, width: rect.width + dx, height: rect.height + dy },
      ),
    );
  };

  const reset = () => {
    const bounds = size();
    if (bounds) store(commit(defaultPanelRect(bounds)));
  };

  const pointer = { onPointerMove, onPointerUp: end, onPointerCancel: end };
  return {
    rect,
    reset,
    moveHandle: { onPointerDown: begin("move"), onKeyDown: keyboard("move"), ...pointer },
    resizeHandle: { onPointerDown: begin("resize"), onKeyDown: keyboard("resize"), ...pointer },
  };
}
