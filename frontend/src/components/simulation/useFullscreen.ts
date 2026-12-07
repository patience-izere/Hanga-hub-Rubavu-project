import { useCallback, useEffect, useState, type RefObject } from "react";

type FullscreenElement = HTMLElement & {
  webkitRequestFullscreen?: () => Promise<void> | void;
};
type FullscreenDocument = Document & {
  webkitFullscreenElement?: Element | null;
  webkitExitFullscreen?: () => Promise<void> | void;
};
type LockableOrientation = ScreenOrientation & {
  lock?: (orientation: "landscape") => Promise<void>;
};

/**
 * "native": the browser's own full screen. "pinned": the element covers the whole window, for
 * browsers that only let video go full screen (Safari on iPhone).
 */
export type FullscreenState = "off" | "native" | "pinned";

function currentFullscreenElement() {
  const doc = document as FullscreenDocument;
  return doc.fullscreenElement ?? doc.webkitFullscreenElement ?? null;
}

async function requestNative(element: FullscreenElement): Promise<boolean> {
  try {
    if (element.requestFullscreen) {
      await element.requestFullscreen({ navigationUI: "hide" });
      return true;
    }
    if (element.webkitRequestFullscreen) {
      await element.webkitRequestFullscreen();
      return true;
    }
  } catch {
    // Refused (for example inside a frame that does not allow it): pin the element instead.
  }
  return false;
}

/**
 * Full screen for one element, kept in step with the browser: Esc, the back gesture and the
 * browser's own controls all leave it, and the state follows.
 */
export function useFullscreen(ref: RefObject<HTMLElement | null>) {
  const [state, setState] = useState<FullscreenState>("off");

  useEffect(() => {
    const sync = () =>
      setState((previous) =>
        currentFullscreenElement() === ref.current && ref.current
          ? "native"
          : previous === "native"
            ? "off"
            : previous,
      );
    document.addEventListener("fullscreenchange", sync);
    document.addEventListener("webkitfullscreenchange", sync);
    return () => {
      document.removeEventListener("fullscreenchange", sync);
      document.removeEventListener("webkitfullscreenchange", sync);
    };
  }, [ref]);

  // A pinned element has no browser control to leave it, so Esc does, and the page behind it
  // must not scroll.
  useEffect(() => {
    if (state !== "pinned") return;
    const onKey = (event: KeyboardEvent) => {
      if (event.key === "Escape") setState("off");
    };
    const overflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    document.addEventListener("keydown", onKey);
    return () => {
      document.body.style.overflow = overflow;
      document.removeEventListener("keydown", onKey);
    };
  }, [state]);

  const enter = useCallback(async () => {
    const element = ref.current;
    if (!element) return;
    if (await requestNative(element)) {
      setState("native");
      // Phones are easier to work with sideways; Android allows this only in full screen.
      if (navigator.maxTouchPoints > 0) {
        await (screen.orientation as LockableOrientation | undefined)
          ?.lock?.("landscape")
          .catch(() => undefined);
      }
      return;
    }
    setState("pinned");
  }, [ref]);

  const exit = useCallback(async () => {
    if (currentFullscreenElement()) {
      try {
        screen.orientation?.unlock?.();
      } catch {
        // Nothing was locked.
      }
      const doc = document as FullscreenDocument;
      await Promise.resolve(
        doc.exitFullscreen ? doc.exitFullscreen() : doc.webkitExitFullscreen?.(),
      ).catch(() => undefined);
    }
    setState("off");
  }, []);

  return { state, active: state !== "off", enter, exit };
}
