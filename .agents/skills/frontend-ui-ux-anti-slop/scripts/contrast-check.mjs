#!/usr/bin/env node
/**
 * Exact WCAG 2.2 Contrast Calculator (zero rounding leniency) + APCA Lc estimate.
 * Supports: #RGB, #RRGGBB, rgb(r, g, b), oklch(L C H)
 * Usage: node scripts/contrast-check.mjs <foreground> <background>
 */

function parseColor(input) {
  const s = input.trim().toLowerCase();

  // Hex #RGB or #RRGGBB
  if (s.startsWith('#')) {
    const hex = s.slice(1);
    if (hex.length === 3) {
      return [
        parseInt(hex[0] + hex[0], 16),
        parseInt(hex[1] + hex[1], 16),
        parseInt(hex[2] + hex[2], 16),
      ];
    }
    if (hex.length === 6) {
      return [
        parseInt(hex.slice(0, 2), 16),
        parseInt(hex.slice(2, 4), 16),
        parseInt(hex.slice(4, 6), 16),
      ];
    }
    throw new Error(`Invalid hex color: ${input}`);
  }

  // rgb(r, g, b) or rgb(r g b)
  const rgbMatch = s.match(/^rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)/);
  if (rgbMatch) {
    return [Number(rgbMatch[1]), Number(rgbMatch[2]), Number(rgbMatch[3])];
  }

  // oklch(L C H)
  const oklchMatch = s.match(/^oklch\(\s*([\d.]+%?)\s+([\d.]+)\s+([\d.]+)/);
  if (oklchMatch) {
    let L = oklchMatch[1].endsWith('%') ? parseFloat(oklchMatch[1]) / 100 : parseFloat(oklchMatch[1]);
    const C = parseFloat(oklchMatch[2]);
    const H = (parseFloat(oklchMatch[3]) * Math.PI) / 180;
    const a = C * Math.cos(H);
    const b = C * Math.sin(H);

    // Oklab -> linear sRGB
    const l_ = L + 0.3963377774 * a + 0.2158037573 * b;
    const m_ = L - 0.1055613458 * a - 0.0638541728 * b;
    const s_ = L - 0.0894841775 * a - 1.2914855480 * b;

    const l = l_ * l_ * l_;
    const m = m_ * m_ * m_;
    const sLin = s_ * s_ * s_;

    const rLin = +4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * sLin;
    const gLin = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * sLin;
    const bLin = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * sLin;

    const toSrgb = (c) => {
      const clamped = Math.max(0, Math.min(1, c));
      const v = clamped <= 0.0031308 ? 12.92 * clamped : 1.055 * Math.pow(clamped, 1 / 2.4) - 0.055;
      return Math.round(v * 255);
    };
    return [toSrgb(rLin), toSrgb(gLin), toSrgb(bLin)];
  }

  throw new Error(`Unsupported color format: ${input}. Use #Hex, rgb(), or oklch().`);
}

function relativeLuminance([r, g, b]) {
  const lin = [r, g, b].map((v) => {
    const c = v / 255;
    return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4);
  });
  return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2];
}

function wcagContrast(rgb1, rgb2) {
  const L1 = relativeLuminance(rgb1);
  const L2 = relativeLuminance(rgb2);
  const lighter = Math.max(L1, L2);
  const darker = Math.min(L1, L2);
  return (lighter + 0.05) / (darker + 0.05);
}

// Simplified APCA-W3 0.0.98G-4g estimate
function apcaLc(fgRgb, bgRgb) {
  const toY = ([r, g, b]) =>
    0.2126729 * Math.pow(r / 255, 2.4) +
    0.7151522 * Math.pow(g / 255, 2.4) +
    0.0721750 * Math.pow(b / 255, 2.4);

  let Ytxt = toY(fgRgb);
  let Ybg = toY(bgRgb);
  const blkThrs = 0.022;
  const blkClmp = 1.414;
  if (Ytxt < blkThrs) Ytxt += Math.pow(blkThrs - Ytxt, blkClmp);
  if (Ybg < blkThrs) Ybg += Math.pow(blkThrs - Ybg, blkClmp);

  if (Math.abs(Ybg - Ytxt) < 0.0005) return 0;

  let Sapc;
  if (Ybg > Ytxt) {
    Sapc = (Math.pow(Ybg, 0.56) - Math.pow(Ytxt, 0.57)) * 1.14;
    return Sapc < 0.1 ? 0 : (Sapc - 0.027) * 100;
  } else {
    Sapc = (Math.pow(Ybg, 0.65) - Math.pow(Ytxt, 0.62)) * 1.14;
    return Sapc > -0.1 ? 0 : (Sapc + 0.027) * 100;
  }
}

const [, , fgArg, bgArg] = process.argv;
if (!fgArg || !bgArg) {
  console.error('Usage: node scripts/contrast-check.mjs <foreground> <background>');
  console.error('Example: node scripts/contrast-check.mjs "#777777" "#070707"');
  process.exit(1);
}

try {
  const fg = parseColor(fgArg);
  const bg = parseColor(bgArg);
  const ratio = wcagContrast(fg, bg);
  const lc = apcaLc(fg, bg);

  console.log(`Foreground : ${fgArg} -> rgb(${fg.join(', ')})`);
  console.log(`Background : ${bgArg} -> rgb(${bg.join(', ')})`);
  console.log(`WCAG 2.2   : ${ratio.toFixed(4)}:1 (exact, no rounding leniency)`);
  console.log(`  - AA Normal Text (>= 4.5:1) : ${ratio >= 4.5 ? 'PASS' : 'FAIL'}`);
  console.log(`  - AA Large / UI  (>= 3.0:1) : ${ratio >= 3.0 ? 'PASS' : 'FAIL'}`);
  console.log(`  - AAA Reading    (>= 7.0:1) : ${ratio >= 7.0 ? 'PASS' : 'FAIL'}`);
  console.log(`APCA Lc    : ${lc.toFixed(1)} (|Lc| >= 60 large, >= 75 body, >= 90 small/critical)`);

  process.exit(ratio >= 4.5 ? 0 : 2);
} catch (err) {
  console.error(`Error: ${err.message}`);
  process.exit(1);
}
