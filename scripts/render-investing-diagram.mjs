#!/usr/bin/env node
/**
 * Turns public/images/research/investing-framework.svg into a WebP with the font baked in.
 *
 * Why: the SVG asks for a hand-drawn font that phones don't have, so each phone picked
 * a different fallback. A bitmap has the letters already drawn, so it looks the same on
 * every device. Run it after editing the SVG: `node scripts/render-investing-diagram.mjs`.
 * Uses whatever font this computer resolves from the SVG's list (Comic Sans MS on macOS).
 * Not part of the build.
 */
import path from "node:path";
import sharp from "sharp";

const ROOT = process.cwd();
const SVG = path.join(ROOT, "public", "images", "research", "investing-framework.svg");
const OUT = SVG.replace(/\.svg$/, ".webp");

// density 144 draws it at 2x (the SVG is 730px wide at 72), so it stays sharp on phones.
const info = await sharp(SVG, { density: 144 }).webp({ lossless: true, effort: 6 }).toFile(OUT);
console.log(`wrote ${path.relative(ROOT, OUT)}: ${info.width} x ${info.height}, ${(info.size / 1024).toFixed(0)} KB`);
