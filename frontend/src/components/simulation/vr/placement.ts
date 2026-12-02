/**
 * Where a lesson's scene stands in a headset's room.
 *
 * Scenes are authored in abstract "bench units" for the desktop view, where a bench is about
 * eight units wide. In VR one unit is one metre, so the scene is scaled from its own extent:
 * a bench lesson becomes a waist-high table in front of the learner, a floor lesson a workshop
 * floor they can walk around. Every lesson, including ones not yet written, is placed by these
 * rules, so no lesson needs VR-specific data.
 */

import type { SceneDefinition } from "../../../api/learning";

export type Vec3 = [number, number, number];

export type VrPlacement = {
  /** Metres per scene unit. */
  scale: number;
  /** Where the scene's origin goes, in metres, relative to the learner's starting floor point. */
  position: Vec3;
};

/** The space a prop takes beyond its anchor point, in scene units. */
const PROP_MARGIN = 1.2;
/** The desktop bench and floor are drawn at least this big, whatever the props. */
const MIN_EXTENT = { bench: { width: 8.2, depth: 4.6 }, floor: { width: 9, depth: 5.4 } };
/** How big the scene should feel in the room, in metres. */
const TARGET = {
  bench: { width: 1.7, depth: 1.0, minScale: 0.12, maxScale: 0.3 },
  floor: { width: 4.2, depth: 3.2, minScale: 0.3, maxScale: 0.6 },
};
/** The top of the desktop bench is at scene height 0; a workbench is about this high. */
const BENCH_HEIGHT = 0.86;
/** The learner stands this far back from the near edge of the scene. */
const STANDING_GAP = { bench: 0.35, floor: 0.6 };

export function sceneExtent(scene: Pick<SceneDefinition, "props" | "layout">) {
  const layout = scene.layout === "floor" ? "floor" : "bench";
  let width = MIN_EXTENT[layout].width;
  let depth = MIN_EXTENT[layout].depth;
  for (const prop of scene.props) {
    width = Math.max(width, (Math.abs(prop.position[0]) + PROP_MARGIN) * 2);
    depth = Math.max(depth, (Math.abs(prop.position[1]) + PROP_MARGIN) * 2);
  }
  return { layout, width, depth } as const;
}

export function vrPlacement(scene: Pick<SceneDefinition, "props" | "layout">): VrPlacement {
  const { layout, width, depth } = sceneExtent(scene);
  const target = TARGET[layout];
  const fit = Math.min(target.width / width, target.depth / depth);
  const scale = Math.min(target.maxScale, Math.max(target.minScale, fit));
  const halfDepth = (depth * scale) / 2;
  return {
    scale,
    position: [
      0,
      layout === "bench" ? BENCH_HEIGHT : 0,
      // The learner starts at the origin looking down −z, so the scene's centre goes ahead.
      -(STANDING_GAP[layout] + halfDepth),
    ],
  };
}
