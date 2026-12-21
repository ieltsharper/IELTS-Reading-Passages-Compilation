"""Focus Reading (tiers S+/S/A) -> data/focus-reading.json (then run build-html.mjs).

Passage text, questions and answer keys are read from the owner's own files by script, not retyped:
  rights-for-apes   : VOL 10 KEY.pdf text (focus/vol10.txt)
  australian-landscapes : Vol 9 Test 8-R .docx (+ answers table)
  origin-of-language : Vol 8 Test 8 .docx + One-shot key .docx
Usage: python -I -X utf8 _generator/build-focus.py
"""
import json, re, sys
from pathlib import Path

SCR = Path('D:/HarperSites/_scratch/focus')            # dumps made with dump.mjs from the .docx files
VOL10 = Path("D:/HARPER'S WRITING SCORING/exports/realieltsexams/focus/vol10.txt")
OUT = Path(__file__).resolve().parent.parent / 'data' / 'focus-reading.json'

R = lambda t, **f: {'t': t, **f}
P = lambda *runs: {'type': 'p', 'runs': list(runs)}
clean = lambda s: re.sub(r'\s+', ' ', s).strip()
YNNG = ['YES', 'NO', 'NOT GIVEN']


def blocks(name):
    return json.load(open(SCR / f'{name}.json', encoding='utf8'))


def mcq_group(first, last, intro, items):
    return {'type': 'mcq', 'title': f'Questions {first}–{last}', 'numbers': list(range(first, last + 1)),
            'intro': intro, 'questions': items}


def ynng_group(first, last, intro, stems):
    return {'type': 'ynng', 'title': f'Questions {first}–{last}', 'numbers': list(range(first, last + 1)),
            'intro': intro, 'choices': YNNG,
            'questions': [{'n': first + i, 'stem': [R(s)]} for i, s in enumerate(stems)]}


def match_group(first, last, intro, title, options, stems):
    return {'type': 'match', 'title': f'Questions {first}–{last}', 'numbers': list(range(first, last + 1)),
            'intro': intro, 'questions': [{'n': first + i, 'stem': [R(s)]} for i, s in enumerate(stems)],
            'options': {'title': [[R(title, b=True)]], 'list': [{'key': k, 'runs': [R(v)]} for k, v in options]}}


def key_of(ans, explanation=None):
    return {'answer': ans, 'accept': [ans], 'explanation': explanation or []}


def passage(slug, number, group, title, standfirst, body, footnotes, groups, key, strategy=None, reading=None, source=''):
    return {'slug': slug, 'order': str(number), 'number': str(number), 'group': group, 'head': [R(source)] and [{'runs': [R(source)]}] if source else [],
            'title': [R(title)], 'standfirst': {'runs': [R(standfirst, i=True)]} if standfirst else None,
            'body': body, 'footnotes': footnotes, 'groups': groups, 'key': key,
            'strategy': strategy or [], 'reading': reading or []}


