// The AWL table as students see it (owner, 2026-12-25): the word as it appears in the passage, the sublist,
// its Vietnamese meaning in this passage, and the excerpt. The key's headword column ("Từ trong AWL") is not shown.
// Done here, at build time, so that rebuilding data/*.json from the source files keeps the meanings and fixes.
// Meanings: vocab-meanings/<topic>.json = { "<unit number>": { "<AWL headword>": "nghĩa" } }.
import fs from 'node:fs';

const AWL_HEADER = 'Từ trong AWL';
// Capitalised because they are names, not because they start a sentence.
const NAMES = new Set(['Journal', 'Revolution', 'Institute', 'Sequence']);
// Excerpts that differ from the passage: [unit, text in the excerpt, text in the passage].
const EXCERPT_FIXES = [
  [3, 'the therapeutic of', 'the therapeutic value of'],
  [3, 'of the writing, you', 'of the writing: you'],
  [4, 'the marker', 'the maker'],
  [5, 'selection. To consider if', 'selection. To call it'],
  [6, '79 AD supply', '79 AD, supply'],
  [8, 'Neanderthals1', 'Neanderthals'],
  [11, 'letters related', 'letters relate'],
  [11, 'The progressive ', 'The progressives '],
  [13, 'spirit. Moreover', 'spirit.\' Moreover'],
  [14, 'conditions?]', 'conditions?'],
  [15, 'a ‘sweatshops\', the computers are', 'a letter. In these'],
  [15, 'draft a ‘sweatshops\', the…', 'draft a letter. In these…'],
  [15, 'and sealed-cabin', 'and \'sealed-cabin'],
  [15, 'technology. We need', 'technology. \'We need'],
  [15, 'says. "How', 'says. \'How'],
];

const textOf = (blocks) => blocks.flatMap((b) => b.runs || []).map((r) => r.t || '').join('');
const cell = (text) => [{ type: 'p', runs: [{ t: text }] }];

function forms(text) {
  const out = [];
  for (let w of text.split(',').map((x) => x.trim())) {
    if (!NAMES.has(w)) w = w.toLowerCase();
    if (!out.includes(w)) out.push(w);
  }
  return out.join(', ');
}

/** The excerpt without the paragraph letters and line-break hyphens copied from the source file. */
function excerpt(blocks, passage, used) {
  return blocks.map((block) => {
    // Each character keeps its run, so that a fix also works across a bold word.
    const chars = block.runs.flatMap((r, i) => r.t.split('').map((c) => [c, i]));
    const text = () => chars.map((x) => x[0]).join('');
    const change = (at, find, to) => {
      let a = 0;
      let z = 0;
      while (a < find.length && a < to.length && find[a] === to[a]) a++;
      while (z < find.length - a && z < to.length - a && find.at(-1 - z) === to.at(-1 - z)) z++;
      const removed = find.length - a - z;
      const run = chars[removed ? at + a : Math.max(at + a - 1, 0)][1];
      chars.splice(at + a, removed, ...to.slice(a, to.length - z).split('').map((c) => [c, run]));
    };
    for (let m; (m = /(?<=[\p{L}\d])- (?=\p{L})/u.exec(text())); ) change(m.index, '- ', '-');
    for (const p of passage.body) {
      if (!p.letter) continue;
      const start = p.runs.map((x) => x.t || '').join('').slice(0, 8);
      const at = text().indexOf(`${p.letter} ${start}`);
      if (at >= 0) change(at, `${p.letter} `, '');
    }
    for (const fix of EXCERPT_FIXES) {
      const at = fix[0] === passage.number ? text().indexOf(fix[1]) : -1;
      if (at < 0) continue;
      change(at, fix[1], fix[2]);
      used.add(fix);
    }
    const runs = block.runs.map((r, i) => ({ ...r, t: chars.filter((x) => x[1] === i).map((x) => x[0]).join('') }));
    return { ...block, runs: runs.filter((r) => r.t) };
  });
}

/** topic data -> the same data with the AWL tables rearranged. Stops when a word has no meaning. */
export function withMeanings(data, file) {
  if (!data.passages.some((p) => p.vocab?.length)) return data;
  const meanings = JSON.parse(fs.readFileSync(file, 'utf8'));
  const used = new Set();
  const passages = data.passages.map((p) => {
    if (!p.vocab?.length) return p;
    const words = meanings[p.number] || {};
    const seen = new Set();
    const vocab = p.vocab.map((b) => {
      if (b.type !== 'table' || textOf(b.rows[0][0]) !== AWL_HEADER) return b;
      const [head, ...rows] = b.rows;
      return {
        ...b,
        rows: [
          [head[2], head[1], cell('Nghĩa tiếng Việt'), head[3]],
          ...rows.map(([word, sublist, shown, context]) => {
            const key = textOf(word).trim();
            if (!words[key]) throw new Error(`vocabulary: unit ${p.number} has no meaning for "${key}" in ${file}`);
            seen.add(key);
            return [cell(forms(textOf(shown))), sublist, cell(words[key]), excerpt(context, p, used)];
          }),
        ],
      };
    });
    const extra = Object.keys(words).filter((k) => !seen.has(k));
    if (extra.length) throw new Error(`vocabulary: unit ${p.number} has meanings for words not in its table: ${extra.join(', ')}`);
    return { ...p, vocab };
  });
  const unused = EXCERPT_FIXES.filter((f) => !used.has(f));
  if (unused.length) console.log(`vocabulary: excerpt fixes no longer needed: ${unused.map((f) => `unit ${f[0]} "${f[1]}"`).join('; ')}`);
  return { ...data, passages };
}
