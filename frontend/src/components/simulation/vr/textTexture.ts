/**
 * Text for inside a headset. DOM overlays are not drawn into an immersive session, so labels and
 * the step card are painted onto canvases and shown as textures. It uses the system font, so it
 * works offline and needs no font download.
 */

import { isValidElement, type ReactNode } from "react";
import { CanvasTexture, LinearFilter, SRGBColorSpace } from "three";

const BLOCK_ELEMENTS = new Set(["div", "p", "li", "tr", "h1", "h2", "h3", "h4"]);

/** The readable text of a label's children, with line breaks where the markup has them. */
export function textOf(node: ReactNode): string {
  if (node === null || node === undefined || typeof node === "boolean") return "";
  if (typeof node === "string" || typeof node === "number") return String(node);
  if (Array.isArray(node)) return node.map(textOf).join("");
  if (isValidElement<{ children?: ReactNode }>(node)) {
    if (node.type === "br") return "\n";
    const inner = textOf(node.props.children);
    return typeof node.type === "string" && BLOCK_ELEMENTS.has(node.type) ? `${inner}\n` : inner;
  }
  return "";
}

/** Splits text into lines no wider than `maxWidth`, keeping the text's own line breaks. */
export function wrapText(
  text: string,
  maxWidth: number,
  measure: (value: string) => number,
): string[] {
  const lines: string[] = [];
  for (const paragraph of text.replace(/\n+$/, "").split("\n")) {
    let line = "";
    for (const word of paragraph.split(/\s+/).filter(Boolean)) {
      const next = line ? `${line} ${word}` : word;
      if (line && measure(next) > maxWidth) {
        lines.push(line);
        line = word;
      } else {
        line = next;
      }
    }
    lines.push(line);
  }
  return lines;
}

export type TextBlock = {
  text: string;
  /** Font size in canvas pixels. */
  size: number;
  color: string;
  weight?: 400 | 600 | 700;
  mono?: boolean;
  /** Extra space above the block, in canvas pixels. */
  gap?: number;
  /** Paint a rounded band behind the block. */
  band?: string;
};

export type TextCanvasOptions = {
  blocks: TextBlock[];
  background: string;
  border?: string;
  /** Fixed width in pixels; omit to fit the widest line (labels). */
  width?: number;
  padding?: number;
  align?: "left" | "center";
};

const SANS = 'system-ui, -apple-system, "Segoe UI", Roboto, sans-serif';
const MONO = 'ui-monospace, "SFMono-Regular", Menlo, Consolas, monospace';

function fontFor(block: TextBlock) {
  return `${block.weight ?? 400} ${block.size}px ${block.mono ? MONO : SANS}`;
}

function roundRect(
  context: CanvasRenderingContext2D,
  x: number,
  y: number,
  width: number,
  height: number,
  radius: number,
) {
  context.beginPath();
  context.moveTo(x + radius, y);
  context.arcTo(x + width, y, x + width, y + height, radius);
  context.arcTo(x + width, y + height, x, y + height, radius);
  context.arcTo(x, y + height, x, y, radius);
  context.arcTo(x, y, x + width, y, radius);
  context.closePath();
}

export type TextCanvas = { texture: CanvasTexture; aspect: number; height: number } | null;

/** Paints the blocks onto a canvas texture. Returns null where there is no 2D canvas (tests). */
export function makeTextTexture(options: TextCanvasOptions): TextCanvas {
  const canvas = document.createElement("canvas");
  const context = canvas.getContext("2d");
  if (!context) return null;
  const padding = options.padding ?? 24;
  const measure = (block: TextBlock) => (value: string) => {
    context.font = fontFor(block);
    return context.measureText(value).width;
  };

  const fixedWidth = options.width;
  const laidOut = options.blocks
    .filter((block) => block.text.trim())
    .map((block) => {
      const lines = fixedWidth
        ? wrapText(block.text, fixedWidth - padding * 2, measure(block))
        : block.text.replace(/\n+$/, "").split("\n");
      return { block, lines, lineHeight: Math.round(block.size * 1.3) };
    });
  const widest = Math.max(
    1,
    ...laidOut.flatMap(({ block, lines }) => lines.map((line) => measure(block)(line))),
  );
  const width = Math.ceil(fixedWidth ?? widest + padding * 2);
  const height = Math.ceil(
    padding * 2 +
      laidOut.reduce(
        (total, { block, lines, lineHeight }, index) =>
          total + (index ? (block.gap ?? 0) : 0) + lines.length * lineHeight,
        0,
      ),
  );
  canvas.width = width;
  canvas.height = Math.max(height, 1);

  roundRect(context, 1, 1, width - 2, canvas.height - 2, Math.min(28, canvas.height / 4));
  context.fillStyle = options.background;
  context.fill();
  if (options.border) {
    context.lineWidth = 3;
    context.strokeStyle = options.border;
    context.stroke();
  }

  context.textBaseline = "top";
  context.textAlign = options.align === "center" ? "center" : "left";
  const x = options.align === "center" ? width / 2 : padding;
  let y = padding;
  laidOut.forEach(({ block, lines, lineHeight }, index) => {
    if (index) y += block.gap ?? 0;
    if (block.band) {
      roundRect(context, padding / 2, y - 6, width - padding, lines.length * lineHeight + 12, 12);
      context.fillStyle = block.band;
      context.fill();
    }
    context.font = fontFor(block);
    context.fillStyle = block.color;
    for (const line of lines) {
      context.fillText(line, x, y + (lineHeight - block.size) / 2);
      y += lineHeight;
    }
  });

  const texture = new CanvasTexture(canvas);
  texture.colorSpace = SRGBColorSpace;
  texture.minFilter = LinearFilter;
  texture.generateMipmaps = false;
  return { texture, aspect: width / canvas.height, height: canvas.height };
}
