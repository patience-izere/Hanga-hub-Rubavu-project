import type { RootState } from "@react-three/fiber";
import { useCallback, useEffect, useRef, useState } from "react";
import type { WebGLRenderer } from "three";

type XrSessionLike = {
  end(): Promise<void>;
  requestReferenceSpace(type: string): Promise<unknown>;
  addEventListener(type: "end", listener: () => void): void;
  removeEventListener(type: "end", listener: () => void): void;
};

type XrSystemLike = {
  isSessionSupported(mode: string): Promise<boolean>;
  requestSession(mode: string, options?: Record<string, unknown>): Promise<XrSessionLike>;
  addEventListener?(type: "devicechange", listener: () => void): void;
  removeEventListener?(type: "devicechange", listener: () => void): void;
};

/**
 * Why VR cannot start here, or "ready". "insecure" means the page is not on HTTPS or localhost,
 * where browsers hide WebXR entirely; it is the usual reason a connected headset shows nothing.
 */
export type VrSupport = "checking" | "ready" | "unsupported" | "insecure";

export function xrSystem(): XrSystemLike | undefined {
  return (navigator as Navigator & { xr?: XrSystemLike }).xr;
}

export async function detectVrSupport(): Promise<Exclude<VrSupport, "checking">> {
  if (typeof window !== "undefined" && window.isSecureContext === false) return "insecure";
  const xr = xrSystem();
  if (!xr) return "unsupported";
  try {
    return (await xr.isSessionSupported("immersive-vr")) ? "ready" : "unsupported";
  } catch {
    return "unsupported";
  }
}

/**
 * Whether this browser can show VR, kept current: a headset is often switched on or plugged in
 * after the page has loaded, so it checks again whenever the browser reports a device change.
 */
export function useVrSupport(enabled = true): VrSupport {
  const [support, setSupport] = useState<VrSupport>("checking");
  useEffect(() => {
    if (!enabled) return;
    let current = true;
    const check = () =>
      void detectVrSupport().then((result) => {
        if (current) setSupport(result);
      });
    check();
    const xr = xrSystem();
    xr?.addEventListener?.("devicechange", check);
    return () => {
      current = false;
      xr?.removeEventListener?.("devicechange", check);
    };
  }, [enabled]);
  return support;
}

/** Waits for the 3D canvas, which mounts a moment after a learner switches to it. */
function whenReady<T>(read: () => T | null, timeout = 3000): Promise<T | null> {
  return new Promise((resolve) => {
    const started = performance.now();
    const poll = () => {
      const value = read();
      if (value || performance.now() - started > timeout) resolve(value);
      else requestAnimationFrame(poll);
    };
    poll();
  });
}

export type VrSession = {
  support: VrSupport;
  presenting: boolean;
  /** Whether the room's floor is known; without it the scene is placed relative to the head. */
  floorOrigin: boolean;
  error: string;
  enter(): Promise<void>;
  exit(): void;
  /** Pass to `<Canvas onCreated>` so the session can drive that canvas's renderer. */
  onCreated(state: RootState): void;
};

/**
 * An immersive-VR session for one canvas. The renderer's own WebXR support does the drawing, so
 * whatever the canvas shows is what the headset shows; React Three Fiber switches to the
 * headset's frame loop by itself while the session runs.
 */
export function useVrSession(enabled = true): VrSession {
  const support = useVrSupport(enabled);
  const [presenting, setPresenting] = useState(false);
  const [floorOrigin, setFloorOrigin] = useState(true);
  const [error, setError] = useState("");
  const glRef = useRef<WebGLRenderer | null>(null);
  const sessionRef = useRef<XrSessionLike | null>(null);

  // Leaving the page or the 3D view ends the session, so the headset is not left on a frozen frame.
  useEffect(() => () => void sessionRef.current?.end().catch(() => undefined), []);

  const onCreated = useCallback((state: RootState) => {
    glRef.current = state.gl;
  }, []);

  const enter = useCallback(async () => {
    const xr = xrSystem();
    // Chosen from the View menu, VR may be asked for before the 3D canvas exists. The browser
    // still counts the tap as the learner's for a few seconds, which is ample.
    const gl = await whenReady(() => glRef.current);
    if (!xr || !gl || sessionRef.current) return;
    setError("");
    try {
      const session = await xr.requestSession("immersive-vr", {
        optionalFeatures: ["local-floor", "bounded-floor", "hand-tracking"],
      });
      let floor = true;
      try {
        await session.requestReferenceSpace("local-floor");
      } catch {
        floor = false;
      }
      const ended = () => {
        session.removeEventListener("end", ended);
        sessionRef.current = null;
        setPresenting(false);
      };
      session.addEventListener("end", ended);
      sessionRef.current = session;
      gl.xr.enabled = true;
      gl.xr.setReferenceSpaceType(floor ? "local-floor" : "local");
      await gl.xr.setSession(
        session as unknown as Parameters<WebGLRenderer["xr"]["setSession"]>[0],
      );
      setFloorOrigin(floor);
      setPresenting(true);
    } catch (reason) {
      sessionRef.current = null;
      setPresenting(false);
      setError(
        reason instanceof Error && reason.name === "NotAllowedError"
          ? "The headset did not allow VR. Put it on, accept the prompt and try again."
          : "VR could not start. Check that the headset is connected and awake, then try again.",
      );
    }
  }, []);

  const exit = useCallback(() => {
    void sessionRef.current?.end().catch(() => undefined);
  }, []);

  return { support, presenting, floorOrigin, error, enter, exit, onCreated };
}