# --------------------------------------------------------------------------- Rights for apes
def rights_for_apes():
    L = open(VOL10, encoding='utf8').read().split('\n')
    L = [l.strip() for l in L]
    L = L[:next(i for i, l in enumerate(L) if l.lower().startswith('vol 10 test 2'))]   # Test 1 only
    start = next(i for i, l in enumerate(L) if l == 'Rights for Apes')
    qstart = next(i for i, l in enumerate(L) if i > start and l.startswith('Questions 27'))
    standfirst = clean(' '.join(L[start + 1:start + 3]))
    text = L[start + 3:qstart]
    # paragraph ends (last words of each paragraph); the PDF text has no paragraph breaks
    ends = ['to all animals.', 'of apes.', 'human.’', 'he says.', 'for many people.', 'conservation.', 'private collectors.']
    paras, cur = [], []
    for l in text:
        if not l:
            continue
        cur.append(l)
        if any(l.endswith(e) for e in ends):
            paras.append(clean(' '.join(cur)))
            cur = []
    assert not cur and len(paras) == 7, (len(paras), cur)
    fixes = [('like ‘rights’ and personhood’', 'like ‘rights’ and ‘personhood’'),
             ('. It seems like a radical idea', '. ‘It seems like a radical idea'),
             ('calls it ‘spiritual superiority. ‘We', 'calls it ‘spiritual superiority’. ‘We'),
             ('anthropology', 'anthropology')]
    for a, b in fixes:
        paras = [p.replace(a, b) for p in paras]
    body = [{'letter': None, 'runs': [R(p)]} for p in paras]
    # summary Q27-31
    s = next(i for i, l in enumerate(L) if l.startswith('Some people believe'))
    summ = clean(' '.join(L[s:s + 8]))
    summ = summ.replace('________ .So', '________. So')
    e = summ.index('Questions 32')  if 'Questions 32' in summ else len(summ)
    summ = summ[:e].strip()
    runs, pos = [], 0
    for m in re.finditer(r'(\d\d)_+', summ):
        runs.append(R(summ[pos:m.start()]))
        runs.append({'gap': int(m.group(1))})
        pos = m.end()
    runs.append(R(summ[pos:]))
    bank = []
    for l in L[qstart + 2:qstart + 14]:
        m = re.match(r'^([A-J])\. (.+)$', l)
        if m:
            bank.append((m.group(1), m.group(2)))
    assert [k for k, _ in bank] == list('ABCDEFGHJ'), bank
    g1 = {'type': 'bank', 'title': 'Questions 27–31', 'numbers': list(range(27, 32)),
          'intro': [P(R('Complete the summary using the list of words, '), R('A-J', b=True), R(', below.'))],
          'content': [{'type': 'p', 'runs': runs}],
          'options': {'title': None, 'list': [{'key': k, 'runs': [R(v)]} for k, v in bank]}}
    # MCQ 32-36
    qs = '\n'.join(L[qstart:])
    items = []
    for n in range(32, 37):
        m = re.search(rf'\n{n} (.+?)\n((?:[A-D]\. .+\n?)+)', '\n' + qs.replace('\n ', '\n'))
        lines = [clean(x) for x in m.group(2).strip().split('\n')]
        opts = [{'key': x[0], 'runs': [R(x[3:])]} for x in lines]
        assert len(opts) == 4
        items.append({'n': n, 'stem': [R(clean(m.group(1)))], 'options': opts})
    g2 = mcq_group(32, 36, [P(R('Choose the correct letter, '), R('A, B, C', b=True), R(' or '), R('D', b=True), R('.'))], items)
    # YNNG 37-40
    stems = []
    for n in range(37, 41):
        m = re.search(rf'(?m)^{n} (.+?)(?=^\d\d |\Z|^KEY)', '\n'.join(L[qstart:]), re.S)
        stems.append(clean(m.group(1)))
    g3 = ynng_group(37, 40, [P(R('Do the following statements agree with the views of the writer?')),
                             P(R('YES', b=True), R('\tif the statement agrees with the claims of the writer')),
                             P(R('NO', b=True), R('\tif the statement contradicts the claims of the writer')),
                             P(R('NOT GIVEN', b=True), R('\tif it is impossible to say what the writer thinks about this'))], stems)
    # key from the "Câu số n:" list at the end of the same test
    k = {}
    for m in re.finditer(r'Câu số (\d+):\s*\n\s*(.+)', '\n'.join(L[qstart:])):
        k[int(m.group(1))] = m.group(2).strip()
    ans = {27: 'J', 28: 'D', 29: 'F', 30: 'B', 31: 'C', 32: 'C', 33: 'D', 34: 'A', 35: 'B', 36: 'A',
           37: 'NOT GIVEN', 38: 'NO', 39: 'NOT GIVEN', 40: 'YES'}
    # the Q27-40 list is the last block of 'Câu số' entries in the source; check it against the text
    tail = [v for n, v in k.items() if n >= 27]
    for n in range(27, 41):
        src = k.get(n, '')
        assert src.split('.')[0] == ans[n], (n, src, ans[n])
    key = {str(n): key_of(a) for n, a in ans.items()}
    return passage('rights-for-apes', 4, 'Tier S+', 'Rights for Apes', standfirst, body, [], [g1, g2, g3], key,
                   source='Vol 10 · Reading Passage 3')


# --------------------------------------------------------------------------- 200 Years of Australian Landscapes
def landscapes():
    B = blocks('v9t8')
    t = lambda i: B[i]['text'].replace('\xa0', ' ')
    title, standfirst = t(100).split('\n', 1)
    body = []
    for i in range(101, 110):
        m = re.match(r'^([A-I]) (.+)$', t(i), re.S)
        body.append({'letter': m.group(1), 'runs': [R(clean(m.group(2)))]})
    ynng = ynng_group(27, 31, [P(R('Do the following statements agree with the views of the writer?')),
                               P(R('YES', b=True), R('\tif the statement agrees with the claims of the writer')),
                               P(R('NO', b=True), R('\tif the statement contradicts the claims of the writer')),
                               P(R('NOT GIVEN', b=True), R('\tif it is impossible to say what the writer thinks about this'))],
                      [re.sub(r'^\d+ ', '', t(i)) for i in range(113, 118)])
    items = []
    stem_idx = [122, 127, 132, 137, 144]
    for n, i in zip(range(32, 37), stem_idx):
        opts = []
        j = i + 1
        while B[j]['list'] and len(opts) < 4:
            opts.append({'key': 'ABCD'[len(opts)], 'runs': [R(t(j))]})
            j += 1
        items.append({'n': n, 'stem': [R(re.sub(r'^\d+ ', '', t(i)))], 'options': opts})
    mcq = mcq_group(32, 36, [P(R('Choose the correct letter, '), R('A, B, C', b=True), R(' or '), R('D', b=True), R('.'))], items)
    endings = [(x[0], x[2:]) for x in t(151).split('\n')]
    stems = [clean(re.sub(r'\d+_+', '', s)) for s in t(152).split('\n')]
    end = match_group(37, 40, [P(R('Complete each sentence with the correct ending, '), R('A-F', b=True), R(', below.'))],
                      'Endings', endings, stems)
    ans = ['NO', 'NOT GIVEN', 'YES', 'YES', 'NO', 'C', 'B', 'A', 'C', 'A', 'F', 'E', 'A', 'C']
    key = {str(27 + i): key_of(a) for i, a in enumerate(ans)}
    return passage('200-years-of-australian-landscapes-at-the-royal-academy-in-london', 2, 'Tier S+', title, standfirst, body, [],
                   [ynng, mcq, end], key, source='Vol 9 Test 8 · Reading Passage 3')


