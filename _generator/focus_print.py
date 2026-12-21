"""Parse a passage + its questions out of the text dump of a printed test (.docx text cache) into the
passage structure used by build-focus.py. Text and options are copied by script, not retyped."""
import hashlib, re
from pathlib import Path

CACHE = Path("D:/HARPER'S WRITING SCORING/exports/realieltsexams/focus/text_cache")
R = lambda t, **f: {'t': t, **f}
P = lambda *runs: {'type': 'p', 'runs': list(runs)}
clean = lambda s: re.sub(r'\s+', ' ', s.replace('\u200b', '').replace('\u202d', '').replace('\u202c', '')).strip()
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
HDR = re.compile(r'^Questions?\s+(\d+)\s*(?:[-–—]|to)?\s*(\d+)?\s*$', re.I)
KW = re.compile(r'^(YES|NO|NOT GIVEN|TRUE|FALSE)\t+(.*)$')


def lines_of(rel):
    h = hashlib.sha1(rel.encode()).hexdigest()[:12]
    return [l.rstrip() for l in open(CACHE / f'{h}.txt', encoding='utf8').read().split('\n')]


def passage_parts(rel, title, first, last, sf=0, after=None):
    """-> (standfirst, body paragraphs, question-group chunks). first/last = question numbers in the printed test."""
    L = lines_of(rel)
    cands = [i for i, l in enumerate(L) if norm(l) == norm(title)]
    start = next(i for i in cands if any(HDR.match(x.strip()) for x in L[i:i + 80]))
    qi = next(i for i in range(start, len(L)) if (m := HDR.match(L[i].strip())) and int(m.group(1)) == first)
    text = [l for l in L[start + 1:qi] if l.strip() and not re.match(r'^(READING PASSAGE|You should spend)', l)]
    standfirst = clean(' '.join(text[:sf])) if sf else None
    text = text[sf:]
    body, i = [], 0
    while i < len(text):
        l = text[i].strip()
        m = re.match(r'^([A-I])[\t ]+(\S.*)$', l)
        if re.match(r'^[A-I]$', l) and i + 1 < len(text):
            body.append({'letter': l, 'runs': [R(clean(text[i + 1]))]}); i += 2; continue
        if m and not l.startswith('A ') and not l.startswith('I '):
            body.append({'letter': m.group(1), 'runs': [R(clean(m.group(2)))]}); i += 1; continue
        body.append({'letter': None, 'runs': [R(clean(l))]}); i += 1
    # question chunks
    Q = L[qi:]
    heads = [i for i, l in enumerate(Q) if (m := HDR.match(l.strip())) and first <= int(m.group(1)) <= last]
    chunks = []
    for k, h in enumerate(heads):
        end = heads[k + 1] if k + 1 < len(heads) else len(Q)
        m = HDR.match(Q[h].strip())
        a, b = int(m.group(1)), int(m.group(2) or m.group(1))
        chunk = Q[h + 1:end]
        if k + 1 == len(heads):
            # cut after the last question (stop at the next passage/section marker)
            cut = next((j for j, l in enumerate(chunk) if re.match(r'^(READING PASSAGE|LISTENING|L I S T|PART \d|PASSAGE \d)', l.strip(), re.I)), len(chunk))
            chunk = chunk[:cut]
        chunks.append((a, b, [l for l in chunk]))
    return standfirst, body, chunks


def intro_blocks(lines):
    out = []
    for l in lines:
        s = l.strip()
        if not s or re.match(r'^(Write|In boxes|Choose .* in boxes|Write the correct letter)', s) and 'boxes' in s:
            continue
        m = KW.match(s)
        out.append(P(R(m.group(1), b=True), R('\t' + m.group(2))) if m else P(R(clean(s))))
    return out


def stems_and_rest(lines, a, b):
    """split lines into instruction lines and numbered stems (n, text, [following lines])."""
    first = next((i for i, l in enumerate(lines) if re.match(rf'^\s*{a}[\t ]+\S', l)), None)
    return first


