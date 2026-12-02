/**
 * Everything a lesson's scene needs inside a headset, for any lesson.
 *
 * - `VrSpace` stands the scene in the room at a real-world size worked out from the scene itself.
 * - `VrPointers` turns controller rays and hand pinches into the same click and hover events the
 *   mouse produces, so every prop's touchable parts work in VR without changes.
 * - `VrLabel` is how a prop's text label is drawn in a headset, where page overlays do not show.
 * - `VrPanel` is the step card: what to do, hazards, feedback, and buttons for anything the scene
 *   cannot offer by touch.
 */

import { useFrame, useThree, type ThreeEvent } from "@react-three/fiber";
import { useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import {
  BufferGeometry,
  Float32BufferAttribute,
  Line,
  LineBasicMaterial,
  Vector3,
  type WebGLRenderer,
} from "three";

import type { VrPlacement } from "./placement";
import { makeTextTexture, type TextBlock } from "./textTexture";
import { useVrPresenting } from "./vrContext";

type Vec3 = [number, number, number];

/** When the room's floor is unknown, the origin is the learner's head; drop the room below it. */
const HEAD_HEIGHT = 1.5;

export function VrSpace({
  placement,
  floorOrigin,
  overlay,
  children,
}: {
  placement: VrPlacement;
  floorOrigin: boolean;
  /** Things placed in metres in the room rather than in scene units, such as the step panel. */
  overlay?: ReactNode;
  children: ReactNode;
}) {
  const presenting = useVrPresenting();
  // The groups are always there, so entering VR does not remount the scene's props.
  return (
    <group position={presenting && !floorOrigin ? [0, -HEAD_HEIGHT, 0] : [0, 0, 0]}>
      <group
        position={presenting ? placement.position : [0, 0, 0]}
        scale={presenting ? placement.scale : 1}
      >
        {children}
      </group>
      {presenting ? overlay : null}
    </group>
  );
}

type XrRay = { origin: Vector3; direction: Vector3 };
const POINTER_ID = 7001;
const RAY_LENGTH = 4;

/** A pointer event made from a controller's aim, in the shape React Three Fiber reads. */
function rayEvent(ray: XrRay) {
  return {
    xrRay: ray,
    pointerId: POINTER_ID,
    pointerType: "xr",
    button: 0,
    offsetX: 0,
    offsetY: 0,
    target: {
      setPointerCapture() {},
      releasePointerCapture() {},
      hasPointerCapture: () => false,
    },
    stopPropagation() {},
    preventDefault() {},
  };
}

/** Points `ray` along a controller's aim; three.js keeps the controller's pose current. */
function aimFrom(gl: WebGLRenderer, index: number, ray: XrRay) {
  const controller = gl.xr.getController(index);
  controller.updateMatrixWorld();
  ray.origin.setFromMatrixPosition(controller.matrixWorld);
  ray.direction.set(0, 0, -1).transformDirection(controller.matrixWorld);
  return rayEvent(ray);
}

export function VrPointers() {
  const gl = useThree((state) => state.gl);
  const scene = useThree((state) => state.scene);
  const set = useThree((state) => state.set);
  const get = useThree((state) => state.get);
  const active = useRef(0);
  const ray = useMemo<XrRay>(() => ({ origin: new Vector3(), direction: new Vector3() }), []);
  const rays = useRef<Line[]>([]);

  // The event layer normally aims from the mouse; while in VR, aim it from the controller.
  useEffect(() => {
    const baseCompute = get().events.compute;
    set((state) => ({
      events: {
        ...state.events,
        compute(event, root, previous) {
          const xrRay = (event as unknown as { xrRay?: XrRay }).xrRay;
          if (xrRay) {
            root.raycaster.set(xrRay.origin, xrRay.direction);
            root.raycaster.camera = root.camera;
            return;
          }
          baseCompute?.(event, root, previous);
        },
      },
    }));
    return () => set((state) => ({ events: { ...state.events, compute: baseCompute } }));
  }, [get, set]);

  // Shadows cost a standalone headset more than they add at arm's length.
  useEffect(() => {
    const shadows = gl.shadowMap.enabled;
    gl.shadowMap.enabled = false;
    return () => {
      gl.shadowMap.enabled = shadows;
    };
  }, [gl]);

  useEffect(() => {
    const geometry = new BufferGeometry();
    geometry.setAttribute("position", new Float32BufferAttribute([0, 0, 0, 0, 0, -1], 3));
    const material = new LineBasicMaterial({ color: "#7fd8ff", transparent: true, opacity: 0.8 });

    function dispatch(name: "onPointerMove" | "onPointerDown" | "onPointerUp" | "onClick") {
      const handler = get().events.handlers?.[name];
      handler?.(aimFrom(gl, active.current, ray) as unknown as PointerEvent & MouseEvent);
    }

    const cleanups = [0, 1].map((index) => {
      const controller = gl.xr.getController(index);
      const line = new Line(geometry, material);
      line.scale.z = RAY_LENGTH;
      controller.add(line);
      scene.add(controller);
      rays.current[index] = line;
      // Whichever hand last pressed is the one that points.
      const down = () => {
        active.current = index;
        dispatch("onPointerMove");
        dispatch("onPointerDown");
      };
      const up = () => {
        if (active.current !== index) return;
        dispatch("onPointerUp");
        dispatch("onClick");
      };
      controller.addEventListener("selectstart", down);
      controller.addEventListener("selectend", up);
      return () => {
        controller.removeEventListener("selectstart", down);
        controller.removeEventListener("selectend", up);
        controller.remove(line);
        scene.remove(controller);
      };
    });
    return () => {
      cleanups.forEach((cleanup) => cleanup());
      rays.current = [];
      geometry.dispose();
      material.dispose();
      // Leave nothing hovered behind for the mouse to inherit.
      get().events.handlers?.onPointerLeave?.({} as PointerEvent);
    };
  }, [gl, scene, get, ray]);

  useFrame(() => {
    get().events.handlers?.onPointerMove?.(
      aimFrom(gl, active.current, ray) as unknown as PointerEvent,
    );
    // The pointing ray stops where it touches something, so the learner sees what they aim at.
    let nearest = RAY_LENGTH;
    for (const hit of get().internal.hovered.values()) nearest = Math.min(nearest, hit.distance);
    rays.current.forEach((line, index) => {
      line.scale.z = index === active.current ? nearest : RAY_LENGTH;
    });
  });

  return null;
}

export type LabelTone = "plain" | "name" | "good" | "bad" | "display" | "chart";

const LABEL_TONES: Record<
  LabelTone,
  {
    background: string;
    color: string;
    border?: string;
    mono?: boolean;
    size: number;
    weight: 400 | 600 | 700;
  }
> = {
  plain: { background: "rgba(13, 22, 28, 0.86)", color: "#ffffff", size: 34, weight: 700 },
  name: { background: "rgba(13, 22, 28, 0.6)", color: "#c9d6dc", size: 30, weight: 600 },
  good: { background: "#14553f", color: "#d9f7e6", size: 34, weight: 700 },
  bad: { background: "#7d2a22", color: "#ffe1dc", size: 34, weight: 700 },
  display: {
    background: "#0c1512",
    color: "#9cf0c4",
    border: "#2b5a48",
    mono: true,
    size: 38,
    weight: 700,
  },
  chart: {
    background: "#0c1512",
    color: "#9cf0c4",
    border: "#2b5a48",
    mono: true,
    size: 30,
    weight: 400,
  },
};
/** Scene units per canvas pixel: a 34 px label is about 0.12 units tall. */
const LABEL_UNITS_PER_PIXEL = 0.0026;

export function VrLabel({
  text,
  position,
  tone = "plain",
}: {
  text: string;
  position: Vec3;
  tone?: LabelTone;
}) {
  const label = useMemo(() => {
    const style = LABEL_TONES[tone];
    return makeTextTexture({
      blocks: [
        { text, size: style.size, color: style.color, weight: style.weight, mono: style.mono },
      ],
      background: style.background,
      border: style.border,
      padding: 12,
      align: "center",
    });
  }, [text, tone]);
  useEffect(() => () => label?.texture.dispose(), [label]);
  if (!label || !text.trim()) return null;
  const height = label.height * LABEL_UNITS_PER_PIXEL;
  return (
    <sprite position={position} scale={[height * label.aspect, height, 1]} renderOrder={20}>
      <spriteMaterial map={label.texture} depthTest={false} transparent toneMapped={false} />
    </sprite>
  );
}

export type VrCard = {
  heading: string;
  title: string;
  body?: string;
  hazards?: string[];
  feedback?: { correct: boolean; text: string } | null;
  /** Actions the scene does not offer by touch, so the learner can still take them in VR. */
  options?: Array<{ action_code: string; label: string; done?: boolean }>;
};

export type VrButton = {
  key: string;
  label: string;
  tone?: "action" | "quiet" | "exit";
  disabled?: boolean;
  onPress(): void;
};

const PANEL_WIDTH = 0.62;
const PANEL_PIXELS = 900;
const BUTTON_GAP = 0.012;
const OPTIONS_PER_PAGE = 5;
const BUTTON_COLORS = { action: "#1f5872", quiet: "#33424c", exit: "#6b2b27" };

function useDisposedTextures<T extends { texture: { dispose(): void } } | null>(items: T[]) {
  useEffect(() => () => items.forEach((item) => item?.texture.dispose()), [items]);
}

function cardBlocks(card: VrCard, status: string): TextBlock[] {
  const blocks: TextBlock[] = [
    { text: card.heading, size: 30, color: "#9fb6c2", weight: 600 },
    { text: card.title, size: 46, color: "#ffffff", weight: 700, gap: 8 },
  ];
  if (card.body) blocks.push({ text: card.body, size: 34, color: "#dbe5ea", gap: 14 });
  for (const hazard of card.hazards ?? []) {
    blocks.push({ text: `⚠ ${hazard}`, size: 30, color: "#ffe1a8", gap: 14, band: "#4a3814" });
  }
  if (card.feedback?.text) {
    blocks.push({
      text: card.feedback.text,
      size: 32,
      color: card.feedback.correct ? "#d9f7e6" : "#ffe1dc",
      weight: 600,
      gap: 18,
      band: card.feedback.correct ? "#14553f" : "#7d2a22",
    });
  }
  if (status) blocks.push({ text: status, size: 30, color: "#7fd8ff", weight: 600, gap: 16 });
  return blocks;
}

function PanelButton({
  button,
  y,
  height,
  map,
}: {
  button: VrButton;
  y: number;
  height: number;
  map: NonNullable<ReturnType<typeof makeTextTexture>>["texture"];
}) {
  const [hovered, setHovered] = useState(false);
  return (
    <mesh
      position={[0, y - height / 2, 0.002]}
      scale={hovered && !button.disabled ? 1.03 : 1}
      onClick={(event: ThreeEvent<MouseEvent>) => {
        event.stopPropagation();
        if (!button.disabled) button.onPress();
      }}
      onPointerOver={(event: ThreeEvent<PointerEvent>) => {
        event.stopPropagation();
        setHovered(true);
      }}
      onPointerOut={() => setHovered(false)}
    >
      <planeGeometry args={[PANEL_WIDTH, height]} />
      <meshBasicMaterial
        map={map}
        transparent
        toneMapped={false}
        opacity={button.disabled ? 0.45 : 1}
        color={hovered ? "#ffffff" : "#dce4e8"}
      />
    </mesh>
  );
}

/** The step card and its buttons, standing to the learner's front-left at reading height. */
export function VrPanel({
  card,
  status,
  buttons,
  onOption,
  disabled,
}: {
  card: VrCard;
  /** What the learner is holding or was just told, as the page's notice shows it. */
  status: string;
  /** Always-present controls, such as Put down and Exit VR. */
  buttons: VrButton[];
  onOption(action: string): void;
  disabled: boolean;
}) {
  const [page, setPage] = useState(0);
  // Read through a ref, so a new handler from the page does not repaint every button.
  const onOptionRef = useRef(onOption);
  useEffect(() => {
    onOptionRef.current = onOption;
  }, [onOption]);
  const options = useMemo(() => card.options ?? [], [card.options]);
  const pages = Math.max(1, Math.ceil(options.length / OPTIONS_PER_PAGE));
  const optionKey = options.map((option) => option.action_code).join("|");
  useEffect(() => setPage(0), [optionKey]);
  const shown = page < pages ? page : 0;

  const allButtons = useMemo<VrButton[]>(() => {
    const visible = options
      .slice(shown * OPTIONS_PER_PAGE, (shown + 1) * OPTIONS_PER_PAGE)
      .map<VrButton>((option) => ({
        key: `option:${option.action_code}`,
        label: option.done ? `${option.label} ✓` : option.label,
        tone: "action",
        disabled: disabled || option.done,
        onPress: () => onOptionRef.current(option.action_code),
      }));
    if (pages > 1) {
      visible.push({
        key: "more",
        label: `More actions (${shown + 1}/${pages})`,
        tone: "quiet",
        onPress: () => setPage((value) => (value + 1) % pages),
      });
    }
    return [...visible, ...buttons];
  }, [options, shown, pages, disabled, buttons]);

  const cardText = useMemo(
    () =>
      makeTextTexture({
        blocks: cardBlocks(card, status),
        background: "rgba(16, 26, 34, 0.94)",
        border: "#2e4250",
        width: PANEL_PIXELS,
        padding: 34,
      }),
    [card, status],
  );
  const buttonTexts = useMemo(
    () =>
      allButtons.map((button) =>
        makeTextTexture({
          blocks: [{ text: button.label, size: 36, color: "#ffffff", weight: 600 }],
          background: BUTTON_COLORS[button.tone ?? "action"],
          width: PANEL_PIXELS,
          padding: 22,
          align: "center",
        }),
      ),
    [allButtons],
  );
  const cardItems = useMemo(() => [cardText], [cardText]);
  useDisposedTextures(cardItems);
  useDisposedTextures(buttonTexts);

  if (!cardText) return null;
  const cardHeight = PANEL_WIDTH / cardText.aspect;
  let y = -cardHeight - BUTTON_GAP * 2;
  const angle = Math.atan2(0.78, 0.72);

  return (
    <group position={[-0.78, 1.62, -0.72]} rotation={[-0.14, angle, 0, "YXZ"]}>
      <mesh position={[0, -cardHeight / 2, 0]}>
        <planeGeometry args={[PANEL_WIDTH, cardHeight]} />
        <meshBasicMaterial map={cardText.texture} transparent toneMapped={false} />
      </mesh>
      {allButtons.map((button, index) => {
        const text = buttonTexts[index];
        if (!text) return null;
        const height = PANEL_WIDTH / text.aspect;
        const top = y;
        y -= height + BUTTON_GAP;
        return (
          <PanelButton
            key={button.key}
            button={button}
            y={top}
            height={height}
            map={text.texture}
          />
        );
      })}
    </group>
  );
}