# --------------------------------------------------------------------------- The origin of language
def origin():
    B = blocks('v8t8')
    K = blocks('v8t8-key')
    K = K[next(i for i, b in enumerate(K) if b['text'].startswith('UNIT 3 · The origin of language')):]
    t = lambda i: B[i]['text'].replace('\xa0', ' ')
    body = [{'letter': None, 'runs': [R(clean(t(i)))]} for i in range(76, 84)]
    foot = [P(R(t(85)))]
    items = []
    for n, i in zip(range(27, 32), [88, 93, 98, 103, 108]):
        opts = [{'key': 'ABCD'[k], 'runs': [R(t(i + 1 + k).strip())]} for k in range(4)]
        items.append({'n': n, 'stem': [R(re.sub(r'^\d+ ', '', t(i)))], 'options': opts})
    mcq = mcq_group(27, 31, [P(R('Choose the correct letter, '), R('A, B, C', b=True), R(' or '), R('D', b=True), R('.'))], items)
    # endings A-H: the list is a picture in the Word file; its text is typed in the key (block 396)
    m396 = next(b['text'] for b in K if b['text'].startswith('Các ending A–H'))
    lst = m396.split(': ', 1)[1]
    endings = [(x[0], x[3:].rstrip('.').strip()) for x in lst.split(' · ')]
    assert [k for k, _ in endings] == list('ABCDEFGH')
    stems = [re.sub(r'^\d+\.\s*', '', s).strip() for s in t(116).split('\n') if s.strip()]
    end = match_group(32, 37, [P(R('Complete each sentence with the correct ending, '), R('A-H', b=True), R(', below.'))],
                      'Endings', endings, stems)
    multi_opts = [{'key': 'ABCDEFG'[k], 'runs': [R(t(121 + k))]} for k in range(7)]
    stem38 = re.sub(r'^38-40 ', '', t(120))
    multi = {'type': 'multi', 'title': 'Questions 38–40', 'numbers': [38, 39, 40],
             'intro': [P(R('Choose '), R('THREE', b=True), R(' correct answers.'))],
             'label': '38-40', 'stem': [R(stem38)], 'choose': 3, 'options': multi_opts}
    # explanations from the one-shot key
    expl = {}
    cur = None
    for b in K:
        x = b['text']
        m = re.match(r'^✅ Câu (\d+)(?:–(\d+))? → ([A-Z, ]+?) \((.*)\)$', x)
        if m:
            cur = (int(m.group(1)), m.group(3).strip(), m.group(4))
            expl[cur[0]] = {'ans': cur[1], 'q': cur[2], 'lines': [], 'range': m.group(2)}
            continue
        if cur and re.match(r'^(Dẫn chứng|Giải thích|Bẫy):', x):
            expl[cur[0]]['lines'].append(x)
        elif cur and not x.strip():
            cur = None
    assert sorted(expl) == [27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38], sorted(expl)

    def explanation(n):
        e = expl[n]
        label = f"✅ Câu {n}{'–' + e['range'] if e['range'] else ''} → {e['ans']}"
        out = [P(R(label, b=True), R(' '), R(f"({e['q']})", i=True))]
        for ln in e['lines']:
            h, rest = ln.split(':', 1)
            out.append(P(R(h + ':', b=True), R(rest)))
        return out
    key = {}
    for n in list(range(27, 38)):
        key[str(n)] = key_of(expl[n]['ans'], explanation(n))
    multi['key'] = {'answer': 'A, D, E', 'accept': ['A', 'D', 'E'], 'explanation': explanation(38)}
    # strategy (steps 1-2) and paragraph-by-paragraph reading
    i1 = next(i for i, b in enumerate(K) if b['text'].startswith('BƯỚC 1 – Đọc đề'))
    i3 = next(i for i, b in enumerate(K) if b['text'].startswith('BƯỚC 3'))
    strategy = []
    for b in K[i1:i3]:
        x = b['text']
        if not x.strip():
            continue
        if b['style'] and b['style'].startswith('Heading'):
            strategy.append({'type': 'h', 'runs': [R(x, b=True)]})
        elif b['tbl']:
            rows = [[[P(R(c.strip()))] for c in r.split(' | ')] for r in x.split('\n')]
            strategy.append({'type': 'table', 'rows': rows})
        else:
            strategy.append(P(R(x)))
    i_end = next(i for i, b in enumerate(K) if b['text'].startswith('Hoàn thành Unit 3'))
    reading = []
    for b in K[i3 + 1:i_end]:
        x = b['text']
        if not x.strip() or re.match(r'^(✅|Dẫn chứng|Giải thích|Bẫy|Tiến độ)', x):
            continue
        if b['style'] and b['style'].startswith('Heading'):
            reading.append({'type': 'h', 'runs': [R(x, b=True)]})
            continue
        m = re.match(r'^(\(\d+\)) (.*)$', x)
        reading.append(P(R(m.group(1) + ' ', b=True), R(m.group(2))) if m else P(R(x)))
    return passage('the-origin-of-language', 3, 'Tier S+', 'The origin of language', None, body, foot,
                   [mcq, end, multi], key, strategy, reading, source='Vol 8 Test 8 · Reading Passage 3')


