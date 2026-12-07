import { act, renderHook, waitFor } from "@testing-library/react";
import type { KeyboardEvent } from "react";
import { afterEach, describe, expect, it } from "vitest";

import { clampPanelRect, defaultPanelRect, PANEL_MIN, useFloatingPanel } from "./useFloatingPanel";

const screen = { width: 1280, height: 860 };

describe("floating step panel geometry", () => {
  it("starts at the top right, like a stream's chat, clear of the controls", () => {
    const rect = defaultPanelRect(screen);
    expect(rect.left + rect.width).toBe(screen.width - 16);
    expect(rect.top).toBe(64);
    expect(rect.width).toBeGreaterThanOrEqual(PANEL_MIN.width);
    expect(rect.top + rect.height).toBeLessThan(screen.height - 60);
  });

  it("is pulled back on screen and kept a usable size", () => {
    expect(clampPanelRect({ left: 5000, top: -40, width: 10, height: 10 }, screen)).toEqual({
      left: screen.width - PANEL_MIN.width - 8,
      top: 8,
      width: PANEL_MIN.width,
      height: PANEL_MIN.height,
    });
  });

  it("shrinks to fit when a tablet is turned round", () => {
    const rect = clampPanelRect(
      { left: 700, top: 300, width: 500, height: 900 },
      {
        width: 800,
        height: 600,
      },
    );
    expect(rect.left + rect.width).toBeLessThanOrEqual(800 - 8);
    expect(rect.top + rect.height).toBeLessThanOrEqual(600 - 8);
  });
});

describe("useFloatingPanel", () => {
  afterEach(() => localStorage.clear());

  function setup() {
    const element = document.createElement("div");
    Object.defineProperty(element, "clientWidth", { value: screen.width });
    Object.defineProperty(element, "clientHeight", { value: screen.height });
    return renderHook(() => useFloatingPanel({ current: element }, true));
  }
  const key = (name: string, shiftKey = false) =>
    ({ key: name, shiftKey, preventDefault() {} }) as unknown as KeyboardEvent<HTMLElement>;

  it("moves and resizes with the arrow keys, and remembers the place", async () => {
    const { result } = setup();
    await waitFor(() => expect(result.current.rect).not.toBeNull());
    const start = result.current.rect!;

    act(() => result.current.moveHandle.onKeyDown(key("ArrowLeft", true)));
    expect(result.current.rect!.left).toBe(start.left - 60);
    act(() => result.current.resizeHandle.onKeyDown(key("ArrowDown")));
    expect(result.current.rect!.height).toBe(start.height + 20);

    expect(JSON.parse(localStorage.getItem("opedu.workshop.stepPanel")!)).toEqual(
      result.current.rect,
    );
  });

  it("starts where the learner left it last time, and double-click puts it back", async () => {
    localStorage.setItem(
      "opedu.workshop.stepPanel",
      JSON.stringify({ left: 40, top: 100, width: 300, height: 300 }),
    );
    const { result } = setup();
    await waitFor(() => expect(result.current.rect?.left).toBe(40));
    act(() => result.current.reset());
    expect(result.current.rect).toEqual(defaultPanelRect(screen));
  });
});
