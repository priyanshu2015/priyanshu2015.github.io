#!/usr/bin/env node
/**
 * Draws public/images/research/investing-framework.svg for the investing article.
 *
 * Run by hand after changing the steps below: `node scripts/build-investing-diagram.mjs`.
 * It isn't part of the build, because the output is checked in.
 *
 * Why it looks like this: the diagram is shown as an <img>, and an <img> can't load the
 * site's web fonts or see its CSS. The old drawing named fonts that most phones don't
 * have, so every phone fell back to a different one, and at 730px wide it shrank to
 * about 7px text on a 375px screen. This version embeds Geist (SIL OFL) inside the SVG
 * so it looks the same everywhere, and is drawn 400px wide so phone text stays near 12px.
 */
import fs from "node:fs";
import path from "node:path";

const ROOT = process.cwd();
const OUT = path.join(ROOT, "public", "images", "research", "investing-framework.svg");
const FONT = path.join(ROOT, "node_modules", "geist", "dist", "fonts", "geist-sans", "Geist-Variable.woff2");

const W = 400;
const CX = W / 2;
const BW = 316; // box width
const LH = 20; // line height
const PAD = 11;
const GAP = 28; // space between boxes, where the arrow goes
const INK = "#1e1e1e";

const COLORS = {
  pink: "#ffe3e3",
  yellow: "#fff3bf",
  green: "#d3f9d8",
  blue: "#d0ebff",
  purple: "#e5dbff",
  orange: "#ffe8cc",
  teal: "#c5f6fa",
  gray: "#e9ecef",
};

const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;");
const parts = [];
let y = 14;

/** Text lines centred on x. The first line is the heading when `heading` is set. */
function lines(list, x, top, { heading = true, anchor = "middle" } = {}) {
  return list
    .map((t, i) => {
      const weight = heading && i === 0 ? 600 : 400;
      const size = heading && i === 0 ? 16 : 15;
      return `<text x="${x}" y="${top + i * LH + 15}" font-size="${size}" font-weight="${weight}" text-anchor="${anchor}">${esc(t)}</text>`;
    })
    .join("");
}

function box(list, fill, { x = CX - BW / 2, w = BW, top = y, heading = true } = {}) {
  const h = PAD * 2 + list.length * LH;
  parts.push(
    `<rect x="${x}" y="${top}" width="${w}" height="${h}" rx="9" fill="${COLORS[fill]}" stroke="${INK}" stroke-width="1.4"/>`,
    lines(list, x + w / 2, top + PAD, { heading }),
  );
  return { x, w, top, h, bottom: top + h, cx: x + w / 2, cy: top + h / 2 };
}

function diamond(list, { w = 200, h = 92 } = {}) {
  const top = y;
  const cy = top + h / 2;
  parts.push(
    `<path d="M${CX} ${top} L${CX + w / 2} ${cy} L${CX} ${top + h} L${CX - w / 2} ${cy} Z" fill="#ffffff" stroke="${INK}" stroke-width="1.4" stroke-linejoin="round"/>`,
    lines(list, CX, cy - (list.length * LH) / 2, { heading: false }),
  );
  return { top, h, bottom: top + h, cy, left: CX - w / 2, right: CX + w / 2 };
}

function arrow(x, y1, y2) {
  parts.push(`<path d="M${x} ${y1} V${y2}" fill="none" stroke="${INK}" stroke-width="1.4" marker-end="url(#a)"/>`);
}

function path_(d, { dashed = false } = {}) {
  parts.push(
    `<path d="${d}" fill="none" stroke="${INK}" stroke-width="1.4"${dashed ? ' stroke-dasharray="5 4"' : ""} marker-end="url(#a)"/>`,
  );
}

function label(t, x, yy, anchor = "middle") {
  parts.push(`<text x="${x}" y="${yy}" font-size="13" fill="#495057" text-anchor="${anchor}">${esc(t)}</text>`);
}

/**
 * A part divider sits on the flow line: the arrow runs through it and a white patch
 * behind the words breaks the line. Leaves y at the top of the next box.
 */
function part(t, { first = false } = {}) {
  const from = y;
  if (first) {
    parts.push(
      `<text x="${CX}" y="${from + 14}" font-size="12" font-weight="600" letter-spacing="0.6" fill="#868e96" text-anchor="middle">${esc(t)}</text>`,
    );
    y = from + 28;
    return;
  }
  const to = from + 54;
  arrow(CX, from, to);
  const pw = t.length * 8.1 + 16;
  parts.push(
    `<rect x="${CX - pw / 2}" y="${from + 17}" width="${pw}" height="22" fill="#ffffff"/>`,
    `<text x="${CX}" y="${from + 33}" font-size="12" font-weight="600" letter-spacing="0.6" fill="#868e96" text-anchor="middle">${esc(t)}</text>`,
  );
  y = to;
}

/** Draws a box under the previous element with an arrow between them. */
function next(list, fill, prevBottom) {
  arrow(CX, prevBottom, prevBottom + GAP);
  y = prevBottom + GAP;
  const b = box(list, fill);
  y = b.bottom;
  return b;
}

// Title
parts.push(
  `<text x="${CX}" y="${y + 18}" font-size="18" font-weight="600" text-anchor="middle">From zero to exit:</text>`,
  `<text x="${CX}" y="${y + 40}" font-size="18" font-weight="600" text-anchor="middle">how I think about investing</text>`,
);
y += 54;

// PART 1
part("PART 1 · THE MONEY (REVISIT YEARLY)", { first: true });
let b = box(["1. Safety first", "Emergency fund, health + term cover,", "clear costly loans"], "pink");
y = b.bottom;

