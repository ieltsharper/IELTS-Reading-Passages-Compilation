"""Convert the text of a tuhoc.dolenglish.vn passage page (fetched with curl, see dol_text.py) into the same
'printed test' line format that focus_print.py parses, and drop it in the text cache under a given key.
Question numbers are shifted to the real test numbers read from the 'boxes 27-31' instruction."""
import hashlib, re, subprocess, sys
from html.parser import HTMLParser
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import focus_print as fp

BLOCK = {'div', 'p', 'h1', 'h2', 'h3', 'h4', 'li', 'br', 'section', 'article', 'button', 'tr'}


class _P(HTMLParser):
    def __init__(s):
        super().__init__(); s.out = []; s.skip = 0
    def handle_starttag(s, t, a):
        if t in ('script', 'style', 'svg'): s.skip += 1
        if t in BLOCK: s.out.append('\n')
    def handle_endtag(s, t):
        if t in ('script', 'style', 'svg'): s.skip -= 1
        if t in BLOCK: s.out.append('\n')
    def handle_data(s, d):
        if not s.skip: s.out.append(d)


def fetch_lines(url):
    raw = subprocess.run(['curl', '-s', '-A', 'Mozilla/5.0', url], capture_output=True).stdout.decode('utf8')
    p = _P(); p.feed(raw)
    return [l for l in (x.strip() for x in ''.join(p.out).replace('\u200b', '').replace('\ufeff', '\ufeff').split('\n')) if l]


def convert(lines, title, rel, gap_tail=True):
    """-> list of printed-format lines; also written to the text cache for `rel`."""
    ps = max(i for i, l in enumerate(lines) if l.startswith('📖'))
    qs = next(i for i, l in enumerate(lines) if l.startswith('❓') and i > ps)
    ks = next(i for i, l in enumerate(lines) if l.startswith('🔥') and i > qs)
    passage = lines[ps + 2:qs]                       # skip the page's own heading
    Q = [l for l in lines[qs + 1:ks] if not l.startswith('Làm bài ngay')]
    fixed, i = [], 0
    while i < len(passage):                           # lettered paragraphs: 'A' then 'A. text' -> 'A<TAB>text'
        if re.match(r'^[A-I]$', passage[i]) and i + 1 < len(passage) and passage[i + 1].startswith(passage[i] + '. '):
            fixed.append(passage[i] + '\t' + passage[i + 1][3:]); i += 2
        else:
            fixed.append(passage[i]); i += 1
    passage = fixed
    out = [title, 'You should spend about 20 minutes on Questions 27-40 which are based on Reading Passage 3.', *passage]
    # real numbers
    off = 26                                          # these are all Reading Passage 3 = Questions 27-40
    heads = [i for i, l in enumerate(Q) if re.match(r'^Questions?\s+\d+\s*[-–]\s*\d+$|^Question\s+\d+$', l)]
    for k, h in enumerate(heads):
        end = heads[k + 1] if k + 1 < len(heads) else len(Q)
        m = re.match(r'^Questions?\s+(\d+)(?:\s*[-–]\s*(\d+))?$', Q[h])
        a, b = int(m.group(1)) + off, int(m.group(2) or m.group(1)) + off
        out.append(f'Questions {a}–{b}')
        blk = Q[h + 1:end]
        # intro lines until first bare number
        j = next((i for i, l in enumerate(blk) if re.match(r'^\d+\.?$', l) and int(l.rstrip('.')) <= 20 and not (i and re.match(r'^[A-L]$', blk[i - 1]))), len(blk))
        intro = [re.sub(r'boxes\s+\d+\s*[-–]\s*\d+', lambda mm: 'boxes ' + '-'.join(str(int(x) ) for x in re.findall(r'\d+', mm.group(0))), l) for l in blk[:j]]
        body = blk[j:]
        has_gaps = any(re.match(r'^\d+\.$', l) and i + 1 < len(body) and body[i + 1].startswith('\ufeff') for i, l in enumerate(body))
        if has_gaps:                                      # summary: the text starts right after the 'Write ... boxes' line
            w = max(i for i, l in enumerate(blk) if re.match(r'^(Write|In boxes|Choose|Complete|Use|Answer)', l) and i < j)
            intro, body = blk[:w + 1], blk[w + 1:]
        intro = [re.sub(r'^(YES|NO|NOT GIVEN|TRUE|FALSE)\s*[-–]?\s*(if .*)$', r'\1\t\2', l) for l in intro if l != 'Write:']
        merged, x = [], 0
        while x < len(intro):                             # option lists printed as 'A' / 'text' pairs
            if re.match(r'^[A-L]$', intro[x]) and x + 1 < len(intro):
                merged.append(f'{intro[x]}\t{intro[x + 1]}'); x += 2
            else:
                merged.append(intro[x]); x += 1
        intro = merged
        out.extend(intro)
        if has_gaps:
            # summary with gaps
            text, i = [], 0
            opts_at = next((i for i in range(len(body) - 1) if re.match(r'^A$', body[i]) and re.match(r'^[A-L]$', body[i + 2] if i + 2 < len(body) else '')), len(body))
            main, optlines = body[:opts_at], body[opts_at:]
            buf = ''
            if len(main[0]) < 70 and not main[0].endswith(('.', ',')):
                out.append(main[0]); main = main[1:]
            for l in main:
                m2 = re.match(r'^(\d+)\.$', l)
                buf += (f' {int(m2.group(1)) + off}………' if m2 else (' ' + l.replace('\ufeff', '')))
            out.append(re.sub(r'\s+', ' ', buf).strip())
            for x in range(0, len(optlines) - 1, 2):
                out.append(f'{optlines[x]}\t{optlines[x + 1]}')
            continue
        i = 0
        while i < len(body):
            m2 = re.match(r'^(\d+)\.?$', body[i])
            n = int(m2.group(1)) + off
            if body[i + 1] == '\ufeff':                    # short-answer question: gap goes after the question
                out.append(f'{body[i + 2]} {n}………')
                i += 3
                continue
            out.append(f'{n}\t{body[i + 1]}')
            i += 2
            while i < len(body) and re.match(r'^[A-L]$', body[i]) and i + 1 < len(body):
                out.append(f'{body[i]}\t{body[i + 1]}'); i += 2
    h = hashlib.sha1(rel.encode()).hexdigest()[:12]
    fp.CACHE.mkdir(parents=True, exist_ok=True)
    (fp.CACHE / f'{h}.txt').write_text('\n'.join(out), encoding='utf8')
    return out


if __name__ == '__main__':
    url, title, rel = sys.argv[1:4]
    L = convert(fetch_lines(url), title, rel)
    print('\n'.join(L))