def parse_group(a, b, lines, force=None):
    nums = list(range(a, b + 1))
    inst_text = ' '.join(lines[:12]).lower()
    kind = force
    if not kind:
        if re.search(r'\byes\b', inst_text) and 'not given' in inst_text:
            kind = 'ynng'
        elif re.search(r'\btrue\b', inst_text) and 'not given' in inst_text:
            kind = 'tfng'
        elif re.search(r'choose (two|three)', inst_text):
            kind = 'multi'
        elif re.search(r'correct ending|match each|match the|which paragraph|look at the following|which (section|person)|contains the following', inst_text):
            kind = 'match'
        elif re.search(r'list of words|list of phrases|from the box', inst_text) and re.search(r'summary|notes?|sentences|table|flow', inst_text) and re.search(r'^[A-L]\t', '\n'.join(lines), re.M):
            kind = 'bank'
        elif re.search(r'no more than|words? from the passage|one word', inst_text) and not re.search(r'choose the correct', inst_text):
            kind = 'gap'
        elif re.search(r'choose the (correct )?(letter|answer)', inst_text):
            kind = 'match' if re.search(r'^[A-L]\t', '\n'.join(lines[:10]), re.M) else 'mcq'
        elif re.search(r'which paragraph|contains the following|match', inst_text):
            kind = 'match'
        elif re.search(r'complete|write no more|one word|answer the questions', inst_text):
            kind = 'gap'
    return kind


def numbered(lines, nums):
    """index of the first line of each numbered stem: {n: line index}"""
    pos = {}
    for n in nums:
        for i, l in enumerate(lines):
            if re.match(rf'^\s*{n}(?:[\t ]+|(?=[A-Za-z]))\S', l) and n not in pos and (not pos or i > max(pos.values())):
                pos[n] = i; break
    return pos


