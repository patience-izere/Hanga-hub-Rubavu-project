import { act, renderHook } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { useFullscreen } from "./useFullscreen";

function setup() {
  const element = document.createElement("div");
  document.body.append(element);
  const ref = { current: element };
  const hook = renderHook(() => useFullscreen(ref));
  return { element, ...hook };
}

describe("useFullscreen", () => {
  afterEach(() => {
    document.body.innerHTML = "";
    document.body.style.overflow = "";
    delete (HTMLElement.prototype as { requestFullscreen?: unknown }).requestFullscreen;
    Object.defineProperty(document, "fullscreenElement", { value: null, configurable: true });
  });

  it("uses the browser's own full screen and follows it when the learner leaves with Esc", async () => {
    const { element, result } = setup();
    element.requestFullscreen = vi.fn(async () => {
      Object.defineProperty(document, "fullscreenElement", { value: element, configurable: true });
      document.dispatchEvent(new Event("fullscreenchange"));
    });
    await act(() => result.current.enter());
    expect(element.requestFullscreen).toHaveBeenCalledWith({ navigationUI: "hide" });
    expect(result.current.state).toBe("native");

    // The browser leaves full screen by itself (Esc, back gesture): the state follows.
    act(() => {
      Object.defineProperty(document, "fullscreenElement", { value: null, configurable: true });
      document.dispatchEvent(new Event("fullscreenchange"));
    });
    expect(result.current.state).toBe("off");
  });

  it("pins the workshop over the window where only video may go full screen", async () => {
    const { result } = setup();
    document.body.style.overflow = "auto";
    await act(() => result.current.enter());
    expect(result.current.state).toBe("pinned");
    expect(document.body.style.overflow).toBe("hidden");

    act(() => {
      document.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape" }));
    });
    expect(result.current.state).toBe("off");
    expect(document.body.style.overflow).toBe("auto");
  });

  it("falls back to pinning when the browser refuses full screen", async () => {
    const { element, result } = setup();
    element.requestFullscreen = vi.fn(async () => {
      throw new TypeError("Permissions check failed");
    });
    await act(() => result.current.enter());
    expect(result.current.state).toBe("pinned");
    await act(() => result.current.exit());
    expect(result.current.state).toBe("off");
  });
});
