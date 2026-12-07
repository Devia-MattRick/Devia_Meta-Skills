#!/usr/bin/env node
/**
 * Deterministic Frontend UI/UX Anti-Slop Static Auditor (zero dependencies).
 * Scans CSS, SCSS, HTML, JSX, TSX, Vue, Svelte, and Angular templates for
 * objective technical-floor and anti-slop violations.
 *
 * Optional waiver file in target root: .anti-slop-ignore.json
 *   { "ignoreRules": ["RULE_ID"], "ignoreFiles": ["path/substring"] }
 *
 * Usage: node scripts/ui-anti-slop-audit.mjs <path> [--json]
 */

import fs from 'node:fs';
import path from 'node:path';

const EXTENSIONS = new Set(['.css', '.scss', '.sass', '.less', '.html', '.htm', '.jsx', '.tsx', '.vue', '.svelte']);
const SKIP_DIRS = new Set(['node_modules', '.git', 'dist', 'build', '.next', '.nuxt', 'coverage']);

const RULES = [
  {
    id: 'NO_TRANSITION_ALL',
    severity: 'HIGH',
    regex: /\btransition\s*:\s*all\b|\btransition-all\b/gi,
    message: 'Avoid `transition: all` / `transition-all`; specify exact properties (Ref: 08-performance).',
  },
  {
    id: 'NO_WILL_CHANGE_ALL',
    severity: 'HIGH',
    regex: /\bwill-change\s*:\s*all\b/gi,
    message: 'Never use `will-change: all`; restrict to transform, opacity, or filter only when needed (Ref: 08-performance).',
  },
  {
    id: 'NO_REDUCED_MOTION_KILL',
    severity: 'HIGH',
    regex: /animation-duration\s*:\s*0\.01ms|transition-duration\s*:\s*0\.01ms/gi,
    message: 'Global `0.01ms` reduced-motion kill is an a11y defect; provide an intentional softened variant (Ref: 05-motion).',
  },
  {
    id: 'NO_OUTLINE_NONE_NAKED',
    severity: 'HIGH',
    regex: /outline\s*:\s*(?:none|0)\b/gi,
    message: 'Removing focus outline (`outline: none/0`) without an equivalent >=3:1 focus indicator violates WCAG 2.2 (Ref: 07-a11y).',
  },
  {
    id: 'NO_EASE_IN_INTERACTIVE',
    severity: 'MEDIUM',
    regex: /transition(?:-timing-function)?\s*:[^;]*\bease-in\b(?!-out)/gi,
    message: 'Avoid `ease-in` on interactive transitions; use `ease-out` (Ref: 05-motion).',
  },
  {
    id: 'NO_EYEBROW_KICKER',
    severity: 'MEDIUM',
    regex: /\b(?:class|className)\s*=\s*["'][^"']*\b(?:eyebrow|kicker)\b[^"']*["']/gi,
    message: 'Eyebrow/kicker classes detected; start sections directly with <h1>/<h2> (Ref: C-12, styles/01).',
  },
  {
    id: 'NO_TINY_FONT_SIZE',
    severity: 'MEDIUM',
    regex: /font-size\s*:\s*(?:[0-9]|1[0-2])px\b/gi,
    message: 'Font size < 13px detected; verify legibility and never use < 13px above the fold or < 16px on mobile inputs (Ref: 02-typography).',
  },
  {
    id: 'NO_EMOJI_IN_UI_CONTROLS',
    severity: 'MEDIUM',
    regex: /<(?:button|a|nav|li)\b[^>]*>[^<]*[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}]/gu,
    message: 'Emoji detected inside interactive/nav element; use an SVG icon system instead (Ref: 06-icons).',
  },
  {
    id: 'AI_SLOP_COPY_TICS',
    severity: 'LOW',
    regex: /\b(?:seamless|reimagined|next-level|game-changer|sin fisuras|de siguiente nivel|revolucionar tu)\b/gi,
    message: 'Generic AI hype copy detected; replace with concrete, verifiable user benefit (Ref: 07-microcopy).',
  },
];

function loadWaivers(rootDir) {
  const waiverPath = path.join(rootDir, '.anti-slop-ignore.json');
  if (!fs.existsSync(waiverPath)) return { ignoreRules: new Set(), ignoreFiles: [] };
  try {
    const data = JSON.parse(fs.readFileSync(waiverPath, 'utf8'));
    return {
      ignoreRules: new Set(Array.isArray(data.ignoreRules) ? data.ignoreRules : []),
      ignoreFiles: Array.isArray(data.ignoreFiles) ? data.ignoreFiles : [],
    };
  } catch {
    return { ignoreRules: new Set(), ignoreFiles: [] };
  }
}

function collectFiles(targetPath) {
  const stat = fs.statSync(targetPath);
  if (stat.isFile()) return [targetPath];
  const results = [];
  const walk = (dir) => {
    for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
      if (entry.isDirectory()) {
        if (!SKIP_DIRS.has(entry.name)) walk(path.join(dir, entry.name));
      } else if (EXTENSIONS.has(path.extname(entry.name).toLowerCase())) {
        results.push(path.join(dir, entry.name));
      }
    }
  };
  walk(targetPath);
  return results;
}

const args = process.argv.slice(2);
const jsonMode = args.includes('--json');
const targetArg = args.find((a) => !a.startsWith('--'));

if (!targetArg) {
  console.error('Usage: node scripts/ui-anti-slop-audit.mjs <path> [--json]');
  process.exit(1);
}

const resolvedTarget = path.resolve(targetArg);
const rootDir = fs.statSync(resolvedTarget).isDirectory() ? resolvedTarget : path.dirname(resolvedTarget);
const waivers = loadWaivers(rootDir);
const files = collectFiles(resolvedTarget);
const findings = [];

for (const file of files) {
  const rel = path.relative(rootDir, file).replace(/\\/g, '/');
  if (waivers.ignoreFiles.some((pat) => rel.includes(pat))) continue;

  const content = fs.readFileSync(file, 'utf8');
  const lines = content.split(/\r?\n/);

  lines.forEach((line, idx) => {
    for (const rule of RULES) {
      if (waivers.ignoreRules.has(rule.id)) continue;
      rule.regex.lastIndex = 0;
      const match = rule.regex.exec(line);
      if (match) {
        findings.push({
          severity: rule.severity,
          rule: rule.id,
          location: `${rel}:${idx + 1}`,
          snippet: line.trim().slice(0, 120),
          message: rule.message,
        });
      }
    }
  });
}

if (jsonMode) {
  console.log(JSON.stringify({ filesScanned: files.length, totalFindings: findings.length, findings }, null, 2));
} else {
  console.log(`Scanned ${files.length} file(s). Findings: ${findings.length}`);
  for (const f of findings) {
    console.log(`[${f.severity}] ${f.rule} at ${f.location}`);
    console.log(`  ${f.message}`);
    console.log(`  > ${f.snippet}`);
  }
}

const hasHigh = findings.some((f) => f.severity === 'HIGH');
process.exit(hasHigh ? 2 : 0);