def build_group(a, b, lines, kind):
    nums = list(range(a, b + 1))
    title = f'Questions {a}–{b}' if b > a else f'Question {a}'
    pos = numbered(lines, nums)
    if kind in ('ynng', 'tfng'):
        if len(pos) < len(nums):                          # statements printed without numbers
            last_kw = max(i for i, l in enumerate(lines) if KW.match(l.strip()))
            raw = [l.strip() for l in lines[last_kw + 1:] if l.strip()]
            assert len(raw) == len(nums), (title, len(raw))
            lines = lines[:last_kw + 1] + [f'{n}\t{t}' for n, t in zip(nums, raw)]
            pos = numbered(lines, nums)
        intro = intro_blocks(lines[:pos[a]])
        stems = []
        for n in nums:
            s = re.sub(rf'^\s*{n}[\t ]+', '', lines[pos[n]])
            stems.append({'n': n, 'stem': [R(clean(s))]})
        return {'type': kind, 'title': title, 'numbers': nums, 'intro': intro,
                'choices': ['YES', 'NO', 'NOT GIVEN'] if kind == 'ynng' else ['TRUE', 'FALSE', 'NOT GIVEN'], 'questions': stems}
    if kind == 'mcq' and len(pos) < len(nums):          # questions printed without their numbers: stem + 4 options in turn
        ws = next(i for i, l in enumerate(lines) if re.match(r'^Write', l.strip()))
        body = [l.strip() for l in lines[ws + 1:] if l.strip()]
        body = [re.sub(r'^\d+[\t ]+', '', l) for l in body]
        assert len(body) >= 5 * len(nums), (title, len(body))
        qs = [{'n': n, 'stem': [R(clean(body[5 * k]))],
               'options': [{'key': 'ABCD'[m], 'runs': [R(clean(o))]} for m, o in enumerate(body[5 * k + 1:5 * k + 5])]} for k, n in enumerate(nums)]
        return {'type': 'mcq', 'title': title, 'numbers': nums, 'intro': intro_blocks(lines[:ws + 1]), 'questions': qs}
    if kind == 'mcq':
        intro = intro_blocks(lines[:pos[a]])
        qs = []
        for n in nums:
            i = pos[n]
            stem = re.sub(rf'^\s*{n}[\t ]+', '', lines[i])
            j = i + 1
            opts = []
            while j < len(lines) and len(opts) < 4 and not (n < b and j >= pos[n + 1]):
                if lines[j].strip():
                    opts.append(lines[j].strip())
                j += 1
            assert len(opts) == 4, (n, opts)
            qs.append({'n': n, 'stem': [R(clean(stem))], 'options': [{'key': 'ABCD'[k], 'runs': [R(clean(re.sub(r'^[A-D][\t .)]\s*', '', o)))]} for k, o in enumerate(opts)]})
        return {'type': 'mcq', 'title': title, 'numbers': nums, 'intro': intro, 'questions': qs}
    if kind in ('bank', 'gap'):
        # options list = trailing lines like "A\tword\tB\tword"
        rest = lines[:]
        opts = []
        ostart = None
        if kind == 'bank':
            ostart = next(i for i, l in enumerate(rest) if re.match(r'^[A-L]\t', l.strip()) and i > 3)
            blob = ' \t'.join(l for l in rest[ostart:] if l.strip())
            parts = re.split(r'(?:^|\t)\s*([A-L])\t', '\t' + blob.replace(' \t', '\t'))
            for k in range(1, len(parts) - 1, 2):
                opts.append((parts[k], clean(parts[k + 1])))
            rest = rest[:ostart]
        # instruction lines = until the first line that is not an instruction
        ins = 0
        while ins < len(rest) and (not rest[ins].strip() or re.match(r'^(Complete|Choose|Write|In boxes|Use|Answer|Questions|The list|NB|Do the)', rest[ins].strip(), re.I) or ins == 0):
            ins += 1
        intro = intro_blocks(rest[:ins])
        content = []
        for l in rest[ins:]:
            s = l.strip()
            if not s:
                continue
            runs = []
            last = 0
            for m in re.finditer(r'(?<!\d)(\d{1,2})\s*[….\u2026_]{2,}', s):
                n = int(m.group(1))
                if n in nums:
                    if m.start() > last:
                        runs.append(R(s[last:m.start()]))
                    runs.append({'gap': n}); last = m.end()
            if last < len(s):
                runs.append(R(s[last:]))
            for k, r in enumerate(runs):   # keep a space around a gap
                if 'gap' in r:
                    if k and runs[k - 1]['t'] and not runs[k - 1]['t'].endswith((' ', '(', '‘', '“')):
                        runs[k - 1]['t'] += ' '
                    if k + 1 < len(runs) and runs[k + 1]['t'] and re.match(r'[A-Za-z0-9(]', runs[k + 1]['t']):
                        runs[k + 1]['t'] = ' ' + runs[k + 1]['t']
            content.append({'type': 'p', 'runs': runs})
        g = {'type': kind, 'title': title, 'numbers': nums, 'intro': intro, 'content': content}
        if kind == 'bank':
            g['options'] = {'title': None, 'list': [{'key': k, 'runs': [R(v)]} for k, v in opts]}
        return g
    if kind == 'match':
        first = pos[a]
        intro = intro_blocks(lines[:first])
        stems = [{'n': n, 'stem': [R(clean(re.sub(rf'^\s*{n}[\t ]+', '', lines[pos[n]])))]} for n in nums]
        tail = lines[pos[b] + 1:]
        o = next((i for i, l in enumerate(tail) if re.match(r'^[A-L]\t', l.strip())), None)
        head_o = next((i for i, l in enumerate(lines[:first]) if re.match(r'^[A-L]\t', l.strip())), None)
        if o is None and head_o is not None:               # the list comes before the statements
            tail = lines[head_o:first] + ['']
            intro = intro_blocks(lines[:head_o])
            g = {'type': 'match', 'title': title, 'numbers': nums, 'intro': intro, 'questions': stems}
            o = 0
        g = {'type': 'match', 'title': title, 'numbers': nums, 'intro': intro, 'questions': stems}
        if o is None:
            m = re.search(r'\b([A-L])\s*[-–—]\s*([A-L])\b', ' '.join(lines[:first]))
            g['letters'] = [chr(c) for c in range(ord(m.group(1)), ord(m.group(2)) + 1)]
            return g
        otitle = next((l.strip() for l in reversed(tail[:o]) if l.strip()), None)
        blob = '\t'.join(l.strip() for l in tail[o:] if l.strip())
        parts = re.split(r'(?:^|\t)([A-L])\t', '\t' + blob)[1:]
        pairs = sorted((parts[k], clean(parts[k + 1])) for k in range(0, len(parts) - 1, 2))
        g['options'] = {'title': [[R(otitle, b=True)]] if otitle else None, 'list': [{'key': k, 'runs': [R(v)]} for k, v in pairs]}
        return g
    raise ValueError(f'{title}: kind {kind!r} needs manual handling')


def groups_of(chunks, force=None):
    force = force or {}
    out = []
    for a, b, lines in chunks:
        kind = parse_group(a, b, lines, force.get(a))
        out.append(build_group(a, b, lines, kind))
    return out
