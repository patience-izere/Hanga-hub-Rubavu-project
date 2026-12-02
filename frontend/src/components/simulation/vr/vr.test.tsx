import { act, renderHook, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { fallbackScene } from "../../../procedure/scene";
import { sceneExtent, vrPlacement } from "./placement";
import { textOf, wrapText } from "./textTexture";
import { detectVrSupport, useVrSession } from "./useVrSession";

const prop = (id: string, position: [number, number]) => ({ id, kind: "block", position });

describe("vrPlacement", () => {
  it("stands a bench lesson at workbench height in front of the learner", () => {
    const placement = vrPlacement({ props: [prop("a", [0, 0])] });
    expect(placement.position[1]).toBeCloseTo(0.86);
    expect(placement.position[2]).toBeLessThan(-0.35);
    // The desktop bench (8.2 units) becomes roughly a 1.7 m table.
    expect(8.2 * placement.scale).toBeGreaterThan(1.2);
    expect(8.2 * placement.scale).toBeLessThan(2.2);
  });

  it("puts a floor lesson on the floor at a walkable size", () => {
    const placement = vrPlacement({ layout: "floor", props: [prop("a", [3, 1])] });
    expect(placement.position[1]).toBe(0);
    expect(9 * placement.scale).toBeGreaterThan(3);
  });

  it("fits a lesson with far-flung props, so future lessons need no VR settings", () => {
    const wide = { props: [prop("a", [-20, 0]), prop("b", [20, 6])] };
    expect(sceneExtent(wide).width).toBeGreaterThan(40);
    const placement = vrPlacement(wide);
    expect(placement.scale).toBeGreaterThanOrEqual(0.12);
    expect(placement.scale).toBeLessThan(vrPlacement({ props: [] }).scale);
  });

  it("places a lesson authored without a scene", () => {
    const scene = fallbackScene([]);
    expect(vrPlacement(scene).scale).toBeGreaterThan(0);
  });
});

describe("label text", () => {
  it("reads the text out of label markup, keeping line breaks", () => {
    expect(textOf("12.6 V")).toBe("12.6 V");
    expect(textOf(["A", 1, null, false])).toBe("A1");
    expect(
      textOf(
        <>
          <div>Fuse 1</div>
          <span>
            ok
            <br />
            20 A
          </span>
        </>,
      ),
    ).toBe("Fuse 1\nok\n20 A");
  });

  it("wraps long card text to the panel width", () => {
    const lines = wrapText("one two three four", 9, (value) => value.length);
    expect(lines).toEqual(["one two", "three", "four"]);
    expect(wrapText("a\nb", 100, (value) => value.length)).toEqual(["a", "b"]);
  });
});

describe("headset detection", () => {
  const original = Object.getOwnPropertyDescriptor(navigator, "xr");
  afterEach(() => {
    if (original) Object.defineProperty(navigator, "xr", original);
    else delete (navigator as { xr?: unknown }).xr;
    vi.unstubAllGlobals();
  });

  function stubXr(supported: boolean) {
    const xr = {
      isSessionSupported: vi.fn(async (mode: string) => supported && mode === "immersive-vr"),
      requestSession: vi.fn(),
      addEventListener: vi.fn(),
      removeEventListener: vi.fn(),
    };
    Object.defineProperty(navigator, "xr", { value: xr, configurable: true });
    return xr;
  }

  it("reports a ready headset", async () => {
    stubXr(true);
    await expect(detectVrSupport()).resolves.toBe("ready");
  });

  it("reports no headset", async () => {
    stubXr(false);
    await expect(detectVrSupport()).resolves.toBe("unsupported");
    delete (navigator as { xr?: unknown }).xr;
    await expect(detectVrSupport()).resolves.toBe("unsupported");
  });

  it("explains that WebXR is hidden off HTTPS", async () => {
    stubXr(true);
    vi.stubGlobal("isSecureContext", false);
    await expect(detectVrSupport()).resolves.toBe("insecure");
  });

  it("checks again when a headset is plugged in after the page loaded", async () => {
    const xr = stubXr(false);
    const { result } = renderHook(() => useVrSession());
    await waitFor(() => expect(result.current.support).toBe("unsupported"));
    const onDeviceChange = xr.addEventListener.mock.calls.find(
      ([type]) => type === "devicechange",
    )?.[1] as () => void;
    xr.isSessionSupported.mockResolvedValue(true);
    act(() => onDeviceChange());
    await waitFor(() => expect(result.current.support).toBe("ready"));
  });

  it("does not look for a headset over a camera view", async () => {
    const xr = stubXr(true);
    const { result } = renderHook(() => useVrSession(false));
    await Promise.resolve();
    expect(result.current.support).toBe("checking");
    expect(xr.isSessionSupported).not.toHaveBeenCalled();
  });
});