arrow(CX, b.bottom, b.bottom + 20);
y = b.bottom + 20;
const d1 = diamond(["Money needed", "on a fixed date?"], { w: 160, h: 92 });
// two branches from the left and right tips
const bw2 = 150;
const left = { x: d1.left - bw2 / 2, w: bw2 };
const right = { x: d1.right - bw2 / 2, w: bw2 };
const brTop = d1.bottom + 14; // clear of the diamond's bottom point
path_(`M${d1.left} ${d1.cy} V${brTop}`);
path_(`M${d1.right} ${d1.cy} V${brTop}`);
label("Yes", d1.left - 8, d1.cy + 22, "end");
label("No", d1.right + 8, d1.cy + 22, "start");
const g1 = box(["Goal money", "Nearer the date,", "safer the place"], "yellow", { ...left, top: brTop });
const g2 = box(["Wealth creation", "Long horizon,", "let it compound"], "yellow", { ...right, top: brTop });
const mergeY = g1.bottom + 16;
parts.push(
  `<path d="M${g1.cx} ${g1.bottom} V${mergeY} H${g2.cx} V${g2.bottom}" fill="none" stroke="${INK}" stroke-width="1.4"/>`,
);
y = mergeY;
b = next(["2. How big a fall can I take?", "In % and in rupees. This sets the risk"], "yellow", mergeY);
b = next(["3. Split the money", "Equity, debt, gold, plus cash", "waiting for a good chance"], "green", b.bottom);
b = next(["4. Split the equity", "Start with an index fund, add", "other funds and stocks as I learn"], "green", b.bottom);
b = next(["5. Outside India", "Start from world weights, tilt to home:", "roughly 10 to 20% of equity"], "green", b.bottom);
b = next(["6. Keep it moving", "Yearly check, 5 point gap,", "fix it with new money first"], "green", b.bottom);

// PART 2
y = b.bottom;
part("PART 2 · FINDING THE IDEA (EVERY QUARTER)");
b = box(["7. Themes and sectors", "What is changing for many years?", "New ideas wait on a parking list"], "blue");
y = b.bottom;
b = next(["8. Industry and stage in India", "Early, growing or mature?", "My view first, then analysts.", "How much to tilt vs the index"], "blue", b.bottom);
b = next(["9. Screen stocks", "Shortlist 5 to 15 companies"], "blue", b.bottom);

// PART 3
y = b.bottom;
part("PART 3 · TESTING THE IDEA (PER COMPANY)");
b = box(["10. Deep research", "Business, moat, management,", "numbers, risks"], "purple");
y = b.bottom;
b = next(["11. Write the thesis", "What must go right,", "what proves me wrong"], "purple", b.bottom);
b = next(["12. Valuation, expected return", "What is the price already expecting?"], "purple", b.bottom);

arrow(CX, b.bottom, b.bottom + 20);
y = b.bottom + 20;
const d2 = diamond(["Worth it at", "today's price?"], { w: 170, h: 92 });
const wl = box(["Watchlist,", "wait"], "gray", { x: d2.right + 30, w: W - 8 - (d2.right + 30), top: d2.cy - 22, heading: false });
path_(`M${d2.right} ${d2.cy} H${wl.x}`);
label("No", d2.right + 4, d2.cy - 8, "start");
label("Yes", CX + 8, d2.bottom + 13, "start");

// PART 4
y = d2.bottom;
part("PART 4 · ACTING AND TRACKING (NO END DATE)");
b = box(["13. Position size", "Cap the industry, then the stock,", "by how much it can fall"], "orange");
y = b.bottom;
b = next(["14. Buy in parts", "Add as the proof comes in"], "orange", b.bottom);
const track = next(["15. Track (quarterly)", "Thesis, valuation, risk.", "Yearly: me vs the benchmark"], "teal", b.bottom);

arrow(CX, track.bottom, track.bottom + 20);
y = track.bottom + 20;
const d3 = diamond(["Thesis intact and", "still worth holding?"], { w: 230, h: 92 });
// "Yes" loops back up to the tracking box
const loopX = W - 14;
path_(`M${d3.right} ${d3.cy} H${loopX} V${track.cy} H${track.x + track.w}`, { dashed: true });
label("Yes", d3.right + 6, d3.cy - 8, "start");
label("No", CX + 8, d3.bottom + 18, "start");
y = d3.bottom;
arrow(CX, d3.bottom, d3.bottom + GAP);
y = d3.bottom + GAP;
b = box(["16. Exit and redeploy", "Book it, learn from it, move the", "money to a better idea"], "gray");
y = b.bottom;
parts.push(
  `<text x="${CX}" y="${y + 22}" font-size="13" fill="#495057" text-anchor="middle">then back to step 7 for the next idea</text>`,
);
y += 38;

const fontB64 = fs.readFileSync(FONT).toString("base64");
const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${y}" width="${W}" height="${y}" role="img" aria-labelledby="t">
<title id="t">From zero to exit: how I think about investing</title>
<defs>
<style>
@font-face{font-family:"GeistDiagram";src:url(data:font/woff2;base64,${fontB64}) format("woff2");font-weight:100 900}
text{font-family:"GeistDiagram",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;fill:${INK}}
</style>
<marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="${INK}"/></marker>
</defs>
<rect width="${W}" height="${y}" fill="#ffffff"/>
${parts.join("\n")}
</svg>
`;

fs.writeFileSync(OUT, svg);
console.log(`wrote ${path.relative(ROOT, OUT)}: ${W} x ${y}, ${(svg.length / 1024).toFixed(0)} KB`);