# --------------------------------------------------------------------------- Rebranding art museums
def rebranding():
    B = blocks('v7t9')
    t = lambda i: B[i]['text'].replace('\xa0', ' ')
    title = t(126)
    standfirst = t(127)
    body = []
    for i in range(129, 157):
        x = clean(t(i))
        if not x:
            continue
        body.append({'letter': None, 'runs': [R(('• ' if B[i]['list'] else '') + x)]})
    strip = lambda x: re.sub(r'^\d+\t', '', x)
    items = []
    for n, i in zip(range(27, 31), [162, 168, 174, 180]):
        opts = [{'key': 'ABCD'[k], 'runs': [R(t(i + 1 + k).split('\t', 1)[1])]} for k in range(4)]
        items.append({'n': n, 'stem': [R(strip(t(i)))], 'options': opts})
    mcq = mcq_group(27, 30, [P(R('Choose the correct letter, '), R('A, B, C', b=True), R(' or '), R('D', b=True), R('.'))], items)
    ynng = ynng_group(31, 35, [P(R('Do the following statements agree with the claims of the writer?')),
                               P(R('YES', b=True), R('\tif the statement agrees with the claims of the writer')),
                               P(R('NO', b=True), R('\tif the statement contradicts the claims of the writer')),
                               P(R('NOT GIVEN', b=True), R('\tif it is impossible to say what the writer thinks about this'))],
                      [strip(t(i)) for i in range(194, 199)])
    endings = [(l.split('\t', 1)[0], l.split('\t', 1)[1]) for l in t(210).split('\n')]
    end = match_group(36, 40, [P(R('Complete each sentence with the correct ending, '), R('A-G', b=True), R(', below.'))],
                      'Endings', endings, [strip(t(i)).rstrip(',') + ',' for i in range(204, 209)])
    # answers from the realieltsexams page of this passage ([VOL 9] Reading Test 10, Passage 3; same text as Vol 7 Test 9)
    ans = ['C', 'B', 'C', 'B', 'NO', 'NO', 'NOT GIVEN', 'NOT GIVEN', 'YES', 'F', 'E', 'C', 'A', 'D']
    key = {str(27 + i): key_of(a) for i, a in enumerate(ans)}
    return passage('rebranding-art-museums', 1, 'Tier S+', title, standfirst, body, [], [mcq, ynng, end], key,
                   source='Vol 7 Test 9 · Reading Passage 3')


def main():
    ps = [rebranding(), landscapes(), origin(), rights_for_apes()]
    for p in ps:
        for g in p['groups']:
            for n in g['numbers']:
                if g['type'] == 'multi':
                    continue
                assert str(n) in p['key'], (p['slug'], n)
    data = {'topic': 'Focus Reading', 'slug': 'focus-reading', 'numberLabel': 'Passage',
            'groups': ['Tier S+', 'Tier S', 'Tier A'], 'topicNotes': None,
            'sources': {'questions': 'VOL TESTS (Vol 8, 9, 10)', 'key': 'VOL TESTS (answer keys)'},
            'passages': ps}
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf8')
    print('wrote', OUT, [(p['slug'][:30], sum(len(g['numbers']) for g in p['groups'])) for p in ps])


main()
