// Helpers for "runs": arrays of { t, b?, i?, u? } text pieces (plus { gap: n } in completion content).
import { textOf } from './docx.mjs';

export const plain = (runs) => runs.map((r) => (r.gap ? `[${r.gap}]` : r.t || '')).join('');

/** Copies runs, dropping false flags and empty text. Adjacent runs with equal formatting are merged. */
export function clean(runs) {
  const out = [];
  for (const r of runs) {
    if (r.img) {
      out.push({ img: r.img });
      continue;
    }
    if (r.gap) {
      out.push(r.part ? { gap: r.gap, part: r.part } : { gap: r.gap });
      continue;
    }
    if (!r.t) continue;
    const x = { t: r.t };
    if (r.b) x.b = true;
    if (r.i) x.i = true;
    if (r.u) x.u = true;
    const last = out[out.length - 1];
    if (last && last.t !== undefined && !!last.b === !!x.b && !!last.i === !!x.i && !!last.u === !!x.u) last.t += x.t;
    else out.push(x);
  }
  return out;
}

/** Runs between character offsets [start, end) of the joined text. */
export function slice(runs, start, end = Infinity) {
  const out = [];
  let pos = 0;
  for (const r of runs) {
    const t = r.t || '';
    const a = Math.max(start, pos);
    const b = Math.min(end, pos + t.length);
    if (b > a) out.push({ ...r, t: t.slice(a - pos, b - pos) });
    pos += t.length;
  }
  return clean(out);
}

/** Trims whitespace at both ends of a run list. */
export function trim(runs) {
  const text = plain(runs);
  const start = text.length - text.trimStart().length;
  const end = text.trimEnd().length;
  return slice(runs, start, end);
}

/** Generic, cleaned copy of a docx block for rendering (paragraph or table). */
export function block(b) {
  if (b.kind === 'p') {
    // A picture (PDF chart) is kept as it is: { img } runs have no text to trim.
    const x = { type: 'p', runs: b.runs.some((r) => r.img) ? clean(b.runs) : trim(b.runs) };
    if (b.center) x.center = true;
    if (b.list) x.list = true;
    return x;
  }
  return { type: 'table', rows: b.rows.map((row) => row.map((cell) => cell.map(block).filter((p) => !isEmpty(p)))) };
}

/**
 * Replaces `find` with `replace` in a paragraph's runs (an approved correction). The new text takes the
 * formatting of the run where `find` starts. Throws when `find` is not in the paragraph exactly once.
 */
export function replaceInRuns(runs, find, replace) {
  const text = plain(runs);
  const at = text.indexOf(find);
  if (at < 0 || text.indexOf(find, at + 1) >= 0) throw new Error(`fix: ${JSON.stringify(find)} found ${at < 0 ? 0 : 'more than 1'} times`);
  let pos = 0;
  let fmt = {};
  for (const r of runs) {
    const len = (r.t || '').length;
    if (at < pos + len) {
      fmt = { b: r.b, i: r.i, u: r.u };
      break;
    }
    pos += len;
  }
  return clean([...slice(runs, 0, at), { t: replace, ...fmt }, ...slice(runs, at + find.length)]);
}

/** Applies the approved corrections of a topic config ({ block, find, replace }) to the docx blocks. */
/**
 * Text the owner supplied separately (typed from their pictures), appended after the file's own blocks so the
 * file's block numbers do not change: { id, lines: ['A\tan ability…', …] } -> paragraphs at the end of the list.
 * Returns { id: [first index, last index] } for the topic config's ranges (see config.extraBlocks).
 */
export function addExtraBlocks(blocks, extra = []) {
  const at = {};
  for (const e of extra) {
    const first = blocks.length;
    for (const line of e.lines) blocks.push({ kind: 'p', style: null, list: null, runs: [{ t: line }], extra: e.id });
    at[e.id] = [first, blocks.length - 1];
  }
  return at;
}

/**
 * config.joins: a paragraph the source cut in two (a page break, a line break) is joined again: each listed block
 * is appended, after a space, to the block before it and left empty. The block numbers do not change.
 */
export function joinBlocks(blocks, joins = []) {
  for (const i of joins) {
    const prev = blocks[i - 1];
    const b = blocks[i];
    if (!prev || !b || prev.kind !== 'p' || b.kind !== 'p') throw new Error(`join: blocks ${i - 1} and ${i} must be paragraphs`);
    prev.runs = clean([...prev.runs, { t: ' ' }, ...b.runs]);
    b.runs = [];
  }
}

export function applyFixes(blocks, fixes = []) {
  for (const f of fixes) {
    const b = blocks[f.block];
    if (!b) throw new Error(`fix: block ${f.block} does not exist`);
    if (b.kind === 'p') {
      b.runs = replaceInRuns(b.runs, f.find, f.replace);
      // f.unbold: the source's bold on this paragraph is not wanted.
      if (f.unbold) b.runs = clean(b.runs.map((r) => ({ ...r, b: false })));
    }
    else {
      // A table (e.g. a one-cell box of notes): the paragraph that holds the text.
      const p = b.rows.flat(2).find((x) => x.kind === 'p' && x.runs.map((r) => r.t || '').join('').includes(f.find));
      if (!p) throw new Error(`fix: ${JSON.stringify(f.find)} not found in table block ${f.block}`);
      p.runs = replaceInRuns(p.runs, f.find, f.replace);
    }
  }
}

/** Splits runs before each marker text (in order). Returns the pieces. */
export function splitRuns(runs, markers) {
  const text = plain(runs);
  const cuts = [];
  let from = 0;
  for (const m of markers) {
    const at = text.indexOf(m, from);
    if (at < 0) throw new Error(`split: ${JSON.stringify(m)} not found`);
    cuts.push(at);
    from = at + m.length;
  }
  const bounds = [0, ...cuts, text.length];
  return bounds.slice(0, -1).map((a, i) => trim(slice(runs, a, bounds[i + 1])));
}

export const isEmpty =(b) => (b.type === 'p' ? !plain(b.runs).trim() && !b.runs.some((r) => r.img) : b.rows.every((r) => r.every((c) => !c.length)));

export { textOf };
