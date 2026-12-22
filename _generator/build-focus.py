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
    if isinstance(ans, (list, tuple)):                    # several accepted spellings: the first one is shown
        return {'answer': ans[0], 'accept': list(ans), 'explanation': explanation or []}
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
    E = {
        27: ex(27, 'J – species', 'chỗ trống: other ___ that are judged to demonstrate understanding',
               '“…the proposal is not radical enough and should be extended to other intelligent social animals such as elephants and dolphins…”',
               'Một số người cho rằng chiến dịch chưa đủ cấp tiến (= does not go far enough) và muốn mở rộng (= include) sang các loài động vật thông minh khác (= judged to demonstrate understanding). Từ cần điền là loài → species.'),
        28: ex(28, 'D – regulations', 'chỗ trống: one country introduced ___ which went some way to protecting the apes',
               '“New Zealand considered … extending human rights to great apes in 1999 as part of its new animal welfare bill. … the bill did not go as far as granting apes individual legal rights, but did give them special status.”',
               '“one country” = New Zealand; “bill” (dự luật) được diễn đạt lại thành regulations (quy định, luật lệ). Dự luật không trao quyền cá nhân cho vượn nhưng cho chúng địa vị đặc biệt = “went some way to protecting”.'),
        29: ex(29, 'F – research', 'chỗ trống: anyone who is interested in using apes for ___ must first obtain the official go-ahead',
               '“Testing or teaching involving apes now requires government approval…”',
               '“the official go-ahead from the state” = government approval; “using apes for” = involving apes; “testing” là một dạng nghiên cứu → research.'),
        30: ex(30, 'B – well-being', 'chỗ trống: advances gained do not come at the expense of the animal’s ___',
               '“…must demonstrate that any likely benefits are not outweighed by harm to the individual animal.”',
               'advances = likely benefits; “do not come at the expense of” = “are not outweighed by harm”. Điều bị tổn hại là sức khỏe/phúc lợi của con vật → well-being.'),
        31: ex(31, 'C – knowledge', 'chỗ trống: projects that may lead to the acquisition of further ___ about the way apes function',
               '“In effect that means no biomedical testing, only studies that increase our understanding of these species.”',
               'Chỉ được làm những nghiên cứu giúp hiểu rõ hơn (increase our understanding) về loài vượn = acquisition of further knowledge.'),
        32: ex(32, 'C', 'vì sao Stumpe nhắc đến “layman’s terms”?',
               '“…terms like ‘rights’ and ‘personhood’. It seems like a radical idea and that scares people, but when we talk about rights, it really just means protection in layman’s terms.”',
               'Các từ “rights”, “personhood” nghe to tát, khiến người ta sợ, trong khi nói đơn giản thì chỉ là “protection”. Vậy Stumpe cho rằng thuật ngữ bị thổi phồng (inflated) đó là không cần thiết.',
               'A, D không được nhắc; B sai vì bà không nói người vận động ngại chỉ trích luật.'),
        33: ex(33, 'D', 'theo Singer, gốc rễ của vấn đề',
               '“‘It’s that gulf between humans and animals that people want to maintain,’ he says.”',
               'Singer nói người ta muốn giữ khoảng cách giữa con người và động vật, tức muốn coi mình tách biệt khỏi loài vật (= “speciesism”).',
               'A: trí thông minh và nhận thức là điều kiện để được hưởng quyền, không phải nguyên nhân của vấn đề. B, C: không có thông tin về việc người ta bất đồng về mức thông minh hay thấy nguyên tắc đạo đức khó hiểu.'),
        34: ex(34, 'A', 'nếu ý tưởng hiện nay của Francione được áp dụng',
               '“…all sentient beings should have just one right: the right not to be treated as the property of humans. … it would bring an end to captive animals altogether.”',
               'Chấm dứt hoàn toàn việc nuôi nhốt động vật (captive animals) → động vật có tri giác không thể bị nhốt trong lồng.',
               'C sai vì Francione chỉ đề xuất MỘT quyền duy nhất, không phải mọi quyền như con người. B: không nhắc “mọi hình thức nông nghiệp”. D: “shelter” (nơi trú ẩn) khác với việc nuôi nhốt; ông không cấm cho động vật chỗ trú.'),
        35: ex(35, 'B', 'thái độ của tác giả với lý thuyết của Francione',
               '“Francione’s approach is certainly several steps too far for many people.”',
               'Tác giả cho rằng cách tiếp cận này “quá xa” với nhiều người → nghi ngờ khả năng nó được chấp nhận rộng rãi.',
               'A: “logical inconsistency” là mâu thuẫn của chương trình GAP chứ không phải của Francione. C, D: tác giả không thể hiện sự yên tâm hay hài lòng.'),
        36: ex(36, 'A', 'de Waal thay đổi góc nhìn của cuộc thảo luận như thế nào?',
               '“He believes the emphasis should be on the obligations humans have towards other animals, both for their care and for their conservation.”',
               'De Waal muốn nhấn mạnh nghĩa vụ của con người trong việc chăm sóc động vật = focus on the way people look after animals.',
               'B: ông nói quyền chỉ áp dụng cho ai gánh được trách nhiệm trong xã hội, không phải “ý thức đạo đức”. C, D không được nhắc.'),
        37: ex(37, 'NOT GIVEN', 'động vật đặc biệt có giá trị bị nuôi nhốt dễ được luật bảo vệ hơn',
               '(không có)',
               'Bài không so sánh mức bảo vệ pháp lý giữa động vật “có giá trị” và các động vật khác → thiếu thông tin.'),
        38: ex(38, 'NO', 'de Waal nhấn mạnh cần trao quyền con người cho động vật bậc cao',
               '“‘The concept of rights applies only to those capable of carrying responsibilities within our society.’ He believes the emphasis should be on the obligations humans have towards other animals…”',
               'De Waal nhấn mạnh nghĩa vụ của con người đối với động vật, không phải việc trao quyền cho chúng → trái với câu hỏi.'),
        39: ex(39, 'NOT GIVEN', 'nếu GAP được áp dụng ngoài tự nhiên, tỷ lệ sống sót của vượn lớn sẽ tăng',
               '“…would lead to a decreased demand for animals being kidnapped from the wild and then exported to zoos…”',
               'Bài chỉ nói nhu cầu bắt vượn sẽ giảm, không nói tỷ lệ sống sót tăng → thiếu thông tin.',
               'Đừng tự suy ra “ít bị bắt → sống sót nhiều hơn”; YES/NO/NG chỉ dựa trên điều tác giả nói.'),
        40: ex(40, 'YES', 'nếu người phương Tây biết quan tâm nhu cầu của vượn, sẽ ít vượn bị bắt để bán',
               '“…an increased regard for the well-being of apes among people in western countries would lead to a decreased demand for animals being kidnapped from the wild and then exported to zoos, wildlife parks or private collectors.”',
               'increased regard for the well-being = learned to consider their needs; decreased demand = fewer apes captured for sale. Khớp hoàn toàn.'),
    }
    key = keys_with(ans, E)
    return passage('rights-for-apes', 8, 'Tier S+', 'Rights for Apes', standfirst, body, [], [g1, g2, g3], key,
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
    E = {
        27: ex(27, 'NO', 'các tác phẩm được chọn phản ánh cách hiểu hẹp về tranh phong cảnh',
               '“It is hardly surprising, then, that this results in a flexible, wide-ranging notion of landscape.”',
               'Tác giả nói khái niệm phong cảnh trong triển lãm là “flexible, wide-ranging” (linh hoạt, rộng), trái với “narrow interpretation”.'),
        28: ex(28, 'NOT GIVEN', 'Học viện bác bỏ đề xuất của phía Úc về chủ đề triển lãm',
               '“…British artistic values have directed this exhibition, rather than allowing Australia the freedom to demonstrate its maturity.”',
               'Bài chỉ nói giá trị nghệ thuật Anh chi phối triển lãm; không nơi nào nói Úc đã đưa đề xuất rồi bị từ chối → thiếu thông tin.',
               'Đừng suy diễn “Anh chi phối” = “bác bỏ đề xuất của Úc”.'),
        29: ex(29, 'YES', 'quan hệ thuộc địa khiến tranh phong cảnh Úc thời đầu theo truyền thống Anh',
               '“Because of colonial ties, it was inevitable during Australian art’s formative years that it would reflect Britain’s devotion to the beloved landscape…”',
               'colonial ties = colonial relationship; formative years = early; reflect Britain’s devotion to landscape = follow English landscape tradition.'),
        30: ex(30, 'YES', 'triển lãm phản ánh việc nghệ thuật Úc phát triển nét riêng',
               '“‘What I wanted to show was how Australian art develops a real distinctiveness, associated with the landscape and the light.’”',
               'real distinctiveness = particular qualities; người tổ chức muốn cho thấy điều đó nên triển lãm phản ánh nó.'),
        31: ex(31, 'NO', 'nghệ sĩ Úc đương đại nhìn chung đã từ bỏ truyền thống phong cảnh Anh',
               '“British landscape painting is still relevant to a current generation of Australian practitioners, however indirectly.”',
               'Tranh phong cảnh Anh vẫn còn liên quan với thế hệ hiện nay (dù gián tiếp) → trái với “rejected”.'),
        32: ex(32, 'C', 'ý chính của đoạn 2',
               '“There is a suggestion that British artistic values have directed this exhibition, rather than allowing Australia the freedom to demonstrate its maturity.”',
               'Đoạn 2 xoay quanh ý Anh đang định hướng triển lãm bằng giá trị nghệ thuật của mình = Britain is still imposing its principles.',
               'A chỉ là ý của đoạn trước; B, D không được nói.'),
        33: ex(33, 'B', 'điều khiến Mendelssohn ngạc nhiên',
               '“What Mendelssohn found surprising about the exhibition was that the underlying rules for the selection of works seemed to have been so conservative.”',
               'underlying rules for the selection = guidelines for the choice of work; conservative = very traditional.'),
        34: ex(34, 'A', 'vì sao tác phẩm của Gladwell được đưa vào triển lãm',
               '“…coloured by Gladwell’s own individualism. ‘…I was thinking about this tradition of Romantic landscape, but I wanted to make it personal.’”',
               'Ông tiếp nối truyền thống phong cảnh nhưng làm nó mang tính cá nhân = subjective approach.',
               'B, C, D chỉ là chi tiết của tác phẩm (trượt ván, bão, Bondi), không phải lý do được đưa vào.'),
        35: ex(35, 'C', 'vì sao Soriano đưa nghệ thuật Aboriginal vào triển lãm',
               '“…I felt it was most accurate to be seen as part of Australian art history, rather than a separate exhibition of its own.”',
               'Bà muốn nó là một phần của lịch sử nghệ thuật Úc chứ không tách riêng = part of the tradition, not independent of it.'),
        36: ex(36, 'A', 'khi nhắc Trung Quốc, Mendelssohn muốn nói gì?',
               '“…London is increasingly less important to today’s generation of artists … ‘Now they want to go everywhere.’”',
               'Xưa nghệ sĩ muốn đến London, rồi New York, nay muốn đi mọi nơi → London ít quan trọng hơn trước.',
               'D sai vì New York chỉ là điểm đến của một thế hệ trước.'),
        37: ex(37, 'F', 'In spite of its conservatism, the exhibition …',
               '“…while Mendelssohn’s concern over the exhibition’s conventional selection is valid, the Academy is nevertheless embracing the peculiarities of Australian art…”',
               'conservatism = conventional selection; “nevertheless embracing the peculiarities” = accepts the unique qualities of Australian art.'),
        38: ex(38, 'E', 'Nghệ thuật Úc đầu đến giữa thế kỷ 19 …',
               '“Certainly the influence of English, French or German art is much more evident in the early periods, in the early 1800s to mid-1800s…”',
               'influence of English, French or German art = a strong European flavour.'),
        39: ex(39, 'A', 'Tác phẩm hiện đại của Gladwell …',
               '“…Storm Sequence (2000)… I was interested in Turner and the idea of atmosphere affecting vision…”',
               'Ý tưởng “atmosphere affecting vision” = phản ánh bầu không khí do môi trường tự nhiên tạo ra.'),
        40: ex(40, 'C', 'Việc đưa nghệ thuật Aboriginal vào triển lãm …',
               '“‘…landscape was seen as being the right theme was because Australian art started in and on the landscape.’”',
               'Nghệ thuật Úc bắt đầu từ và trên vùng đất, nên tác phẩm Aboriginal được đặt nổi bật vì là “first” = hiểu tầm quan trọng lịch sử của vùng đất.'),
    }
    key = {str(27 + i): key_of(a, E.get(27 + i)) for i, a in enumerate(ans)}
    return passage('200-years-of-australian-landscapes-at-the-royal-academy-in-london', 4, 'Tier S+', title, standfirst, body, [],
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
    return passage('the-origin-of-language', 6, 'Tier S+', 'The origin of language', None, body, foot,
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
    E = {
        27: ex(27, 'C', 'mục đích của đoạn đầu',
               '“Do any of these newly developed spaces indicate a fundamental shift in the ways we engage with art at the beginning of the twenty-first century?”',
               'Đoạn mở đầu đặt câu hỏi liệu thiết kế không gian mới có làm thay đổi cách ta tiếp cận nghệ thuật → xem xét ảnh hưởng của thiết kế phòng trưng bày đến việc thưởng thức nghệ thuật.'),
        28: ex(28, 'B', 'mặt tiền bảo tàng NGV ban đầu gợi cảm giác gì?',
               '“…the huge expanse of the exterior’s windowless wall and the surrounding moat, which creates a rather unwelcoming expression of the museum as a temple of culture set apart from the everyday world.”',
               'Bức tường không cửa sổ và hào nước tạo cảm giác bảo tàng là “đền thờ văn hóa” tách khỏi đời thường → tòa nhà khiến nghệ thuật có vẻ xa vời.'),
        29: ex(29, 'C', 'khu vực lối vào làm gì với việc xem tranh?',
               '“We are greeted by a hugely expanded cloakroom screening off our vision to the right, followed by a large visitor information office … the cafe … the NGV shop set alongside the exit.”',
               'Phòng gửi đồ, quầy thông tin, quán cà phê, cửa hàng… choán lối vào, khách phải qua hết mới được xem triển lãm → nghệ thuật bị khu vực lối vào che khuất.'),
        30: ex(30, 'B', 'vì sao NGV tổ chức triển lãm “bom tấn” quốc tế?',
               '“Entrance to the NGV permanent collection is now free, so the NGV needs something to keep the paying public coming back. The answer lies in the international ‘blockbuster’ exhibition.”',
               'Bộ sưu tập thường trực miễn phí nên NGV cần thứ gì đó để thu hút khách trả tiền quay lại → lý do tài chính.'),
        31: ex(31, 'NO', 'Grounds không nhận ra vai trò của chức năng doanh nghiệp và biểu diễn',
               '“…an unprecedented emphasis on the ancillary roles of corporate functions and public performances.”',
               'Thiết kế của Grounds nhấn mạnh chưa từng có các vai trò phụ này, tức ông có nhận ra → trái với câu hỏi.'),
        32: ex(32, 'NO', 'Bellini thiết kế đi ngược xu hướng bảo tàng toàn cầu',
               '“…reflects what the new, improved, twenty-first-century global museum feels it should be emphasising.”',
               'Thiết kế của Bellini phản ánh đúng điều bảo tàng toàn cầu mới cho là nên nhấn mạnh, tức theo xu hướng → trái với câu hỏi.'),
        33: ex(33, 'NOT GIVEN', 'các dự án sau này của Bellini',
               '(không có)',
               'Bài không nói gì về các dự án sau của Bellini → thiếu thông tin.'),
        34: ex(34, 'NOT GIVEN', 'NGV theo dõi số lượng khách lần đầu đến',
               '(chỉ có “new avenues for engagement” cho khách lần đầu)',
               'Bài chỉ nói không gian mới mở ra cách tiếp cận cho khách lần đầu; không nói NGV có theo dõi số lượng của họ hay không → thiếu thông tin.'),
        35: ex(35, 'YES', 'quá nhiều đổi mới có thể gây hại cho bảo tàng',
               '“…the effect of too much innovation in museums can be disastrous.”',
               'Tác giả nói thẳng ý này bằng chính từ “disastrous”.'),
        36: ex(36, 'F', 'nếu bảo tàng có một không gian lớn, …',
               '“…as museums have come to place increasing emphasis on corporate sponsorship and on the need to generate additional funds via room hire.”',
               'Nối với ending F: sự bảo trợ của doanh nghiệp và cho thuê phòng để kiếm thêm tiền.'),
        37: ex(37, 'E', 'nếu trẻ em được tự do đi lại trong phòng trưng bày, …',
               '“…the Great Hall has for forty years provided an area for children to roam at large… As an unintimidating introduction to the lifelong rigours of visiting art museums, its impact on attendance cannot be overestimated.”',
               'Không gian cho trẻ em chạy nhảy là nơi làm quen nhẹ nhàng với bảo tàng, ảnh hưởng đến lượng khách không thể đánh giá thấp.'),
        38: ex(38, 'C', 'nếu quá nhấn mạnh vào chính tòa nhà bảo tàng, …',
               '“At its most extreme, this results in the construction of new buildings that supplant the artworks inside them to become the major attractions themselves.”',
               'Tòa nhà mới thế chỗ tác phẩm, tự trở thành điểm thu hút chính.'),
        39: ex(39, 'A', 'nếu quá phụ thuộc vào triển lãm bom tấn, …',
               '“…the prevalence of these ‘rental blockbusters’ cannot but help introduce a certain ‘off-the-rack’ feeling to the institution’s exhibition programme.”',
               'Triển lãm thuê sẵn khiến chương trình có cảm giác “off-the-rack” (làm sẵn, thiếu cá tính riêng).'),
        40: ex(40, 'D', 'nếu NGV muốn tiếp tục thành công, …',
               '“…needs to be able to juggle numerous, often conflicting priorities: advance scholarship vs access; introduce audiences to new areas vs luring them with instant brand recognition.”',
               'juggle conflicting priorities = phải cân bằng nhiều ưu tiên mâu thuẫn, đúng với ending D.'),
    }
    key = {str(27 + i): key_of(a, E.get(27 + i)) for i, a in enumerate(ans)}
    return passage('rebranding-art-museums', 3, 'Tier S+', title, standfirst, body, [], [mcq, ynng, end], key,
                   source='Vol 7 Test 9 · Reading Passage 3')


# --------------------------------------------------------------------------- explanations helper (Vietnamese)
def ex(n, ans, q, ev, why, trap=None):
    out = [P(R(f'✅ Câu {n} → {ans}', b=True), R(' '), R(f'({q})', i=True)),
           P(R('Dẫn chứng:', b=True), R(' ' + ev)),
           P(R('Giải thích:', b=True), R(' ' + why))]
    if trap:
        out.append(P(R('Bẫy:', b=True), R(' ' + trap)))
    return out


def keys_with(ans, expl):
    return {str(n): key_of(a, expl.get(n)) for n, a in ans.items()}


MCQ_INTRO = [P(R('Choose the correct letter, '), R('A, B, C', b=True), R(' or '), R('D', b=True), R('.'))]
YNNG_INTRO = [P(R('Do the following statements agree with the claims of the writer?')),
              P(R('YES', b=True), R('\tif the statement agrees with the claims of the writer')),
              P(R('NO', b=True), R('\tif the statement contradicts the claims of the writer')),
              P(R('NOT GIVEN', b=True), R('\tif it is impossible to say what the writer thinks about this'))]


def mcq_items(first, rows):
    return [{'n': first + i, 'stem': [R(s)], 'options': [{'key': 'ABCD'[k], 'runs': [R(o)]} for k, o in enumerate(opts)]}
            for i, (s, opts) in enumerate(rows)]


# --------------------------------------------------------------------------- Robert Louis Stevenson (Vol 7 Test 11 P3, realieltsexams)
def stevenson():
    paras = [
        ('A', '''It is more than 100 years since the death of the Scottish writer Robert Louis Stevenson on the South Pacific Island of Samoa, and it seems that time has not been kind to Stevenson’s memory. Immediately after his death, his family and friends set to work to fashion the legend of Robert Louis Stevenson or RLS, as he became known—one of the few writers familiar from his initials alone. Subsequent works of biography then turned him into a writer of almost religious importance. One example was literary critic Balfour, who in 1901 portrayed Stevenson’s family as ministering angels to the dying genius during his final illness. Similarly, the biographer Crouch absurdly overstated Stevenson’s significance by placing him in the same company as those most revered names in English literature: Shakespeare and Keats. The reaction to this nonsense was a number of highly critical assessments of Stevenson’s legacy in the 1920s.'''),
        ('B', '''Normally, the critical pendulum can be relied on to swing back again, but there are several aspects of Stevenson’s work that have, until recently, acted against a more balanced appraisal. First is the allegation that Stevenson was a mere master of linguistic fireworks, who lacked moral depth. Some critics accused him of being a literary charlatan, of juggling words very prettily to strike effects which overawed an ignorant public, and served to distract from the inadequacy of his ideas.'''),
        ('C', '''Then there has long been a prejudice against the adventure story as the proper medium for deep moral seriousness, a prejudice which is still extremely influential today. It seems that we can accept that an adventure film can successfully express profound moral truths, but we reject the same idea for a book. The absurdity of this becomes apparent when we think of writers like Joseph Conrad and Graham Greene, but it is no use pretending that this bias against adventure stories is not part of our high culture. A further problem is that Stevenson has often not found favour in the land of his birth because his conservatism so often collides with the strong radical tradition in Scotland. His many escapist stories and preference for living abroad have led to accusations that he camouflaged Scotland’s health problems. Lastly the high adventure of Stevenson’s own lifestyle has sometimes obscured his output. His globe-trotting, and above all the final phase of his life in Samoa, tended to make his own life a greater story than any he could devise. This was precisely what his friends feared would happen towards the end of his short life: his art might be overwhelmed by the drama of life in Samoa.'''),
        ('D', '''One consequence of this has been that Stevenson’s influence on other writers has too often been neglected. The writer and poet Oscar Wilde was deeply influenced by Stevenson, even though he declared that Stevenson would have produced better work if he had lived in London rather than Samoa. Stevenson tends to stick in the throat even of those writers who would like to spit him out, such as Shaw, who claimed to have learned from him that the romantic hero is always mocked by reality. Likewise, the writer Galsworthy, who began as a determined critic, later changed his mind and said that the superiority of Stevenson over the novelist Hardy was that Stevenson was all life and Hardy all death. The influence on the novelist Chesterton would also repay detailed study, for it was through him that Stevenson has managed to cross the ages, emerging as an influence on the modernist movement and our own contemporary Latin American school of ‘magical realism’.'''),
        ('E', '''When making an assessment of his life and work one question must inevitably be asked: was Robert Louis Stevenson Scotland’s greatest writer of English prose? For most commentators this honour falls to Sir Walter Scott, author of Ivanhoe among many other classic novels and it is true that in terms of craftsmanship, precision and the ability to minutely regulate language to create the desired effect, Scott takes the prize. However, this is not the same thing at all as inherent talent: by way of comparison one may take the example of the two great Russian composers Shostakovich and Prokofiev, of whom the former had learned more precise skills of execution but the latter’s intrinsic genius was greater, and so it seems to be with Scott and Stevenson. Admittedly, Scott’s detailed style does permit his stories to explore levels of tragedy that are beyond Stevenson’s reach, but in this regard they have the musty smell of the museum, somehow artificial and removed from modern day reality. On the other hand, Stevenson’s skill with plotting and narrative give his books a timeless quality, so that they still live today. And Stevenson was also the shrewder judge of behaviour and psychology. For example, his compelling descriptions of a man with a split personality in The Strange Case of Dr. Jekyll and Mr. Hyde have proved so accessible and accurate that the expression ‘Jekyll and Hyde’ has entered common English usage. Even if we do not see a revival of critical interest in this great Scottish writer, it is to be hoped that readers go back to Robert Louis Stevenson’s magnificent stories and reassess this neglected genius.'''),
    ]
    body = [{'letter': l, 'runs': [R(clean(t))]} for l, t in paras]
    mcq = mcq_group(27, 31, MCQ_INTRO, mcq_items(27, [
        ('In the opinion of the writer, the biographers Balfour and Crouch',
         ['understated the role played by Stevenson’s family', 'misunderstood Stevenson’s religious beliefs',
          'overestimated other writers’ influence on Stevenson', 'elevated Stevenson above his true status as a writer']),
        ('What point does the writer make about Stevenson in the second paragraph?',
         ['The public judged him more fairly than the critics.', 'Recent criticism of him has been justified.',
          'Critics argued that his style covered up his faults.', 'The ethical nature of his stories was often criticized.']),
        ('According to the writer, the adventure story',
         ['is more appropriate for books than films.', 'can be used by writers to tell moral stories.',
          'is more fashionable today than in the past.', 'has been used by other writers but not Stevenson.']),
        ('What point does the writer make about Stevenson and Scotland?',
         ['His ideas contrasted with those of many Scots.', 'He demonstrated great sympathy for Scotland’s problems.',
          'He was not considered a true Scot as he was not born there.', 'His unflattering stories about Scotland angered many Scots.']),
        ('According to the writer, Stevenson’s own lifestyle',
         ['was envied by his friends.', 'was responsible for his early death.',
          'attracted more attention than his books.', 'did not prepare him for living in Samoa.'])]))
    ynng = ynng_group(32, 35, YNNG_INTRO, [
        'Although Oscar Wilde admired Stevenson’s work, he believed Stevenson could have written something better.',
        'Stevenson encouraged Oscar Wilde to start writing.',
        'Galsworthy had greater respect for Hardy than Stevenson.',
        'More research is needed regarding Stevenson’s influence on Chesterton.'])
    words = ['natural ability', 'critical acclaim', 'humour', 'romance', 'colourful language', 'technical control',
             'story telling', 'depth', 'human nature']
    gaps = ['Opinions differ as to whether Robert Louis Stevenson or Sir Walter Scott should be considered Scotland’s best writer. Scott had greater ', 36,
            ' but Stevenson had more ', 37, ', and the same distinction can be made between the two composers Shostakovich and Prokofiev. It is true that Scott’s books showed more ', 38,
            ' when it came to tragedy, though in an old-fashioned way, while Stevenson’s books are still popular because of his ', 39,
            '. And Stevenson’s understanding of ', 40, ' has resulted in the widespread use of an expression from one of his books.']
    runs = [{'gap': x} if isinstance(x, int) else R(x) for x in gaps]
    bank = {'type': 'bank', 'title': 'Questions 36–40', 'numbers': list(range(36, 41)),
            'intro': [P(R('Complete the summary using the list of words, '), R('A-I', b=True), R(', below.'))],
            'content': [P(R('Robert Louis Stevenson and Sir Walter Scott', b=True)), {'type': 'p', 'runs': runs}],
            'options': {'title': None, 'list': [{'key': k, 'runs': [R(v)]} for k, v in zip('ABCDEFGHI', words)]}}
    ans = {27: 'D', 28: 'C', 29: 'B', 30: 'A', 31: 'C', 32: 'YES', 33: 'NOT GIVEN', 34: 'NO', 35: 'YES',
           36: 'F', 37: 'A', 38: 'H', 39: 'G', 40: 'I'}
    E = {
        27: ex(27, 'D', 'Balfour và Crouch, theo tác giả', '“Subsequent works of biography then turned him into a writer of almost religious importance … Crouch absurdly overstated Stevenson’s significance by placing him in the same company as … Shakespeare and Keats.”',
               'Hai nhà viết tiểu sử đã nâng Stevenson lên một tầm vóc “gần như tôn giáo” và đặt ông ngang Shakespeare, Keats. Tác giả gọi đó là “absurdly overstated” và “nonsense” → “elevated Stevenson above his true status”.',
               'A: gia đình chỉ xuất hiện trong ví dụ của Balfour (họ được tả như thiên thần), không phải ý “đánh giá thấp vai trò của gia đình”. B, C không được nhắc.'),
        28: ex(28, 'C', 'điểm tác giả nêu ở đoạn B', '“…a mere master of linguistic fireworks … juggling words very prettily to strike effects which overawed an ignorant public, and served to distract from the inadequacy of his ideas.”',
               'Các nhà phê bình cho rằng văn phong hoa mỹ của Stevenson chỉ để che đi sự nghèo nàn về ý tưởng = “his style covered up his faults”.',
               'D nghe giống “lacked moral depth” nhưng phê bình ở đây là ông thiếu chiều sâu, không phải “bản chất đạo đức của truyện” bị chỉ trích; A (công chúng) và B (phê bình gần đây là chính đáng) sai hoặc ngược ý tác giả.'),
        29: ex(29, 'B', 'truyện phiêu lưu, theo tác giả', '“…a prejudice against the adventure story as the proper medium for deep moral seriousness … The absurdity of this becomes apparent when we think of writers like Joseph Conrad and Graham Greene.”',
               'Tác giả cho định kiến đó là vô lý, vì Conrad và Greene đã dùng truyện phiêu lưu để nói về đạo đức → thể loại này có thể được dùng để kể chuyện mang tính đạo đức.',
               'A đảo ngược ý (phim được chấp nhận, sách thì không – tác giả phản đối chứ không khẳng định sách hợp hơn); D sai vì Stevenson cũng là tác giả truyện phiêu lưu.'),
        30: ex(30, 'A', 'Stevenson và Scotland', '“…his conservatism so often collides with the strong radical tradition in Scotland.”',
               '“collides with the strong radical tradition” = quan điểm của ông đối lập với quan điểm của nhiều người Scotland.',
               'B ngược với ý “camouflaged Scotland’s health problems” (che giấu vấn đề của Scotland); C và D không được nói tới (ông sinh ra ở Scotland; truyện của ông là “escapist”, không phải “unflattering”).'),
        31: ex(31, 'C', 'lối sống của Stevenson', '“…the high adventure of Stevenson’s own lifestyle has sometimes obscured his output … tended to make his own life a greater story than any he could devise.”',
               'Cuộc đời phiêu lưu của ông “greater story” hơn mọi truyện ông viết, nên thu hút sự chú ý hơn các tác phẩm.',
               'B, D không có thông tin; A: chính bạn bè lo ngại, không phải ghen tị.'),
        32: ex(32, 'YES', 'Wilde ngưỡng mộ nhưng cho rằng Stevenson có thể viết hay hơn', '“Oscar Wilde was deeply influenced by Stevenson, even though he declared that Stevenson would have produced better work if he had lived in London rather than Samoa.”',
               '“deeply influenced” ≈ admired; “would have produced better work” ≈ could have written something better. Câu hỏi khớp với nhận định của tác giả.'),
        33: ex(33, 'NOT GIVEN', 'Stevenson khuyến khích Wilde bắt đầu viết', 'Đoạn D chỉ nói Wilde chịu ảnh hưởng sâu sắc từ Stevenson.',
               'Không có thông tin nào về việc Stevenson khuyến khích hay giúp Wilde bắt đầu viết.',
               'Đừng suy ra “ảnh hưởng” = “khuyến khích”.'),
        34: ex(34, 'NO', 'Galsworthy tôn trọng Hardy hơn Stevenson', '“…Galsworthy … said that the superiority of Stevenson over the novelist Hardy was that Stevenson was all life and Hardy all death.”',
               'Galsworthy cho Stevenson hơn Hardy → câu hỏi nói ngược lại nên là NO.'),
        35: ex(35, 'YES', 'cần nghiên cứu thêm về ảnh hưởng của Stevenson lên Chesterton', '“The influence on the novelist Chesterton would also repay detailed study.”',
               '“would repay detailed study” = đáng được nghiên cứu chi tiết hơn ≈ “more research is needed”.'),
        36: ex(36, 'F', 'Scott có … lớn hơn', '“…in terms of craftsmanship, precision and the ability to minutely regulate language to create the desired effect, Scott takes the prize.”',
               'craftsmanship, precision, minutely regulate language = technical control.', 'A (natural ability) là thứ Stevenson có hơn, không phải Scott.'),
        37: ex(37, 'A', 'Stevenson có nhiều … hơn', '“…this is not the same thing at all as inherent talent … the latter’s intrinsic genius was greater, and so it seems to be with Scott and Stevenson.”',
               'inherent talent / intrinsic genius = natural ability.'),
        38: ex(38, 'H', 'Scott thể hiện nhiều … hơn khi viết bi kịch', '“Scott’s detailed style does permit his stories to explore levels of tragedy that are beyond Stevenson’s reach.”',
               'explore levels of tragedy beyond Stevenson’s reach = có chiều sâu hơn (depth) khi viết về bi kịch.', 'B (critical acclaim) không được nói tới.'),
        39: ex(39, 'G', 'sách của Stevenson vẫn được yêu thích nhờ …', '“Stevenson’s skill with plotting and narrative give his books a timeless quality, so that they still live today.”',
               'skill with plotting and narrative = story telling.'),
        40: ex(40, 'I', 'hiểu biết của Stevenson về … dẫn tới một cách nói phổ biến', '“Stevenson was also the shrewder judge of behaviour and psychology … the expression ‘Jekyll and Hyde’ has entered common English usage.”',
               'behaviour and psychology = human nature.'),
    }
    return passage('robert-louis-stevenson', 1, 'Tier S+', 'Robert Louis Stevenson',
                   'The writer of some of the best-known stories in the English language, including Treasure Island and The Strange Case of Dr. Jekyll and Mr. Hyde',
                   body, [], [mcq, ynng, bank], keys_with(ans, E), source='Vol 7 Test 11 · Reading Passage 3')


# --------------------------------------------------------------------------- Children's literature studies today (ieltssongngu.com)
def children():
    txt = open(Path('D:/HarperSites/_scratch/focus2/child.txt'), encoding='utf8').read()
    a = txt.index('Who studies')
    b = txt.index('QUESTIONS 27')
    paras = [clean(p) for p in txt[a:b].split('\n\n') if clean(p)]
    paras = [p.replace('Firstly, unlike literature for adults. Children’s', 'Firstly, unlike literature for adults, children’s')
              .replace('of often located', 'is often located').replace('precess', 'process')
              .replace('is absent Non-players', 'is absent. Non-players').replace('Non-players must acknowledge', 'Non-players must acknowledge')
              .replace('teach- either','teach—either').replace('teaching. However,','teaching.” However,') for p in paras]
    assert len(paras) == 10, len(paras)
    body = [{'letter': None, 'runs': [R(p)]} for p in paras]
    g1 = mcq_group(27, 29, MCQ_INTRO, mcq_items(27, [
        ('Which of the following best summarises the writer’s argument in the second paragraph?',
         ['Children are portrayed as adults see them.', 'Children are unable to write their own stories.',
          'Adults fail to stimulate children’s imaginations.', 'Adult literature is too difficult for children.']),
        ('In the third paragraph, what does the writer say is the main interest of some people who study children’s literature?',
         ['the quality of the writing', 'the imaginative content of stories', 'the instructive nature of children’s books',
          'the way children are written about in stories']),
        ('The main point of the writer’s argument in the fifth paragraph is to',
         ['demonstrate that academics consider computer games to be a logical extension of children’s literature.',
          'explore the impact of computers on the boundaries of children’s literature.',
          'illustrate that literature and computer games have different origins.',
          'prove that children are using computers more than they are reading literature.'])]))
    g2 = ynng_group(30, 34, [P(R('Do the following statements agree with the views of the writer?')),
                             P(R('YES', b=True), R('\tif the statement agrees with the views of the writer')),
                             P(R('NO', b=True), R('\tif the statement contradicts the views of the writer')),
                             P(R('NOT GIVEN', b=True), R('\tif it is impossible to say what the writer thinks about this'))], [
        'Children tend to make a clear distinction between print literature and electronic media.',
        'The study of children’s literature at higher education institutions is restricted to one subject area.',
        'Exploring children’s perceptions of reading will assist parents to choose suitable books for children.',
        'Adults may appreciate the appeal of illustrated stories better, if they have more information on how children read.',
        'Children should be asked what features they would like digital games to include.'])
    endings = [('A', 'accepting that literature exists in a variety of forms today'), ('B', 'verbalising the words in their heads'),
               ('C', 'discovering the reading techniques used by others'), ('D', 'the style of written stories changing over time'),
               ('E', 'the lack of some specific abilities'), ('F', 'a deeper knowledge of the intricacies of reading'),
               ('G', 'children teaching adults to play computer games'), ('H', 'creating a variety of images in their minds')]
    g3 = match_group(35, 39, [P(R('Complete each sentence with the correct ending, '), R('A-H', b=True), R(', below.'))], 'List of endings', endings, [
        'Young people’s accounts of how they read lead to', 'The risk of solipsism is reduced by',
        'Strong visualisers judge books on the basis that they are', 'Children’s insights are important in',
        'When adults read a book more easily than they play a digital game it simply suggests'])
    g4 = mcq_group(40, 40, MCQ_INTRO, mcq_items(40, [
        ('What was the writer’s main purpose in writing this article?',
         ['to evaluate how the process of reading fits into children’s literature studies',
          'to discuss the impact of the increasing commercial influence on children’s literature studies',
          'to review the challenges in the field of children’s literature studies and suggest how to proceed',
          'to provide arguments in favor of including computerized forms of media in children’s literature studies'])]))
    g4['title'] = 'Question 40'
    ans = {27: 'A', 28: 'C', 29: 'B', 30: 'NO', 31: 'NO', 32: 'NOT GIVEN', 33: 'YES', 34: 'NOT GIVEN',
           35: 'F', 36: 'C', 37: 'H', 38: 'A', 39: 'E', 40: 'C'}
    E = {
        27: ex(27, 'A', 'ý chính của đoạn 2', '“Adults write for children, and thus adult perceptions of what children are and of what they could and should be become woven into the literature.”',
               'Vì người lớn viết cho trẻ em, cách người lớn nhìn nhận trẻ em được “dệt” vào tác phẩm = trẻ em được miêu tả theo cách người lớn thấy.',
               'B chỉ là hệ quả chứ không phải ý chính (và bài không nói trẻ “không thể” viết); C, D không được nhắc.'),
        28: ex(28, 'C', 'mối quan tâm chính của một số người nghiên cứu (đoạn 3)', '“…less interested in literary values than in the kinds of lessons it can teach … much material for children is still didactic.”',
               'lessons it can teach / didactic = tính giáo dục, hướng dẫn (instructive).', 'A, B bị phủ định bởi “less interested in literary values”.'),
        29: ex(29, 'B', 'mục đích đoạn 5', '“…new media compete with print media … Does the term literature exclusively imply a verbal text? … Could a literary computer game ever be considered a work of literature?”',
               'Cả đoạn đặt câu hỏi: máy tính/game có làm ranh giới của “văn học thiếu nhi” thay đổi không → explore the impact of computers on the boundaries.',
               'A: tác giả chỉ đặt câu hỏi, không khẳng định học giả coi game là phần mở rộng; C, D không được đề cập.'),
        30: ex(30, 'NO', 'trẻ em phân biệt rõ sách in và phương tiện điện tử', '“…children themselves undoubtedly perceive their print literature as part of a broader continuum.”',
               'Trẻ coi sách in là một phần của một “continuum” rộng hơn, tức là không tách bạch rõ ràng → câu hỏi trái với quan điểm của tác giả.',
               'Lưu ý: một số nguồn đáp án ghi NOT GIVEN cho câu này; theo lập luận trên, “undoubtedly … continuum” là quan điểm rõ ràng của tác giả nên đáp án hợp lý hơn là NO.'),
        31: ex(31, 'NO', 'chỉ giới hạn trong một ngành', '“…at least three disciplinary frameworks (English, education, and librarianship) fragment the focus of scholarly study.”',
               'Có ít nhất ba ngành khác nhau → không “restricted to one subject area”.'),
        32: ex(32, 'NOT GIVEN', 'giúp phụ huynh chọn sách phù hợp', 'Tác giả chỉ nói việc tìm hiểu cảm nhận của trẻ giúp cải thiện cách dạy và hiểu vì sao sách tranh hấp dẫn.',
               'Không có thông tin nào về việc giúp phụ huynh chọn sách.'),
        33: ex(33, 'YES', 'người lớn hiểu sức hấp dẫn của sách tranh hơn', '“…when children’s responses to literature are accessed and interpreted, they frequently lead to an understanding of how picture books appeal to children.”',
               'Hiểu cách trẻ đọc/phản hồi → hiểu vì sao sách tranh hấp dẫn trẻ ≈ người lớn đánh giá đúng hơn sức hấp dẫn của sách minh họa.'),
        34: ex(34, 'NOT GIVEN', 'nên hỏi trẻ muốn game có tính năng gì', 'Tác giả chỉ gợi ý hỏi “why the game appeals to the player”.',
               'Hỏi vì sao game hấp dẫn khác với hỏi trẻ muốn game có tính năng gì; ý sau không được đề cập.'),
        35: ex(35, 'F', 'lời kể của người trẻ dẫn tới…', '“Young people’s accounts of what and how they read also enable a more sophisticated description of many of the complex processes involved in reading.”',
               'a more sophisticated description of complex processes = a deeper knowledge of the intricacies of reading.'),
        36: ex(36, 'C', 'rủi ro solipsism được giảm bằng…', '“Asking other readers how they read, however, reduces that risk.”',
               'Hỏi người khác cách họ đọc = khám phá kỹ thuật đọc của người khác.'),
        37: ex(37, 'H', 'người “visualiser” mạnh đánh giá sách dựa trên…', '“…I may judge books by their capacity to evoke a vivid visual response.”',
               'evoke a vivid visual response = tạo ra nhiều hình ảnh trong đầu (creating a variety of images in their minds).', 'B nói về người “hearing” chữ trong đầu, là kiểu độc giả khác.'),
        38: ex(38, 'A', 'cái nhìn của trẻ quan trọng trong việc…', '“Children’s insights are even more important when it comes to understanding the significance of print literature as one aspect of literary culture.”',
               'Hiểu sách in chỉ là một khía cạnh của văn hóa văn học (cùng với game, v.v.) = chấp nhận văn học tồn tại dưới nhiều hình thức.'),
        39: ex(39, 'E', 'người lớn đọc sách dễ hơn chơi game chỉ cho thấy…', '“This does not indicate that a book is better, but that a particular set of skills is absent.”',
               'a particular set of skills is absent = the lack of some specific abilities.'),
        40: ex(40, 'C', 'mục đích chính của bài viết', 'Bài lần lượt nêu các khó khăn (người viết là người lớn, tính giáo dục, thương mại hóa, phương tiện mới, nhiều ngành) rồi đề xuất “ask the child readers for help”.',
               'Điều này khớp với “review the challenges … and suggest how to proceed”.', 'A chỉ là một phần nhỏ; B chỉ là một trong các khó khăn; D không phải mục đích.'),
    }
    return passage('childrens-literature-studies-today', 2, 'Tier S+', 'Children’s literature studies today', None, body, [],
                   [g1, g2, g3, g4], keys_with(ans, E), source='Recent actual test · Reading Passage 3')


# --------------------------------------------------------------------------- The New Zealand writer Margaret Mahy (ieltsreading.info, Q36-40 only)
def mahy():
    paras = [
        '''In a career spanning some fifty years, Margaret Mahy has come to occupy a unique place in New Zealand writing with innovative fiction and original characterisation. In our solidly realist tradition, the linguistic fireworks of Mahy’s children’s fiction and the explorations of human behaviour at the heart of her supernatural teenage fiction stand gloriously alone. Mahy’s clearest heir, I have always thought, is Elizabeth Knox—and maybe the true inheritance there is sheer singularity. Just as there is no one else like Knox in New Zealand writing, Mahy, too, has ventured into imaginative territory unknown to other local writers. So it was with great pleasure that I visited Mahy recently at her Governor’s Bay home to talk about her new book. As with all journalists, she is generous to a fault with her time and attention; and, as always—despite her careful consideration of questions and thoughtful answers—I’m reminded she isn’t truly comfortable making herself or her life the heart of any conversation.''',
        '''Certainly, any consideration of the style of Mahy’s novels and picture books throws up some irresistible theories. As a writer committed to supporting herself through her art, she has seldom had the time for formal research. Rather, it has been a matter of going out and finding inspiration from her immediate environment: the writing on the side of a bus; a spelling mistake in a note to herself, the similarity between a cat and a fur hat. But despite these sometimes mundane origins, the settings for her stories are delightfully varied, as these books celebrate the dramatic plot twists and unpredictability of adventures on the high seas or in Antarctica, and also in quite unassuming places like the library or even down the back of a chair at home.''',
        '''Mahy has a lifelong affection for characters who are agents of upheaval and disturbance. Her junior and picture books are peppered with pirates, robbers and lions, though they appear alongside librarians, mothers and children, working against comfortable stereotype. Her fictions often have at their heart a young adult burdened with special powers, such as the ability to cast spells in order to transform their world in supernatural and fantastical ways. Another common feature is that, while the conclusions of her tales are usually predictable, they leave the reader feeling absolutely complete, the moral questions resulting from our hero’s powers having been resolved.''',
        '''Many of these themes can be found in her new novel, The Magician of Hoad. The book was begun more than 15 years ago and envisioned as an ‘entire’ fantasy—one set in a fully imagined world with detailed history and complex tribal inter-relationships, a classical hero quest at its heart. The story ballooned at one point to 800 pages and has been through at least two substantial rewrites. Now half its original size, it is a fascinating read—an adventure, a romance, and a gold mine of Mahy literary preoccupations.''',
        '''The other splendid Mahy publication this year is a re-issue of Bubble Trouble in a newly illustrated edition. This tongue-twister tale first appeared in 1991, was included in 100 New Zealand Poems (1993) and has been recited by Mahy at countless private and public functions. Perhaps more than any other work, Bubble Trouble is the Mahy that New Zealand children and their parents know so well, the rollicking story of a clown who serves up a joyous torrent of word play and unexpected rhyme. Those connections are four or five deep now. I read The Lion in the Meadow in the School Journal in the late 1960s; my stepdaughter listened to The Boy Who Was Followed Home over and over in the 1970s; my own children sat very still mouthing The Great White Man-Eating Shark in the 80s and 90s; now in the 21st century, my grandchildren have heard Down the Dragon’s Tongue, A Summery Saturday Morning and Dashing Dog many times.''',
        '''Of course, readers are important to any working writer, but Mahy’s espousal of the act of reading goes beyond that: a book is not properly finished, she has often said, until it has been read, because a reader brings something important to the book. So, doubtless out of need to build a market—she’s not ignorant of her popularity—but also out of genuine care for that other dynamic part of the author-reader relationship, Mahy has, until recently, kept up a punishing schedule of public appearances.''',
        '''Private conversation with Mahy has always been a wild ride—marvellous, in the true sense of the word, the product of a hungry head and an infinite capacity to be astonished. She races away at one stage to consult an encyclopaedia for L.M. Montgomery’s date of death, and speculates about the ‘real’ Montgomery, creator of the ever-popular Anne of Green Gables. Although I’d come to talk about her new book, I couldn’t help but be captivated by her infectious curiosity.''',
        '''A few years ago, the writer David Hill told a funny story. Though his writing was, he often conceded, very different from Mahy’s, he had been affected by her peculiarly alert way of looking at the world, particularly the mad, slippery life of language. Once, Hill said, in a motel room, a sign on a door caught his eye: “This door is alarmed.” Mahy would like that, thought Hill. She would enjoy the comedy just below the surface of the formal warning; she would leap immediately to the possibilities for story and language play: “Yes, and this window is concerned, this light fitting is intimidated.” His story was a wonderful comment on Mahy’s vision.''',
    ]
    paras[1] = paras[1].replace('note to herself, the similarity', 'note to herself; the similarity') + ' ' + paras[2]   # the source prints one long second paragraph
    del paras[2]
    body = [{'letter': None, 'runs': [R(clean(p))]} for p in paras]
    g1 = ynng_group(27, 31, YNNG_INTRO, [
        'Mahy and Knox have sometimes criticised each other’s work.',
        'Mahy explores the traditional themes of New Zealand literature.',
        'Mahy’s children’s books have been more popular than her teenage books.',
        'Mahy is welcoming to interviewers.',
        'Mahy is at ease speaking about her experiences.'])
    words = ['disruptive and unpredictable', 'everyday', 'loveable', 'controversial', 'exotic and ordinary', 'isolated',
             'unconfident', 'unsurprising but satisfying', 'magical']
    gaps = ['Mahy’s determination to earn a living from writing has encouraged her to find the ideas for her work in ', 32,
            ' places. The stories themselves are set in locations that are ', 33,
            '. In terms of characterisation, almost all of her books feature unruly people, and very often an adolescent who possesses ', 34,
            ' abilities. Finally, the endings of the stories tend to be ', 35, '.']
    runs = [{'gap': x} if isinstance(x, int) else R(x) for x in gaps]
    g2 = {'type': 'bank', 'title': 'Questions 32–35', 'numbers': list(range(32, 36)),
          'intro': [P(R('Complete the summary using the list of words, '), R('A-I', b=True), R(', below.'))],
          'content': [P(R('Theories about Mahy’s style', b=True)), {'type': 'p', 'runs': runs}],
          'options': {'title': None, 'list': [{'key': k, 'runs': [R(v)]} for k, v in zip('ABCDEFGHI', words)]}}
    g3 = mcq_group(36, 40, MCQ_INTRO, mcq_items(36, [
        ('What does the writer say about The Magician of Hoad?',
         ['It is partly based on true history.', 'It was restructured in the writing process.',
          'It is quite different from conventional stories.', 'It does not reflect the usual themes of Mahy’s work.']),
        ('According to the writer, Bubble Trouble',
         ['was first illustrated in 1991.', 'is written in plain language.', 'is an old favourite for many families.',
          'has not been read aloud by Mahy before.']),
        ('The writer’s purpose in the fifth paragraph is to',
         ['show how Mahy’s style has changed through generations.', 'criticise Mahy’s children’s stories for being repetitive.',
          'describe how new media have changed entertainment.', 'illustrate Mahy’s popularity with generations of children.']),
        ('According to the sixth paragraph, which of the following is true?',
         ['Readers sometimes do not finish Mahy’s books.', 'Mahy actively encourages feedback from readers.',
          'Readers are necessary in order to complete a book.', 'Mahy does not realise how important she is to some readers.']),
        ('What is the writer doing in the final paragraph?',
         ['Illustrating Mahy’s view of the world.', 'Comparing Mahy with another writer.',
          'Correcting a misconception about Mahy.', 'Suggesting reasons for Mahy’s approach.'])]))
    ans = {27: 'NOT GIVEN', 28: 'NO', 29: 'NOT GIVEN', 30: 'YES', 31: 'NO', 32: 'B', 33: 'E', 34: 'I', 35: 'H',
           36: 'B', 37: 'C', 38: 'D', 39: 'C', 40: 'A'}
    E = {
        27: ex(27, 'NOT GIVEN', 'Mahy và Knox chỉ trích tác phẩm của nhau (đoạn 1)', '“Mahy’s clearest heir, I have always thought, is Elizabeth Knox—and maybe the true inheritance there is sheer singularity.”',
               'Bài chỉ nói Knox là “người thừa kế” rõ nhất của Mahy vì cả hai đều độc đáo; không hề nhắc đến việc họ chỉ trích nhau.',
               'Cả hai tên xuất hiện cùng nhau nên dễ chọn YES/NO, nhưng không có thông tin về chuyện chỉ trích.'),
        28: ex(28, 'NO', 'Mahy khai thác các chủ đề truyền thống của văn học New Zealand (đoạn 1)', '“In our solidly realist tradition, the linguistic fireworks of Mahy’s children’s fiction and the explorations of human behaviour at the heart of her supernatural teenage fiction stand gloriously alone.”',
               'Truyền thống New Zealand là hiện thực (“solidly realist”); tác phẩm của Mahy (giả tưởng, siêu nhiên, chơi chữ) đứng riêng, khác biệt → bà không khai thác chủ đề truyền thống → NO.'),
        29: ex(29, 'NOT GIVEN', 'sách thiếu nhi nổi tiếng hơn sách tuổi teen', 'Bài nhắc đến cả sách thiếu nhi lẫn sách tuổi teen của Mahy nhưng không so sánh mức độ nổi tiếng.',
               'Không có thông tin so sánh độ phổ biến giữa hai mảng sách này.',
               'Bubble Trouble được nói là “the Mahy that New Zealand children and their parents know so well” nhưng đó là so sánh với các tác phẩm khác, không phải với sách tuổi teen.'),
        30: ex(30, 'YES', 'Mahy chào đón người phỏng vấn (đoạn 1)', '“As with all journalists, she is generous to a fault with her time and attention…”',
               '“generous to a fault with her time and attention” = rất hào phóng thời gian và sự chú ý → chào đón người phỏng vấn.'),
        31: ex(31, 'NO', 'Mahy thấy thoải mái khi nói về trải nghiệm của mình (đoạn 1)', '“…I’m reminded she isn’t truly comfortable making herself or her life the heart of any conversation.”',
               'Bà không thực sự thoải mái khi biến bản thân và cuộc đời mình thành trung tâm câu chuyện → ngược với “at ease” → NO.'),
        32: ex(32, 'B', 'nguồn ý tưởng của Mahy (đoạn 2)', '“…it has been a matter of going out and finding inspiration from her immediate environment: the writing on the side of a bus; a spelling mistake in a note to herself…”',
               'Dòng chữ trên xe buýt, lỗi chính tả trong ghi chú… đều là những thứ thường ngày → “everyday” (B) đứng trước “places”.'),
        33: ex(33, 'E', 'bối cảnh các câu chuyện (đoạn 2)', '“…the settings for her stories are delightfully varied… adventures on the high seas or in Antarctica, and also in quite unassuming places like the library or even down the back of a chair at home.”',
               'Biển cả, Nam Cực (lạ) và thư viện, gầm ghế ở nhà (bình thường) → “exotic and ordinary” (E).'),
        34: ex(34, 'I', 'nhân vật thanh thiếu niên (đoạn 2)', '“Her fictions often have at their heart a young adult burdened with special powers, such as the ability to cast spells in order to transform their world in supernatural and fantastical ways.”',
               'Quyền năng đặc biệt, phép thuật, siêu nhiên và kỳ ảo → “magical” (I).'),
        35: ex(35, 'H', 'phần kết của truyện (đoạn 2)', '“…while the conclusions of her tales are usually predictable, they leave the reader feeling absolutely complete…”',
               'Kết thúc thường dễ đoán (unsurprising) nhưng khiến người đọc cảm thấy trọn vẹn (satisfying) → “unsurprising but satisfying” (H).'),
        36: ex(36, 'B', 'The Magician of Hoad (đoạn 3)', '“The story ballooned at one point to 800 pages and has been through at least two substantial rewrites. Now half its original size…”',
               'Sách phình ra 800 trang, được viết lại ít nhất hai lần rồi rút còn một nửa = được cấu trúc lại trong quá trình viết.',
               'C: ban đầu nó được hình dung là “entire fantasy” với “classical hero quest”, tức khá truyền thống; D: tác giả nói “Many of these themes can be found in her new novel”; A không có thông tin.'),
        37: ex(37, 'C', 'Bubble Trouble (đoạn 4)', '“Perhaps more than any other work, Bubble Trouble is the Mahy that New Zealand children and their parents know so well.”',
               'Trẻ em và cha mẹ đều biết rất rõ → một tác phẩm quen thuộc, được nhiều gia đình yêu thích lâu năm.',
               'A: xuất hiện lần đầu năm 1991, bản minh họa mới chỉ là tái bản; B: đây là “tongue-twister” đầy chơi chữ; D: Mahy đã đọc nó ở vô số sự kiện.'),
        38: ex(38, 'D', 'mục đích của đoạn 5', '“I read The Lion in the Meadow … in the late 1960s; my stepdaughter … in the 1970s; my own children … in the 80s and 90s; now … my grandchildren have heard…”',
               'Tác giả liệt kê các thế hệ trong gia đình mình đều đọc sách của Mahy → minh họa độ nổi tiếng của bà qua nhiều thế hệ trẻ em.',
               'A: phong cách không được nói là thay đổi; B: không có lời chê; C: không nhắc đến phương tiện truyền thông mới.'),
        39: ex(39, 'C', 'đoạn 6', '“…a book is not properly finished, she has often said, until it has been read, because a reader brings something important to the book.”',
               'Sách chỉ hoàn chỉnh khi có người đọc → độc giả cần thiết để hoàn thành một cuốn sách.',
               'B: bà duy trì lịch xuất hiện công chúng vì quan tâm đến độc giả, nhưng không nói “khuyến khích phản hồi”; D: ngược với ý “espousal of the act of reading”.'),
        40: ex(40, 'A', 'đoạn cuối', '“…he had been affected by her peculiarly alert way of looking at the world, particularly the mad, slippery life of language… His story was a wonderful comment on Mahy’s vision.”',
               'Câu chuyện của David Hill là minh họa cho “vision” (cách nhìn thế giới) của Mahy → illustrating Mahy’s view of the world.',
               'B: Hill chỉ thừa nhận phong cách khác Mahy, không phải so sánh hai nhà văn; C, D: không sửa quan niệm sai hay giải thích lý do cách tiếp cận của bà.'),
    }
    reading = [
        {'type': 'h', 'runs': [R('Đọc từng đoạn (tóm tắt tiếng Việt)', b=True)]},
        P(R('(1) ', b=True), R('Mahy giữ vị trí độc đáo trong văn học New Zealand; người thừa kế rõ nhất là Elizabeth Knox; bà hào phóng với phóng viên nhưng không thoải mái nói về bản thân. → Q27–Q31.')),
        P(R('(2) ', b=True), R('Phong cách của Mahy: tìm cảm hứng từ đời sống thường ngày, bối cảnh đa dạng, nhân vật gây xáo trộn, tuổi teen có sức mạnh đặc biệt, kết truyện dễ đoán nhưng trọn vẹn. → Q32–Q35.')),
        P(R('(3) ', b=True), R('Cuốn The Magician of Hoad: bắt đầu từ hơn 15 năm trước, từng dài 800 trang, viết lại nhiều lần. → Q36.')),
        P(R('(4) ', b=True), R('Bubble Trouble tái bản: câu chuyện chơi chữ quen thuộc với trẻ em và cha mẹ New Zealand. → Q37.')),
        P(R('(5) ', b=True), R('Nhiều thế hệ trong gia đình tác giả đều đọc sách của Mahy. → Q38.')),
        P(R('(6) ', b=True), R('Với Mahy, sách chỉ hoàn thành khi có người đọc, nên bà tham gia nhiều sự kiện công chúng. → Q39.')),
        P(R('(7) ', b=True), R('Trò chuyện với Mahy luôn thú vị, tràn đầy tò mò.')),
        P(R('(8) ', b=True), R('Câu chuyện của David Hill về tấm biển “This door is alarmed” minh họa cách nhìn ngôn ngữ độc đáo của Mahy. → Q40.')),
    ]
    return passage('the-new-zealand-writer-margaret-mahy', 7, 'Tier S+', 'The New Zealand writer Margaret Mahy', None, body, [],
                   [g1, g2, g3], keys_with(ans, E), reading=reading, source='Recent actual test · Reading Passage 3')


# --------------------------------------------------------------------------- Mobile technology and language (recentieltsreading.com; key + locations from its result page)
def mobile():
    paras = [
        '''Sherry Turkle, a psychologist who studies the links between people and gadgets, believes that the mobile equipment or tools we use today are leading to ‘the emergence of a new type of person’. In the distant, landline-dominated past, she says, people thought: ‘I have a feeling so I want to make a call.’ Young people today seem to be thinking instead: ‘I want to have a feeling, so I need to make a call.’ What she means is that there is something derivative and inauthentic about a lot of mobile communication. As a species, Ms Turkle thinks, we run the risk of letting the wireless mobile clouds that surround us steal part of our nature.''',
        '''Is that true? Certainly, tools have always played a big part in defining human nature. Homo habilis, ‘handy man’, is considered the first species in our genus, because he used primitive tools made from stone or bone. Homo erectus, ‘upright man’, got his name from his stature, but his crucial innovation was to tame fire for his use. And whether or not Homo sapiens, ‘wise man’, entirely lives up to his name, he has achieved astonishing breakthroughs in both hardware (e.g. the wheel) and software (e.g. language). If researchers in ivory towers now debate the arrival of Homo mobilis, their intentions are serious. It does seem to be the way we are going, and the biggest shift seems to involve language and, by implication, thought and feeling.''',
        '''That major linguistic change is afoot is clear to anybody who has been around young people almost anywhere in the world. Richard Ling, for instance, has studied a teenage fad in Norway that had kids substituting the letter ‘z’ for ‘s’ in Norwegian words, yielding spellings such as ‘koz’ or ‘klemz’, both meaning ‘hug’. This substitution defined, as Ling puts it, ‘middle-class teenagers who liked popular music’ – until a young band ridiculed the trend, thus killing it off. The teens immediately took to writing their text messages and e-mails in pidgin Swedish. Among this group of Norwegians, a Swedish word such as ‘kramar’ (again, hugs) became ‘krämmar’. Both the ‘z’ endings and the pidgin Swedish showed up only in electronic media, never in spoken language.''',
        '''So far, that suggests nothing more than a new kind of marker, such as tattoos, that identify people as members of a group. But Naomi Baron, a linguist at American University in Washington, DC, sees more worrying trends. For about 250 years, the consensus in Western societies has been that grammar, syntax and spelling matter, and that rules have to be observed. That consensus now appears to be at risk. In all electronic media, especially when typed on the small screens of mobile handsets, absolutely anything, linguistically speaking, seems to go. Apostrophes that once distinguished between ‘its’ and ‘it’s’ seem quaint and arbitrary. Entire words and sentences now compose themselves with the ever-present ‘autofill’ and spell-check features.''',
        '''One response, fashionable among academics, is to welcome this trend with open arms. Language, after all, appears only to be returning to its natural and healthy state of flux. When the famous author Geoffrey Chaucer was writing in the 14th century there were no set spelling conventions, but he managed to compose interesting texts nonetheless. For all we know, today’s digital and mobile world might be teeming with potential Chaucers.''',
        '''Naomi Baron will have none of it. Spelling is in decline today, she thinks, not because of the rich diversity of dialects, as in Chaucer’s day, but because the dominant view of those who work, rest and play using mobile technology is that language does not matter. We are entering, as she puts it, an age of ‘linguistic whateverism’. One reason is that people today are writing vastly larger amounts of text than ever before, and ‘the more we write online, the worse writers we become’. In the eras of quills, pens or even manual typewriters it was hard to write a lot, so people took time and care in clarifying their thoughts. Many people today are convinced that they don’t have that time, so they concentrate on speed alone.''',
        '''Because language is the primary vehicle for thought, this has consequences. Ms Baron says that these days her students think incoherently. And that is how they write essays. Having internalised the new whateverism, they launch in and stumble through without a thought for what they actually want to say.''',
        '''This criticism dovetails strikingly with what other sociologists and psychologists are observing in the interpersonal behaviour of some people. Older people use their mobile phones to ‘micro-coordinate’ with partners during the day, in order to run their errands more efficiently and perhaps to spend more time together as a result. But many younger people, who have never known paper diaries or an unconnected world, micro-coordinate in order to avoid committing themselves to any fixed meeting time, location, or person at all. After all, a better opportunity might yet present itself.''',
        '''Much of this pessimism is probably overblown. Only a few decades ago the prevailing worry was that television was creating a generation of unimaginative couch potatoes. That description is quite the opposite of what youth culture has in fact become in today’s era of the internet. Every technology has created new excess and silliness. In time, each silliness has produced its own backlash and subsequent adjustment. At the simplest level, it is reasonable to assume that Homo sapiens, having invented the ‘on’ button, will discover the ‘off’ button as well.''',
    ]
    body = [{'letter': None, 'runs': [R(clean(p))]} for p in paras]
    g1 = mcq_group(27, 31, MCQ_INTRO, mcq_items(27, [
        ('According to Sherry Turkle, mobile communication has altered young people’s',
         ['relationships with others.', 'ability to control their feelings.', 'motivation for making a phone call.', 'attitude towards modern technology.']),
        ('The writer’s main purpose in the second paragraph is to show that',
         ['not all people need tools.', 'not all tools are concrete items.', 'modern tools have changed the way we think.', 'the stages in our evolution have been linked to tools.']),
        ('In the second paragraph, what point does the writer make about the term ‘Homo mobilis’?',
         ['It may be replaced in the future.', 'It has not been widely understood.', 'It is not likely to come into common usage.', 'It is an appropriate description of modern people.']),
        ('Richard Ling’s research showed that text messaging',
         ['creates its own language.', 'is resulting in a loss of identity.', 'is producing a global language.', 'increases cross-cultural communication.']),
        ('Why does the writer compare texting terms with tattoos?',
         ['They both make use of symbols.', 'They are only temporary fashions.', 'They have the same social function.', 'They are both forms of communication.'])]))
    summ = [{'type': 'p', 'runs': [R('Naomi Baron’s views', b=True)]},
            {'type': 'p', 'runs': [R('Naomi Baron is critical of '), {'gap': 32}, R(' because of the errors it encourages among young people. The writer notes that in the 14th century, language lacked certain '),
                                   {'gap': 33}, R(' but remained engaging. Baron also applauds the quality of hand-written texts of the past, and compares this with the current focus on the '),
                                   {'gap': 34}, R(' of material that is produced. She feels that people today fail to give enough '), {'gap': 35},
                                   R(' to the content of their writing. As a result of their '), {'gap': 36}, R(', she says, they produce texts that are not coherent.')]}]
    bank = [('A', 'feelings'), ('B', 'thought'), ('C', 'texting'), ('D', 'rules'), ('E', 'haste'), ('F', 'quantity'), ('G', 'studying')]
    g2 = {'type': 'bank', 'title': 'Questions 32–36', 'numbers': list(range(32, 37)),
          'intro': [P(R('Complete the summary using the list of words, '), R('A-G', b=True), R(', below.'))],
          'content': summ, 'options': {'title': None, 'list': [{'key': k, 'runs': [R(v)]} for k, v in bank]}}
    g3 = ynng_group(37, 40, YNNG_INTRO, ['Older people make less use of mobile phones than young people.',
                                         'Young people avoid making firm social arrangements.',
                                         'Past concerns about the effects of television have proved correct.',
                                         'Some kinds of new technologies tend to be popular for longer than others.'])
    ans = {27: 'C', 28: 'D', 29: 'D', 30: 'A', 31: 'C', 32: 'C', 33: 'D', 34: 'F', 35: 'B', 36: 'E',
           37: 'NOT GIVEN', 38: 'YES', 39: 'NO', 40: 'NOT GIVEN'}
    E = {
        27: ex(27, 'C', 'Turkle: giao tiếp di động đã thay đổi điều gì ở người trẻ?',
               '“In the distant, landline-dominated past, she says, people thought: ‘I have a feeling so I want to make a call.’ Young people today seem to be thinking instead: ‘I want to have a feeling, so I need to make a call.’”',
               'Trước đây có cảm xúc rồi mới gọi; nay gọi để có cảm xúc. Điều thay đổi là lý do/động cơ gọi điện (motivation for making a phone call).',
               'A, B, D không được Turkle nói tới; bà chỉ nói mobile communication khiến cảm xúc trở nên “derivative and inauthentic”, không nói về quan hệ hay thái độ với công nghệ.'),
        28: ex(28, 'D', 'mục đích chính của đoạn 2', '“Certainly, tools have always played a big part in defining human nature. Homo habilis … Homo erectus … Homo sapiens …”',
               'Đoạn điểm qua từng giai đoạn tiến hóa (habilis, erectus, sapiens), mỗi giai đoạn gắn với một công cụ: đá/xương, lửa, bánh xe và ngôn ngữ → các giai đoạn tiến hóa gắn với công cụ.',
               'A: bài không nói có người không cần công cụ. B: ngôn ngữ là “software” chỉ là một ví dụ phụ. C: ý “công cụ hiện đại đổi cách ta nghĩ” là của đoạn 1, đoạn 2 chỉ nhắc thoáng.'),
        29: ex(29, 'D', 'điều tác giả nói về thuật ngữ “Homo mobilis”', '“If researchers in ivory towers now debate the arrival of Homo mobilis, their intentions are serious. It does seem to be the way we are going…”',
               '“It does seem to be the way we are going” = tác giả thấy cách gọi này phản ánh đúng xu hướng hiện nay → mô tả phù hợp với con người hiện đại.',
               'A, B, C: bài không nói nó sẽ bị thay thế, ít được hiểu hay khó phổ biến.'),
        30: ex(30, 'A', 'nghiên cứu của Richard Ling cho thấy tin nhắn…', '“Both the ‘z’ endings and the pidgin Swedish showed up only in electronic media, never in spoken language.”',
               'Những cách viết mới chỉ xuất hiện trong tin nhắn/email, không có trong lời nói → tin nhắn tạo ra ngôn ngữ riêng của nó.',
               'B, C, D: Ling chỉ nói đến nhóm thiếu niên Na Uy, không nói mất bản sắc hay ngôn ngữ toàn cầu.'),
        31: ex(31, 'C', 'vì sao so sánh thuật ngữ nhắn tin với hình xăm?', '“…nothing more than a new kind of marker, such as tattoos, that identify people as members of a group.”',
               'Cả hai đều là dấu hiệu nhận diện một nhóm người = cùng chức năng xã hội (same social function).',
               'A, D: tác giả không nói đến ký hiệu hay hình thức giao tiếp; B: nhóm “z” bị giết chết bởi một ban nhạc, nhưng đó không phải lý do so sánh.'),
        32: ex(32, 'C – texting', 'Baron phê phán … vì gây lỗi ở người trẻ', '“In all electronic media, especially when typed on the small screens of mobile handsets, absolutely anything, linguistically speaking, seems to go.”',
               'Baron lo ngại việc viết trên thiết bị di động khiến người ta bỏ qua ngữ pháp, chính tả → texting.'),
        33: ex(33, 'D – rules', 'thế kỷ 14, ngôn ngữ thiếu một số … nhưng vẫn hấp dẫn', '“…Chaucer was writing in the 14th century there were no set spelling conventions, but he managed to compose interesting texts nonetheless.”',
               'conventions = rules (quy tắc); “nonetheless” = “but remained engaging”.'),
        34: ex(34, 'F – quantity', 'hiện nay tập trung vào … của văn bản được tạo ra', '“…people today are writing vastly larger amounts of text than ever before…”',
               'larger amounts of text = quantity of material.', 'Phân biệt với E (haste): “quantity” là số lượng văn bản, còn “speed alone” ở câu 36 mới là sự vội vàng.'),
        35: ex(35, 'B – thought', 'không dành đủ … cho nội dung bài viết', '“…they launch in and stumble through without a thought for what they actually want to say.”',
               'fail to give enough thought to the content = “without a thought for what they actually want to say”.'),
        36: ex(36, 'E – haste', 'vì … họ viết ra văn bản thiếu mạch lạc', '“Many people today are convinced that they don’t have that time, so they concentrate on speed alone.”',
               'concentrate on speed alone = vội vàng (haste), dẫn tới viết thiếu mạch lạc.'),
        37: ex(37, 'NOT GIVEN', 'người lớn tuổi dùng điện thoại ít hơn người trẻ', '“Older people use their mobile phones to ‘micro-coordinate’ with partners during the day…”',
               'Bài chỉ nói người lớn tuổi dùng điện thoại để phối hợp hằng ngày; không so sánh mức độ sử dụng với người trẻ → thiếu thông tin.',
               'Đừng suy ra “ít hơn” chỉ vì người trẻ được nhấn mạnh hơn.'),
        38: ex(38, 'YES', 'người trẻ tránh sắp xếp cố định', '“…many younger people … micro-coordinate in order to avoid committing themselves to any fixed meeting time, location, or person at all.”',
               'avoid committing to any fixed meeting time = avoid making firm social arrangements.'),
        39: ex(39, 'NO', 'những lo ngại trước đây về tivi hóa ra đúng', '“…the prevailing worry was that television was creating a generation of unimaginative couch potatoes. That description is quite the opposite of what youth culture has in fact become…”',
               '“quite the opposite” → nỗi lo đã không thành sự thật, trái với câu hỏi.'),
        40: ex(40, 'NOT GIVEN', 'một số công nghệ mới được ưa chuộng lâu hơn số khác', '“Every technology has created new excess and silliness. In time, each silliness has produced its own backlash and subsequent adjustment.”',
               'Bài nói mọi công nghệ đều gây ra phản ứng rồi được điều chỉnh; không so sánh công nghệ nào phổ biến lâu hơn → thiếu thông tin.'),
    }
    return passage('mobile-technology-and-language', 5, 'Tier S+', 'Mobile technology and language', None, body, [],
                   [g1, g2, g3], keys_with(ans, E), source='Recent actual test · Reading Passage 3')


# --------------------------------------------------------------------------- How did music begin? (Pummelish PDF, detailed key written for this site)
def music():
    paras = [
        '''Why is musical behavior universal? What could be its adaptive, or survival, value? And just what is music anyway? Like speech, it is not one identifiable cognitive capacity but is composed of multiple separate components. Pitch recognition varies from ‘tone deaf’ to ‘perfect’ and influences abilities for musical memory, discrimination of melodies, awareness of changing harmony, and even the ability to keep time. Other components of music include perception of melody, meter, and rhythm. Often disregarded are additional important abilities to synchronize and take turns. Individuals vary in their endowment of these different features, and individual cultures vary in the importance they give to a particular musical feature.''',
        '''Steven Mithen, a cognitive archeologist and professor of early prehistory at Reading University in England, has boldly tackled the difficult subject of the origin and adaptive value of human music. Whether or not one is convinced by his concluding hypothesis, his book The Singing Neanderthals is a treasure trove of information and analysis relevant to understanding the evolution of music. Anyone who subsequently proposes another hypothesis will not be able to neglect the knowledge and questions set forth by Mithen, nor can his conclusions be ignored, based as they are on careful consideration and synthesis of this vast range of specialist material.''',
        '''Mithen rightly pays tribute to his predecessors in the study of the evolution of music, including John Blacking (1973) and Nils Wallin (1991). Although both contributed important insights and were themselves musically trained, they did not (and at the time could not) command the resources Mithen brings to bear. Anthropologist and performing classical musician Blacking’s ideas lacked evidence from archeology and neurology, while neuroscientist and musicologist Wallin neglected paleontology and ethnomusicology. Mithen considers ideas proposed in more recent comprehensive evolutionary hypotheses of music and incorporates them into the strands that he gradually weaves into two major themes. The first, proposed in a preliminary form by Steven Brown (2000), is the co-evolution of what we today call music and language. The second is a completely original hypothesis of the existence among Neanderthals of a proto-music language that was holistic (not composed of segmented elements), manipulative (influencing emotional states and hence responses of oneself and others), multimodal (using both sound and movement), musical (temporally controlled, rhythmic, and melodic), and mimetic (utilizing sound symbolism and gesture)—what Mithen terms ‘the “Hmmmmm” communication system … a prelinguistic musical mode of thought and action.’''',
        '''Mithen’s hypotheses account for important aspects that are usually excluded in the majority of discussions of music: he appreciates that it typically includes bodily movement (toe-tapping, head-nodding, hand-clapping, and dance) and that ‘musicmaking is first and foremost a shared activity, not just in the modern Western world, but throughout human cultures and history.’ Although he does not describe the musical behavior of Mbuti or Ba-Benjellé pygmies in Central Africa, or Kaluli villagers in the Southern Highlands of Papua New Guinea, as others have done, such small-scale societies well illustrate the ubiquity (and complexity) of communal singing during most daily activity—‘woven tapestries’ (Meurant 1995) of sound that may even incorporate the natural sounds of the forest (Feld 2001).''',
        '''Especially welcome to communication and cognitive studies in general is Mithen’s emphasis on the importance of acquiring emotional intelligence—the ability to communicate one’s feelings with face, voice, and body, and to decode the emotional signals of others in increasingly complex social interactions. Mithen proposes that ‘vocal grooming’ (Aiello and Dunbar 1993) would have promoted musical more than verbal. Rather than emphasizing the competitive advantages of comprehending the intentions and desires of others, Mithen points out that the emotional content of musical vocalizations would have been more ‘honest’ than words—contributing to social commitment and expressing, inducing, and sharing emotion, especially happiness, thereby promoting selectively advantageous cooperative behavior.''',
        '''Mithen appreciates that behavior may have had more than one adaptive function—and admits that, at least in homo ergaster (a common ancestor of both Neanderthals and homo sapiens), ‘singing and dancing may have provided both indicator and esthetic traits for females when choosing mates.’ However, he disagrees completely with the now notorious pronouncement by Steven Pinker (1997) that music, although derived from other adaptive capacities, is itself peripheral and even nonadaptive—like a taste for sugar or fat. Music, says Mithen, is too different from language (or anything else) to be a spin-off. He makes the further point that the emotional power of music indicates a long evolutionary history, not a recent invention aimed at pleasure: ‘We don’t have emotions for fun.’''',
        '''The book is both thought-provoking and informative, but some of Mithen’s claims are questionable. He thinks that modern humans are relatively limited in their musical abilities compared to Neanderthals. He suggests that the evolution of language has inhibited the musical abilities that modern humans have inherited from the common ancestor that we share with Neanderthals. Yet here I think he slips into the Westernized assumptions about music that he decries elsewhere and reveals his own weak spot—insufficient acquaintance with the ethnomusicological literature. It is not the ability, but the factors in modernized societies that have made music a specialty—individuality, competitiveness, compartmentalization, and institutionalization—reinforced by the high degree of literate training required to read (and compose) musical scores as well as literary texts. In small-scale pre-modern societies, everyone participates in music—regularly, spontaneously, and wholeheartedly—and benefits thereby from the many adaptive advantages Mithen recognizes and so expertly describes.''',
    ]
    body = [{'letter': None, 'runs': [R(clean(p))]} for p in paras]
    g1 = mcq_group(27, 30, MCQ_INTRO, mcq_items(27, [
        ('In the first paragraph, what does the writer say about the nature of music?',
         ['Music is not a universal phenomenon.', 'Music has little value for human survival.',
          'Musical ability is made up of many different elements.', 'Speech and musical ability both require people to take turns.']),
        ('Who originally suggested that language and music developed at the same time?',
         ['John Blacking', 'Nils Wallin', 'Steven Mithen', 'Steven Brown']),
        ('Mithen believes that Neanderthals’ proto-music language was used to',
         ['alert others to danger.', 'develop a basic vocabulary.', 'affect the behaviour of others.', 'distinguish them from other creatures.']),
        ('Mithen notes that, for an ancestor common to both Neanderthals and homo sapiens, musical ability may have been relevant when',
         ['selecting a partner.', 'concealing emotions.', 'carrying out solitary tasks.', 'competing for group leadership.'])]))
    endings = [('A', 'while useful, is limited because of the narrow scope of the investigation.'),
               ('B', 'has been limited by the development of speech.'),
               ('C', 'must be acknowledged by anyone putting forward an alternative explanation.'),
               ('D', 'is not the same in all traditions.'),
               ('E', 'is evidence that it has existed for a long time.'),
               ('F', 'has been rejected by many authorities.')]
    g2 = match_group(31, 35, [P(R('Complete each sentence with the correct ending, '), R('A-F', b=True), R(', below.'))], 'Endings', endings, [
        'The importance given to certain musical features', 'Mithen’s contribution to the study of the evolution of music',
        'The contribution of previous researchers to the study of the evolution of music',
        'Mithen argues that the strong emotional impact of music', 'The reviewer disagrees with Mithen’s belief that musical ability'])
    g3 = ynng_group(36, 40, [P(R('Do the following statements agree with the claims of the writer in Reading Passage 3?'))] + YNNG_INTRO[1:], [
        'Most discussions of music ignore its association with physical movement.',
        'Evidence to support Mithen’s view that music is a shared activity can be found in small communities in remote locations today.',
        'Mithen believes that the musical quality of adult speech directed at babies is similar to the musical communication of Neanderthals.',
        'Mithen’s hypothesis about the adaptive function of music supports that of Steven Pinker.',
        'Modernised societies rely too heavily on electronically produced music.'])
    ans = {27: 'C', 28: 'D', 29: 'C', 30: 'A', 31: 'D', 32: 'C', 33: 'A', 34: 'E', 35: 'B',
           36: 'YES', 37: 'YES', 38: 'NOT GIVEN', 39: 'NO', 40: 'NOT GIVEN'}
    E = {
        27: ex(27, 'C', 'bản chất của âm nhạc (đoạn 1)', '“Like speech, it is not one identifiable cognitive capacity but is composed of multiple separate components.”',
               'Âm nhạc không phải một năng lực đơn lẻ mà gồm nhiều thành phần riêng (cao độ, giai điệu, nhịp, khả năng đồng bộ, luân phiên…) = “made up of many different elements”.',
               'A ngược với câu hỏi đầu đoạn (“Why is musical behavior universal?” – tác giả coi nó là phổ quát). B: tác giả hỏi về giá trị sinh tồn chứ không nói nó ít giá trị. D: “take turns” chỉ là một khả năng của âm nhạc, đoạn không nói lời nói cũng đòi hỏi điều này.'),
        28: ex(28, 'D', 'ai đầu tiên đề xuất ngôn ngữ và âm nhạc cùng tiến hóa', '“The first [theme], proposed in a preliminary form by Steven Brown (2000), is the co-evolution of what we today call music and language.”',
               '“co-evolution of music and language” = phát triển cùng lúc. Người đề xuất ban đầu (“in a preliminary form”) là Steven Brown.',
               'Mithen chỉ đưa ý này vào cuốn sách của mình; Blacking và Wallin là những người đi trước nhưng không được nêu liên quan đến ý này.'),
        29: ex(29, 'C', 'mục đích của ngôn ngữ âm nhạc sơ khai của người Neanderthal', '“…manipulative (influencing emotional states and hence responses of oneself and others)…”',
               'manipulative: tác động đến cảm xúc và do đó đến phản ứng của bản thân và người khác = affect the behaviour of others.',
               'A, B, D không được nhắc tới; “prelinguistic” nghĩa là chưa phải ngôn ngữ nên B (vốn từ cơ bản) không đúng.'),
        30: ex(30, 'A', 'tổ tiên chung (homo ergaster), âm nhạc có thể liên quan khi…', '“…at least in homo ergaster (a common ancestor of both Neanderthals and homo sapiens), ‘singing and dancing may have provided both indicator and esthetic traits for females when choosing mates.’”',
               'Hát và nhảy là dấu hiệu và nét thẩm mỹ để con cái chọn bạn đời = selecting a partner.',
               'B: ngược với ý âm nhạc thể hiện cảm xúc “honest”; C: tác giả nhấn mạnh âm nhạc là hoạt động chung; D không có thông tin.'),
        31: ex(31, 'D', 'tầm quan trọng gán cho một số đặc điểm âm nhạc', '“…individual cultures vary in the importance they give to a particular musical feature.”',
               'Mỗi nền văn hóa coi trọng một đặc điểm khác nhau = “is not the same in all traditions”.',
               'Đây là câu dễ bị lẫn với ending A, nhưng A nói về giới hạn của một nghiên cứu.'),
        32: ex(32, 'C', 'đóng góp của Mithen', '“Anyone who subsequently proposes another hypothesis will not be able to neglect the knowledge and questions set forth by Mithen, nor can his conclusions be ignored.”',
               'Bất kỳ ai đưa ra giả thuyết khác cũng không thể bỏ qua những kiến thức Mithen nêu = “must be acknowledged by anyone putting forward an alternative explanation”.'),
        33: ex(33, 'A', 'đóng góp của những người đi trước', '“Although both contributed important insights … they did not … command the resources Mithen brings to bear. Blacking’s ideas lacked evidence from archeology and neurology, while … Wallin neglected paleontology and ethnomusicology.”',
               'Họ có đóng góp (“important insights” = while useful) nhưng thiếu bằng chứng từ nhiều ngành (narrow scope of the investigation).'),
        34: ex(34, 'E', 'sức mạnh cảm xúc của âm nhạc', '“…the emotional power of music indicates a long evolutionary history, not a recent invention aimed at pleasure.”',
               'Cảm xúc mạnh cho thấy âm nhạc có lịch sử tiến hóa lâu dài = evidence that it has existed for a long time.'),
        35: ex(35, 'B', 'người viết bài phản bác niềm tin của Mithen rằng khả năng âm nhạc…', '“He suggests that the evolution of language has inhibited the musical abilities that modern humans have inherited … Yet here I think he slips into the Westernized assumptions about music.”',
               'inhibited by the evolution of language = “has been limited by the development of speech”. “The reviewer” chính là người viết đoạn cuối, không đồng ý với điểm này.',
               'F (“rejected by many authorities”) không được nhắc → là ending thừa.'),
        36: ex(36, 'YES', 'phần lớn các bàn luận về âm nhạc bỏ qua vận động cơ thể', '“Mithen’s hypotheses account for important aspects that are usually excluded in the majority of discussions of music: he appreciates that it typically includes bodily movement…”',
               'usually excluded in the majority of discussions = phần lớn các cuộc bàn luận bỏ qua; “bodily movement” = physical movement. Khớp với quan điểm của tác giả.'),
        37: ex(37, 'YES', 'bằng chứng cho quan điểm âm nhạc là hoạt động chung ở các cộng đồng nhỏ, xa xôi hiện nay', '“…such small-scale societies [Mbuti or Ba-Benjellé pygmies in Central Africa, Kaluli villagers in Papua New Guinea] well illustrate the ubiquity (and complexity) of communal singing during most daily activity.”',
               'Các xã hội nhỏ ở vùng xa (Trung Phi, Papua New Guinea) được dùng làm minh chứng cho việc hát chung trong sinh hoạt hằng ngày → ủng hộ quan điểm của Mithen.'),
        38: ex(38, 'NOT GIVEN', 'giọng nói của người lớn với em bé giống giao tiếp âm nhạc của người Neanderthal', 'Bài không hề nhắc tới cách người lớn nói chuyện với trẻ sơ sinh.',
               'Không có thông tin nào để xác nhận hay bác bỏ → NOT GIVEN.'),
        39: ex(39, 'NO', 'giả thuyết của Mithen ủng hộ Pinker', '“…he disagrees completely with the now notorious pronouncement by Steven Pinker (1997) that music … is itself peripheral and even nonadaptive.”',
               '“disagrees completely” → mâu thuẫn với câu hỏi.'),
        40: ex(40, 'NOT GIVEN', 'xã hội hiện đại phụ thuộc quá nhiều vào âm nhạc điện tử', 'Đoạn cuối chỉ nói tới tính chuyên biệt hóa, cạnh tranh, thể chế hóa và việc học đọc bản nhạc ở các xã hội hiện đại.',
               'Không có thông tin về âm nhạc tạo ra bằng điện tử hay việc “phụ thuộc quá nhiều” → NOT GIVEN.'),
    }
    reading = [
        {'type': 'h', 'runs': [R('Đọc từng đoạn (tóm tắt tiếng Việt)', b=True)]},
        P(R('(1) ', b=True), R('Âm nhạc phổ biến ở mọi nơi nhưng không phải một năng lực đơn: nó gồm cao độ, giai điệu, nhịp, đồng bộ, luân phiên; mỗi người và mỗi nền văn hóa có thế mạnh khác nhau. → Q27, Q31.')),
        P(R('(2) ', b=True), R('Giới thiệu Steven Mithen và cuốn The Singing Neanderthals: dù có thuyết phục hay không, ai đưa ra giả thuyết mới cũng phải tính tới dữ liệu của ông. → Q32.')),
        P(R('(3) ', b=True), R('Những người đi trước (Blacking, Wallin) thiếu bằng chứng liên ngành. Mithen gom lại thành hai chủ đề: (a) âm nhạc và ngôn ngữ cùng tiến hóa (Brown, 2000); (b) ngôn ngữ nguyên thủy “Hmmmmm” của người Neanderthal. → Q28, Q29, Q33.')),
        P(R('(4) ', b=True), R('Mithen coi trọng vận động cơ thể và tính chất “hoạt động chung” của âm nhạc; các xã hội nhỏ (Mbuti, Kaluli) minh họa việc hát chung. → Q36, Q37.')),
        P(R('(5) ', b=True), R('Trí tuệ cảm xúc và “vocal grooming”: giọng hát biểu đạt cảm xúc “trung thực” hơn lời nói, thúc đẩy hợp tác. (Không có câu hỏi trực tiếp, nhưng giúp hiểu “emotional” ở đoạn sau.)')),
        P(R('(6) ', b=True), R('Âm nhạc có thể có nhiều chức năng (chọn bạn tình ở homo ergaster); Mithen phản bác Pinker (âm nhạc chỉ là “phụ phẩm”); sức mạnh cảm xúc cho thấy lịch sử tiến hóa lâu đời. → Q30, Q34, Q39.')),
        P(R('(7) ', b=True), R('Người viết phê bình: Mithen cho rằng ngôn ngữ đã kìm hãm khả năng âm nhạc của người hiện đại, nhưng thực ra do các yếu tố của xã hội hiện đại (chuyên môn hóa, cạnh tranh, thể chế hóa) – ở xã hội tiền hiện đại ai cũng tham gia âm nhạc. → Q35, Q40.')),
    ]
    return passage('how-did-music-begin', 9, 'Tier S+', 'How did music begin?', None, body, [], [g1, g2, g3],
                   keys_with(ans, E), reading=reading, source='Actual Reading · Passage 3')


# --------------------------------------------------------------------------- Tier S (passages parsed from the VOL TESTS text cache)
sys.path.insert(0, str(Path(__file__).resolve().parent))
import focus_print as fp
import focus_december


def tier_s(slug, number, title, rel, first, last, sf, ans, E, source, reading=None, fix=(), force=None,
           shown_title=None, skip_first=False, lead_groups=(), retitle=None):
    standfirst, body_paras, chunks = fp.passage_parts(rel, title, first, last, sf)
    groups = list(lead_groups) + fp.groups_of(chunks[1:] if skip_first else chunks, force)
    for g in groups:                                      # the source prints every option list as 'List of Findings'
        if retitle and g['numbers'][0] in retitle:
            for blk in g.get('intro', []):
                for r in blk['runs']:
                    if r.get('t') == 'List of Findings':
                        r['t'] = retitle[g['numbers'][0]]
    body = body_paras
    def deep(x):
        if isinstance(x, dict):
            if isinstance(x.get('t'), str):
                for a, b in fix:
                    x['t'] = x['t'].replace(a, b)
            for v in x.values():
                deep(v)
        elif isinstance(x, list):
            for v in x:
                deep(v)
    deep(body)
    deep(groups)
    return passage(slug, number, 'Tier S', shown_title or title, standfirst, body, [], groups, keys_with(ans, E), reading=reading, source=source)


def headphones():
    ans = {27: 'NOT GIVEN', 28: 'YES', 29: 'NOT GIVEN', 30: 'NO', 31: 'YES', 32: 'A', 33: 'C', 34: 'D', 35: 'B', 36: 'A',
           37: 'B', 38: 'E', 39: 'G', 40: 'A'}
    E = {
        27: ex(27, 'NOT GIVEN', 'người trẻ dễ bị các khảo sát thuyết phục rằng nghe nhạc có lợi (đoạn 1)', '“Up to half of younger workers listen to music on their headphones, and nearly all of them think it makes them better at their jobs. In survey after survey, people report with confidence that music makes them happier…”',
               'Bài chỉ nói người trẻ TIN rằng nhạc giúp họ làm việc tốt hơn và các khảo sát ghi nhận niềm tin đó. Không có thông tin nào nói người trẻ bị khảo sát “thuyết phục” (easily persuaded).',
               'Đừng nhầm “khảo sát ghi lại niềm tin của họ” với “họ bị khảo sát thuyết phục”: hai chiều quan hệ này khác nhau.'),
        28: ex(28, 'YES', 'các nghiên cứu khác nhau cùng kết luận nên làm việc trong im lặng (đoạn 2)', '“…any pop song, loud or soft, reduces overall performance… A Taiwanese study linked music that has lyrics to lower marks on concentration tests… other research has shown music with lyrics scrambles our brains’ verbal-processing skills. ‘As silence has the best overall performance, it would still be advisable that people work in silence.’”',
               'Nhiều nghiên cứu độc lập (Đài Loan, các nghiên cứu khác, một báo cáo khác) đều cho thấy nhạc làm giảm hiệu suất và cùng khuyên nên làm việc trong im lặng = “share the same conclusions about the desirability of working in silence”.'),
        29: ex(29, 'NOT GIVEN', 'một số bác sĩ khuyên đeo tai nghe để hạ huyết áp (đoạn 3)', '“…evidence that music relaxes our muscles, improves our mood, and may even moderately reduce blood pressure, heart rate and anxiety.”',
               'Bài nói nhạc có thể hạ huyết áp, nhưng không nói bác sĩ nào khuyên dùng tai nghe cho mục đích đó.',
               'Chữ “blood pressure” xuất hiện nên dễ chọn YES; nhưng “some doctors recommend” hoàn toàn không có trong bài.'),
        30: ex(30, 'NO', 'Baldwin là nhà nghiên cứu chính phủ được kính trọng (đoạn 4)', '“…an eccentric inventor and repairman named Nathaniel Baldwin, from the USA state of Utah… he had built, in his kitchen, a new kind of headset.”',
               'Baldwin là nhà phát minh lập dị, sửa chữa đồ và tự chế tai nghe trong bếp nhà mình — không phải nhà nghiên cứu của chính phủ (“eccentric” cũng trái với “respected”). → NO.'),
        31: ex(31, 'YES', 'tác động của phát minh tai nghe tương đương tác động của chữ viết (đoạn 5)', '“…headphones have done what writing and literacy did for language - they made music private.”',
               'Tác giả so sánh trực tiếp: tai nghe làm cho âm nhạc trở nên riêng tư giống như chữ viết và biết chữ đã làm với ngôn ngữ → “comparable”.'),
        32: ex(32, 'A', 'nền kinh tế dịch vụ (đoạn 3)', '“…a service economy, with an emphasis on jobs in offices that require higher levels of concentration, reflection and creativity.”',
               'Công việc đòi hỏi mức tập trung, suy ngẫm và sáng tạo cao = “mentally demanding”.',
               'B: bài nói người trẻ nghe nhạc nhưng không nói nền kinh tế dịch vụ tạo việc làm cho họ. C: nền kinh tế dịch vụ được nói là sự chuyển dịch lớn, không phải “a small part”. D: chuyển vào trung tâm đô thị là chi tiết đoạn 7, không gắn với kinh tế dịch vụ.'),
        33: ex(33, 'C', 'khi tác giả nhắc tới bằng chứng lịch sử về âm nhạc thời đầu (đoạn 5)', '“…evidence of musical notation dates back to Sumeria… a bone flute in southern Europe estimated to be 44,000 years old. If music evolved as a social glue for the species…”',
               'Các bằng chứng cổ xưa được dùng để củng cố ý: âm nhạc luôn có vai trò quan trọng/xã hội trong lịch sử loài người = “lending support to the view that music has been important in human history”.',
               'A, B, D đều không phải mục đích của tác giả (không nói về sự đa dạng, sự thất vọng hay vẽ bản đồ địa lý).'),
        34: ex(34, 'D', 'tác động xã hội của việc nghe nhạc bằng tai nghe (đoạn 5)', '“The purpose of headphones is to concentrate a quiet and private sound in the ear of the listener, which is a radical departure from music’s social purpose in history.”',
               'Tai nghe làm âm nhạc từ công cụ gắn kết xã hội thành trải nghiệm riêng tư → “changed the traditional role of music in society”.'),
        35: ex(35, 'B', 'sự độc lập cá nhân (đoạn 6)', '“…wealth can buy - and modern technology can deliver - personal independence.”',
               'Của cải có thể “mua” được sự độc lập cá nhân = “something that can be purchased”.',
               'A: tác giả nói “Americans are not alone”. C: “long-standing national appetite” và “people have always sought” → không phải hiện tượng mới. D không được nói tới.'),
        36: ex(36, 'A', 'vì sao tác giả trích Jonah Lehrer ở đoạn cuối (đoạn 8)', '“‘When our minds are at ease, we’re more likely to direct the spotlight of attention inward,’ Jonah Lehrer wrote… a headphone is a small invisible fence around our minds… helping us listen to ourselves.”',
               'Lời Lehrer (nhạc giúp hướng sự chú ý vào bên trong) khớp và củng cố chính kết luận của tác giả về việc tai nghe giúp ta “listen to ourselves” → “to support the writer’s own view”.'),
        37: ex(37, 'B', 'mối … của người đeo tai nghe với không gian công cộng (đoạn 7)', '“…personal music devices change how we relate to public spaces.”',
               '“how we relate to” → danh từ “relationship” (B). Chỗ trống cần danh từ đứng sau “the” và trước “the wearers … have with public spaces”.'),
        38: ex(38, 'E', 'ít người muốn sống ở … hơn (đoạn 7)', '“…more people are moving from the edges of cities to live in urban centers.”',
               '“edges of cities” = suburbs (E): người ta rời vùng ven (ngoại ô) để vào trung tâm.'),
        39: ex(39, 'G', 'tai nghe tạo thành … ngăn cách người đeo với người khác (đoạn 7)', '“Headphones create shields for wearers, separating them from other people and their surroundings.”',
               '“shields… separating them” = “barriers that isolate people” (G). “Obstacles” (H) nghe giống nhưng “barriers” mới kết hợp tự nhiên với “form barriers that isolate”.'),
        40: ex(40, 'A', 'người đeo tai nghe được đối xử với … mà người khác không nhận được (đoạn 7)', '“Headphones have their own rules of good manners… we should respect their privacy.”',
               '“good manners… respect” = courtesy (A): người đeo tai nghe được đối xử lịch sự đặc biệt (không bị ngắt lời).'),
    }
    reading = [
        {'type': 'h', 'runs': [R('Đọc từng đoạn (tóm tắt tiếng Việt)', b=True)]},
        P(R('(1) ', b=True), R('Hầu hết nhân viên văn phòng trẻ nghe nhạc bằng tai nghe và tin rằng nhạc giúp họ làm việc tốt hơn. → Q27.')),
        P(R('(2) ', b=True), R('Các nhà khoa học không đồng ý: nhạc (nhất là có lời) làm giảm hiệu suất; im lặng là tốt nhất. → Q28.')),
        P(R('(3) ', b=True), R('Vì sao vẫn dùng tai nghe? Công việc văn phòng đòi hỏi tập trung cao; văn phòng mở cần “bong bóng âm thanh”; nhạc thư giãn cơ, cải thiện tâm trạng, có thể giảm huyết áp. → Q29, Q32.')),
        P(R('(4) ', b=True), R('Lịch sử tai nghe: Nathaniel Baldwin, 1910, Hải quân Mỹ dùng trong Thế chiến I. → Q30.')),
        P(R('(5) ', b=True), R('Tai nghe làm âm nhạc từ “keo gắn kết xã hội” thành thứ riêng tư, giống chữ viết với ngôn ngữ. → Q31, Q33, Q34.')),
        P(R('(6) ', b=True), R('Người Mỹ muốn tách biệt; của cải và công nghệ mua được sự độc lập cá nhân. → Q35.')),
        P(R('(7) ', b=True), R('Dr Michael Bull: tai nghe thay đổi quan hệ với không gian công cộng ở đô thị đông đúc; tạo “lá chắn” và quy tắc lịch sự riêng. → Q37–Q40.')),
        P(R('(8) ', b=True), R('Dù không tốt cho năng suất từng phút, nhạc giúp thư giãn, hướng sự chú ý vào bên trong; tai nghe là “hàng rào vô hình” quanh tâm trí. → Q36.')),
    ]
    return tier_s('some-views-on-the-use-of-headphones', 12, 'Some views on the use of headphones',
                  'ACTUAL TEST VOL 4\\Print\\VOL 4 TEST 6.docx', 27, 40, 1, ans, E, 'Vol 4 Test 6 · Reading Passage 3', reading,
                  fix=[('Wallin and 1 Björn', 'Wallin and Björn'), (' 2 Sumeria', ' Sumeria')])


def megafauna():
    ans = {27: 'TRUE', 28: 'NOT GIVEN', 29: 'FALSE', 30: 'TRUE', 31: 'B', 32: 'F', 33: 'D', 34: 'C', 35: 'G',
           36: 'A', 37: 'B', 38: 'D', 39: 'B', 40: 'D'}
    E = {
        27: ex(27, 'TRUE', 'Field và Wroe cho rằng phát hiện ở Cuddie Springs chứng tỏ người và megafauna sống cùng thời (đoạn 2)', '“Drs Judith Field and Stephen Wroe… claim that it provides unequivocal evidence of a long overlap of humans and megafauna.”',
               '“unequivocal evidence of a long overlap of humans and megafauna” = họ lập luận rằng người và megafauna đã sống cùng thời. Câu hỏi nói đúng quan điểm của Field và Wroe → TRUE.'),
        28: ex(28, 'NOT GIVEN', 'Field và Wroe tin rằng các loài megafauna nhỏ hơn có thể sống sót qua Kỷ Băng hà cuối (đoạn 2)', '“…conclude that aridity leading up to the last Ice Age brought about their eventual demise.”',
               'Bài chỉ nói khí hậu khô hạn trước Kỷ Băng hà đã khiến megafauna tuyệt chủng; không nói gì về việc loài nhỏ hơn có sống sót hay không → NOT GIVEN.'),
        29: ex(29, 'FALSE', 'các tác giả cho rằng việc định tuổi lớp đất sâu tới 1,7 m là không đáng tin (đoạn 3)', '“There is no disputing the close association of bones and stones… both are found 1 to 1.7 metres below the modern surface. The dating of these layers is accurate.”',
               'Tác giả khẳng định việc định tuổi các lớp này là chính xác (“accurate”), trái với “unreliable” → FALSE.'),
        30: ex(30, 'TRUE', 'một số hiện vật vẫn đủ nguyên vẹn để cho biết công dụng (đoạn 3)', '“…some of the stones show surface features indicating their use for processing plants, and a few even have well-preserved blood and hair residues suggesting they were used in butchering animals.”',
               'Dấu vết trên bề mặt và cặn máu, lông còn lưu giữ tốt cho biết đá dùng để chế biến thực vật hay xẻ thịt = “preserved well enough to reveal their function” → TRUE.'),
        31: ex(31, 'B', 'số lượng lớn than củi, … và hiện vật (đoạn 4)', '“…more than 3 tonnes of charcoal and more than 300 tonnes of stone buried there.”',
               'Hai thứ được ước tính số lượng khổng lồ là charcoal và stone → B (stone).'),
        32: ex(32, 'F', 'số hiện vật lớn như vậy là không thể nếu khu vực từng bị phủ … trong một thời gian (đoạn 4)', '“This plethora of tools is hard to reconcile with a site that was only available for occupation when the lake was dry.”',
               'Nếu chỉ có thể ở được khi hồ khô thì khu vực bị phủ nước (lake) phần lớn thời gian → water (F).'),
        33: ex(33, 'D', 'công trình nhân tạo dùng để … (đoạn 4)', '“…no cultural features such as oven pits have been discovered.”',
               'Hố lò (oven pits) là công trình dùng để nấu nướng → cooking (D).'),
        34: ex(34, 'C', 'trong khi than củi ở lớp trên khoảng 36.000 năm tuổi thì … ở cùng lớp trẻ hơn nhiều (đoạn 5)', '“Second, sand in the two upper levels is considerably younger than charcoal from the same levels.”',
               '“considerably younger” = “much more recent” → sand (C).'),
        35: ex(35, 'G', 'không có công cụ và … ở gần đó (đoạn 5)', '“a deep drill core made a mere 60 metres from the site recovered no stone artefact or fossil bones whatsoever.”',
               'Lõi khoan sâu cách đó 60 m không có công cụ đá hay xương hóa thạch → fossil bones (G). E (deep drill core) là bẫy vì nó là phương pháp, không phải thứ bị “thiếu”.'),
        36: ex(36, 'A', 'kết luận của các tác giả về những điểm không nhất quán (đoạn 5)', '“These points strongly suggest that the sediments have been moved about and some of the old charcoal has been re-deposited in younger layers.”',
               'Trầm tích đã bị xáo trộn, than củi cũ bị chôn lại trong lớp trẻ hơn = “different layers of sediment have been mixed over time”.',
               'C: bài chỉ nói việc định tuổi xương megafauna có thể làm được trong tương lai, không kết luận rằng khu vực cần được khảo sát lại. B, D: sand và charcoal đều được định tuổi, không bị loại bỏ.'),
        37: ex(37, 'B', 'hiện tượng tự nhiên có thể đã tác động ra sao tới địa điểm (đoạn 6)', '“Flood events more likely explain the accumulation of megafauna remains, and could have mixed old bones with fresh deposits.”',
               'Lũ có thể trộn xương cũ với trầm tích mới = làm xáo trộn bằng chứng khảo cổ (“disturbed the archaeological evidence”).',
               'A: lũ giải thích sự tích tụ xương chứ không giết megafauna; C, D: cháy rừng chỉ được nhắc là nguồn than củi bị cuốn trôi.'),
        38: ex(38, 'D', 'các tác giả suy đoán gì về người sống ở đây năm 1876 (đoạn 6)', '“…the graziers made sure it was protected… by lining the surface with small stones collected from further afield, including prehistoric quarries.”',
               'Người chăn nuôi châu Âu lót mặt đất bằng đá nhỏ lấy từ nơi xa hơn = “brought stones there from another area”.',
               'C: ngược lại, họ bảo vệ giếng khỏi móng guốc gia súc; A, B không được nói tới.'),
        39: ex(39, 'B', 'gợi ý ở đoạn cuối về megafauna Úc', '“…a group of 10 people killing only one juvenile Diprotodon each year would be sufficient to bring about the extinction of that species within 1,000 years.”',
               'Chỉ cần giết ít con mỗi năm là đủ gây tuyệt chủng sau 1.000 năm = “died out as a result of small numbers being killed year after year”.',
               'A: tác giả nghi ngờ lý thuyết khí hậu. C: ngược lại — nhóm 10 người là đủ. D: bài nói “as in other parts of the world”, tức là có thể so sánh.'),
        40: ex(40, 'D', 'lời phê bình của các tác giả đối với Field và Wroe (đoạn 5, 7)', '“…our analysis revealed a number of inconsistencies… The lack of conclusive evidence… casts doubt on Field and Wroe’s assertion.”',
               'Các tác giả chỉ ra dữ liệu mâu thuẫn nên kết luận của Field và Wroe bị nghi ngờ = “conclusions were based on inconsistent data”.',
               'A: không chê phương pháp; B: không nói về độ sâu khai quật; C: không nói công nghệ kém — còn nói công nghệ mới sẽ cho phép định tuổi xương.'),
    }
    reading = [
        {'type': 'h', 'runs': [R('Đọc từng đoạn (tóm tắt tiếng Việt)', b=True)]},
        P(R('(1) ', b=True), R('Hơn 50.000 năm qua nhiều loài thú lớn ở Úc tuyệt chủng. Hai giả thuyết: khí hậu (nếu người và megafauna sống chung lâu) hoặc con người (nếu chúng chết ngay sau khi người đến).')),
        P(R('(2) ', b=True), R('Địa điểm Cuddie Springs: có công cụ đá cùng xương megafauna. Field và Wroe cho rằng hai bên sống chung lâu và khí hậu khô hạn gây tuyệt chủng. → Q27, Q28.')),
        P(R('(3) ', b=True), R('Xương và đá nằm ở độ sâu 1–1,7 m, việc định tuổi chính xác; một số đá dùng chế biến thực vật hoặc xẻ thịt. → Q29, Q30.')),
        P(R('(4) ', b=True), R('Tác giả phân tích lại: lượng than, đá và hiện vật quá lớn so với một địa điểm thường ngập nước, và không có công trình như hố lò. → Q31–Q33.')),
        P(R('(5) ', b=True), R('Ba điểm mâu thuẫn: than củi cùng ~36.000 năm tuổi, cát lớp trên trẻ hơn, công cụ giống đồ chỉ vài nghìn năm tuổi; lõi khoan cách 60 m không có gì → trầm tích bị xáo trộn. → Q34–Q36.')),
        P(R('(6) ', b=True), R('Lũ và cháy rừng, cùng việc người chăn nuôi châu Âu xây giếng năm 1876 và lót đá, có thể giải thích bằng chứng. → Q37, Q38.')),
        P(R('(7) ', b=True), R('Không đủ bằng chứng cho giả thuyết khí hậu; mô hình toán học cho thấy chỉ cần săn rất ít con mỗi năm cũng đủ làm megafauna tuyệt chủng. → Q39, Q40.')),
    ]
    return tier_s('australias-megafauna-controversy', 27, 'Australia’s Megafauna Controversy',
                  'ACTUAL TEST VOL 1\\Print\\VOL 1 Test 4_Print version.docx', 27, 40, 1, ans, E, 'Vol 1 Test 4 · Reading Passage 3', reading,
                  fix=[('suggestion do the writers hide', 'suggestion do the writers make'),
                       ('rapid change in climate may', 'A rapid change in climate may')])


def musical_expert():
    ans = {27: 'C', 28: 'C', 29: 'A', 30: 'A', 31: 'NOT GIVEN', 32: 'YES', 33: 'NOT GIVEN', 34: 'NO', 35: 'NO', 36: 'YES',
           37: 'E', 38: 'D', 39: 'A', 40: 'G'}
    E = {
        27: ex(27, 'C', 'nhạc sĩ “có tài” là người… (đoạn 1)', '“Talent can be defined as something that originates in genetic structures and that is identifiable by trained people who can recognize its existence before a person has achieved exceptional levels of performance. The emphasis on early identification…”',
               'Tài năng là thứ có thể nhận ra sớm, trước khi đạt trình độ xuất sắc; vì vậy người ta nghiên cứu sự phát triển kỹ năng ở trẻ em = người có thể biểu diễn rất giỏi từ nhỏ.',
               'B: đây chỉ là một câu hỏi tác giả đặt ra, chưa phải định nghĩa. A, D không được nhắc.'),
        28: ex(28, 'C', 'điều gì chưa rõ trong phát hiện của Schlaug (đoạn 3)', '“…it’s not clear if it starts out larger in people who eventually acquire AP, or if the acquisition of AP makes the planum increase in size.”',
               'Chưa rõ vùng planum lớn hơn là nguyên nhân hay hệ quả của kỹ năng tai thính tuyệt đối (AP) = “whether a feature of the brain is a cause or an effect of a musical skill”.',
               'A: đã rõ — vùng planum temporale liên quan đến AP.'),
        29: ex(29, 'A', 'nghiên cứu người chơi violin cho thấy gì (đoạn 4)', '“Studies of violin players have shown that the region of the brain responsible for controlling the movement of the left hand… increases in size as a result of practice.”',
               'Vùng não điều khiển tay trái to ra do luyện tập = “changes may occur in the brain following violin practice”.',
               'D: bài nói “we do not know yet if the propensity for increase pre-exists”, nên không khẳng định người chơi violin sinh ra đã có cấu trúc não đặc biệt.'),
        30: ex(30, 'A', 'phát hiện về lượng luyện tập của nhạc sĩ giỏi gợi ý điều gì (đoạn 5)', '“…the students who achieved the highest performance ratings had practiced the most, irrespective of which ‘talent’ group they had been assigned to, suggesting that practice does not merely correlate with achievement, but causes it.”',
               'Nhóm đạt điểm cao nhất là nhóm luyện tập nhiều nhất, bất kể được xếp vào nhóm “tài năng” nào → tài năng có thể ít liên quan đến chuyên môn.'),
        31: ex(31, 'NOT GIVEN', 'công trình của Ericsson ảnh hưởng đến các nhà nghiên cứu khác (đoạn 6)', 'Đoạn 6 chỉ mô tả cách tiếp cận của Ericsson và kết quả “ten thousand hours”.',
               'Không có thông tin nào nói công trình đó đã ảnh hưởng đến nhà nghiên cứu khác → NOT GIVEN.'),
        32: ex(32, 'YES', 'các lĩnh vực chuyên môn khác nhau có một điểm chung (đoạn 6)', '“…ten thousand hours of practice is required to achieve the level of mastery associated with being a world-class expert - in anything.”',
               'Mọi lĩnh vực (nhạc, cờ, thể thao, toán…) đều cần khoảng 10.000 giờ luyện tập = một điểm chung → YES.'),
        33: ex(33, 'NOT GIVEN', 'luyện tập phải đều đặn mỗi ngày mới có ích (đoạn 6)', '“Someone would do this amount of practice if they practiced, for example, roughly 20 hours a week for ten years.”',
               'Bài chỉ lấy ví dụ 20 giờ mỗi tuần; không nói việc luyện tập phải diễn ra đều đặn hằng ngày → NOT GIVEN.'),
        34: ex(34, 'NO', 'ai luyện tập đủ lâu cũng đạt trình độ đẳng cấp thế giới (đoạn 6)', '“Of course, this does not address why some people do not seem to get anywhere when they practice, and why some people get more out of their practice sessions than others.”',
               'Tác giả thừa nhận có người luyện tập mà không tiến bộ → không phải ai luyện đủ lâu cũng thành chuyên gia → NO.'),
        35: ex(35, 'NO', 'đôi khi có người thành chuyên gia đẳng cấp thế giới với ít hơn 10.000 giờ (đoạn 6)', '“But no-one has yet found a case in which true world-class expertise was accomplished in less time.”',
               'Chưa ai tìm được trường hợp nào đạt trình độ đó với thời gian ngắn hơn → mâu thuẫn với câu hỏi → NO.'),
        36: ex(36, 'YES', 'kiến thức hiện có về học tập và nhận thức ủng hộ tầm quan trọng của luyện tập (đoạn 7)', '“The ten-thousand-hour theory is consistent with what we know about how the brain learns… increased practice leads to a greater number of neural traces.”',
               'Lý thuyết 10.000 giờ phù hợp với những gì ta biết về cách não học: luyện tập nhiều tạo ra nhiều dấu vết thần kinh hơn → YES.'),
        37: ex(37, 'E', 'Mozart nhận được nhiều … từ cha (đoạn 8)', '“Mozart had an expert teacher in his father, who was renowned as a teacher of musicians all over Europe.”',
               'Người cha là thầy dạy giỏi → tuition (E).'),
        38: ex(38, 'D', 'bản giao hưởng viết năm … tuổi (đoạn 8)', '“Mozart did not write it until he was eight.”',
               'Câu chuyện “bốn tuổi” là sai thực tế; Mozart viết khi lên tám → eight (D).'),
        39: ex(39, 'A', 'bản giao hưởng không … (đoạn 8)', '“…this early work received little acclaim and was not performed very often.”',
               'Ít được hoan nghênh, ít được biểu diễn → not popular (A).'),
        40: ex(40, 'G', 'chuyên môn không chỉ là kết quả của đặc điểm … (đoạn 8)', '“…inborn traits may not be the only cause.”',
               'inborn traits = inherited characteristics (G).'),
    }
    reading = [
        {'type': 'h', 'runs': [R('Đọc từng đoạn (tóm tắt tiếng Việt)', b=True)]},
        P(R('(1) ', b=True), R('Câu hỏi: chuyên gia âm nhạc dựa vào “tài năng” bẩm sinh hay luyện tập? Tài năng được định nghĩa là thứ di truyền, nhận ra được sớm. → Q27.')),
        P(R('(2) ', b=True), R('Trẻ em tiếp thu kỹ năng với tốc độ khác nhau; gen và môi trường gắn chặt, khó tách riêng.')),
        P(R('(3) ', b=True), R('Nghiên cứu não: Schlaug thấy vùng planum temporale lớn hơn ở người có tai thính tuyệt đối nhưng chưa rõ nguyên nhân hay hệ quả. → Q28.')),
        P(R('(4) ', b=True), R('Nghiên cứu người chơi violin: vùng điều khiển tay trái to ra nhờ luyện tập. → Q29.')),
        P(R('(5) ', b=True), R('Bằng chứng chống “tài năng”: các học sinh giỏi nhất luyện tập nhiều nhất, bất kể được xếp nhóm tài năng nào. → Q30.')),
        P(R('(6) ', b=True), R('Ericsson: cần khoảng 10.000 giờ luyện tập để thành chuyên gia đẳng cấp thế giới ở bất kỳ lĩnh vực nào. → Q31–Q35.')),
        P(R('(7) ', b=True), R('Lý thuyết 10.000 giờ phù hợp với cách não học (dấu vết thần kinh mạnh hơn). → Q36.')),
        P(R('(8) ', b=True), R('Phản biện bằng ví dụ Mozart: bản giao hưởng đầu tiên viết lúc 8 tuổi, ít được biết đến, cha ông là thầy giỏi nên luyện tập rất nhiều. → Q37–Q40.')),
    ]
    return tier_s('what-makes-a-musical-expert', 18, 'What Makes a Musical Expert?',
                  'ACTUAL TEST VOL 1\\Print\\VOL 1 Test 1_Print version.docx', 27, 40, 1, ans, E, 'Vol 1 Test 1 · Reading Passage 3', reading)


def rome():
    ans = {27: 'D', 28: 'B', 29: 'C', 30: 'B', 31: 'NOT GIVEN', 32: 'YES', 33: 'NOT GIVEN', 34: 'NO', 35: 'YES', 36: 'NO',
           37: 'I', 38: 'H', 39: 'E', 40: 'C'}
    E = {
        27: ex(27, 'D', 'giai đoạn được nhắc ở đoạn 2', '“This generation saw the Roman Empire at its most powerful and prosperous… In the material domain, this generation attained the pinnacle of ancient civilization.”',
               'Pinnacle of ancient civilization trong lĩnh vực vật chất = mức sống của người La Mã đạt đỉnh cao nhất.',
               'A: đoạn không nói về nhập cư. B: khoáng sản của Dacia mang lại của cải, nhưng “export” không được nhắc. C: chinh phục Ả Rập “mang của cải Ấn Độ và Đông Á đổ về”, không phải đưa quân kiểm soát thương mại.'),
        28: ex(28, 'B', 'Ostia được nhắc đến như là…', '“Later excavations have also restored to us the ruins of the city of Ostia, which date in the main from the time when the Emperor Hadrian created this great commercial city.”',
               'Ostia được khai quật và là nguồn bằng chứng khảo cổ (cùng Herculaneum, Pompeii) = “an important area for archaeological research”.',
               'C: Hadrian chỉ “tạo ra” thành phố, không phải sinh ra ở đó. D: không so sánh bố cục với Rome. A: Ostia không được nói là xuất hiện trong văn học.'),
        29: ex(29, 'C', '“Fortune has favoured the historian of this time” ám chỉ…', '“…this generation is the one whose records combine to offer us the most complete picture of Roman life that we possess. We have a profusion of vivid and picturesque descriptions… In addition… an immense fund of archaeological evidence.”',
               'May mắn ở đây là có rất nhiều nguồn tư liệu (văn chương lẫn khảo cổ) = “a wide range of sources is available”.'),
        30: ex(30, 'B', 'so sánh đời sống thành thị và nông thôn (đoạn 4)', '“…a much greater gulf separated the peasant from the townsman of antiquity. So large was the inequality between them…”',
               'Khoảng cách lớn giữa nông dân và dân thành thị = hai lối sống có rất ít điểm chung.'),
        31: ex(31, 'NOT GIVEN', 'chinh phục Ả Rập dẫn đến nhập cư quy mô lớn từ phía đông (đoạn 2)', '“…the conquest of Arabia, which helped to bring the riches of India and East Asia flooding into Rome.”',
               'Bài chỉ nói của cải đổ về Rome, không nói gì về làn sóng nhập cư → NOT GIVEN.',
               '“flooding” (của cải) dễ bị nhầm với dòng người nhập cư.'),
        32: ex(32, 'YES', 'văn chương thời kỳ này cho biết về đời sống La Mã nhiều hơn văn chương Latin sau này (đoạn 3)', '“By a fortunate coincidence - all the more fortunate in that Latin literature was soon to run nearly dry - this generation is the one whose records combine to offer us the most complete picture of Roman life that we possess.”',
               'Văn học Latin sau đó “sắp cạn” (run nearly dry), còn thế hệ này để lại bức tranh hoàn chỉnh nhất → YES.'),
        33: ex(33, 'NOT GIVEN', 'các phát hiện ở Herculaneum và Pompeii cho thấy một số niềm tin về La Mã là sai (đoạn 3)', '“…the ruins of Herculaneum and Pompeii… supply an immense fund of archaeological evidence.”',
               'Bài nói đó là nguồn bằng chứng lớn, nhưng không nói chúng bác bỏ niềm tin nào trước đây → NOT GIVEN.'),
        34: ex(34, 'NO', 'nông dân La Mã hỗ trợ Đế quốc khi bị tấn công (đoạn 4)', '“When the barbarian forces began to invade Roman territory, the peasants decided to fight alongside them.”',
               'Nông dân đứng về phía quân xâm lược (barbarian) chứ không giúp Đế quốc → NO.'),
        35: ex(35, 'YES', 'cư dân nông thôn có cuộc sống vất vả (đoạn 5)', '“The peasant knew nothing but unending labour without profit.”',
               'Lao động không ngừng mà không có lợi nhuận = cuộc sống khó khăn → YES.'),
        36: ex(36, 'NO', 'các cơ sở giải trí chỉ có ở thành Rome (đoạn 5)', '“…unable to enjoy the activities available in even the poorest of cities: the liveliness of the sports field, the warmth of the public baths and the magnificence of public spectacles.”',
               'Ngay cả những thành phố nghèo nhất cũng có sân thể thao, nhà tắm công cộng và các cuộc trình diễn → giải trí không chỉ có ở Rome → NO.'),
        37: ex(37, 'I', 'tác giả cần giới hạn nhiều khía cạnh của … (đoạn 5–6)', 'Cả bài là lời tựa nói về việc tác giả giới hạn thời gian, không gian và chủ thể nghiên cứu: “this history will confine itself…”, “we must choose between them”.',
               '“investigation” (cuộc khảo cứu) là danh từ phù hợp nhất đứng sau “his” và có nghĩa “phạm vi nghiên cứu” (I).'),
        38: ex(38, 'H', 'tập trung vào một … giới hạn trong lịch sử La Mã (đoạn 2)', '“Since a choice of time must necessarily be made, this history will confine itself to studying the generation which was born about the middle of the first century AD…”',
               'A choice of time = một “period” giới hạn (H).'),
        39: ex(39, 'E', 'bộ phận dân cư mà tác giả tập trung vào (đoạn 5)', '“The time which we have chosen to describe day by day is that of those Roman subjects who spent their time exclusively in the town.”',
               'Những người sống hoàn toàn trong thành phố = city-dwellers (E).'),
        40: ex(40, 'C', 'điều góp phần vào cả điểm mạnh lẫn điểm yếu của Rome (đoạn 6)', '“We must also investigate the moral background of thought and sentiment which can help explain both its strength and its weaknesses.”',
               'moral background of thought and sentiment = values (C).'),
    }
    reading = [
        {'type': 'h', 'runs': [R('Đọc từng đoạn (tóm tắt tiếng Việt)', b=True)]},
        P(R('(1) ', b=True), R('Muốn hiểu đời sống La Mã phải nghiên cứu trong một khoảng thời gian xác định vì phong tục thay đổi rất nhanh.')),
        P(R('(2) ', b=True), R('Tác giả chọn thế hệ sinh khoảng giữa thế kỷ 1 SCN, khi Đế quốc hùng mạnh và giàu có nhất (chinh phục Dacia và Ả Rập). → Q27, Q31, Q38.')),
        P(R('(3) ', b=True), R('Thế hệ này có nhiều tư liệu nhất: Martial, Juvenal, Pliny; di tích Herculaneum, Pompeii, Ostia. → Q28, Q29, Q32, Q33.')),
        P(R('(4) ', b=True), R('Phải giới hạn cả về không gian: khoảng cách giữa nông dân và dân thành thị rất lớn; nông dân đứng về phía quân xâm lược. → Q30, Q34.')),
        P(R('(5) ', b=True), R('Dân thành thị hưởng mọi tiện nghi; nông dân chỉ lao động vất vả. Tác giả chọn mô tả người sống trong thành phố Rome. → Q35, Q36, Q39.')),
        P(R('(6) ', b=True), R('Cần dựng lại bối cảnh vật chất, các tầng lớp xã hội và nền tảng tư tưởng, giá trị của Rome. → Q37, Q40.')),
    ]
    return tier_s('looking-at-daily-life-in-ancient-rome', 31, 'Looking at daily life in ancient Rome',
                  'ACTUAL TEST VOL 6\\READING\\TEST 5_Text.docx', 27, 40, 1, ans, E, 'Vol 6 Test 5 · Reading Passage 3', reading,
                  fix=[(' He decided to focus', '. He decided to focus'), (' writer was interested', '. The writer was interested')])


def voynich():
    ans = {27: 'TRUE', 28: 'NOT GIVEN', 29: 'TRUE', 30: 'FALSE', 31: 'D', 32: 'A', 33: 'E', 34: 'C',
           35: 'microscope', 36: 'concepts', 37: 'computer', 38: 'spectral analysis', 39: 'table', 40: 'C'}
    E = {
        27: ex(27, 'TRUE', 'không rõ bản thảo Voynich được viết khi nào (đoạn 1)', '“…containing 240-odd pages of drawings and text of unknown age and authorship.”',
               'unknown age = “it is uncertain when it was written” → TRUE.'),
        28: ex(28, 'NOT GIVEN', 'Voynich tặng bản thảo cho thư viện Beinecke (đoạn 1)', '“…the American book dealer Wilfrid Voynich, who bought the manuscript from a Jesuit college in Italy in 1912.”',
               'Bài chỉ nói ông MUA bản thảo năm 1912; không nói ông tặng cho thư viện Beinecke → NOT GIVEN.'),
        29: ex(29, 'TRUE', 'sự quan tâm vượt ra ngoài giới học giả và chuyên gia giải mã (đoạn 2)', '“…the manuscript has attracted the attention of everyone from amateur dabblers to top codebreakers.”',
               'Từ người chơi nghiệp dư đến chuyên gia hàng đầu → mối quan tâm rộng hơn giới học thuật và chuyên gia → TRUE.'),
        30: ex(30, 'FALSE', 'văn bản chứa chỉ dưới 70 ký hiệu (đoạn 4)', '“…it’s possible to make out more than 70 distinct symbols among the 170,000-character text.”',
               '“more than 70” trái với “just under 70” → FALSE.'),
        31: ex(31, 'D', 'một số từ xuất hiện nhiều lần khiến khó có thể là một ngôn ngữ thật (đoạn 4)', '“Friedman discovered that some words and phrases appeared more often than expected in a standard language, casting doubt on claims that the manuscript concealed a real language.”',
               'Người phát hiện tần suất bất thường là William Friedman → D.'),
        32: ex(32, 'A', 'không như các bí ẩn khác, mọi người có thể tự xem trực tiếp (đoạn 2)', '“‘Most other mysteries involve secondhand reports,’ says Dr Gordon Rugg… ‘But this is one that you can see for yourself.’”',
               'Gordon Rugg nói đây là bí ẩn bạn có thể tự xem = “people can gain direct access” → A.'),
        33: ex(33, 'E', 'tác giả có thể không hoàn toàn tỉnh táo (đoạn 7)', '“Others, such as Churchill, have suggested that the sheer weirdness of the illustrations and text hint at an author who had lost touch with reality.”',
               'lost touch with reality = “may not have been entirely sane” → Rob Churchill (E).'),
        34: ex(34, 'C', 'tác giả có khả năng là người mà Voynich đề xuất (đoạn 3)', '“Voynich himself believed that the manuscript was the work of the 13th century English monk Roger Bacon… In 1921 Voynich’s view that Bacon was the writer appeared to win support from the work of William Newbold.”',
               'Newbold là người ủng hộ quan điểm của Voynich rằng Bacon là tác giả → C.',
               'B (Roger Bacon) là người được đề xuất làm tác giả, không phải người “nghĩ” rằng tác giả là Bacon.'),
        35: ex(35, 'microscope', 'tác giả có thể quan sát tế bào qua … (đoạn 3)', '“…the manuscript proved that Bacon had access to a microscope centuries before they were supposedly first invented.”',
               'Newbold cho rằng Bacon quan sát tế bào sống bằng kính hiển vi → microscope.'),
        36: ex(36, 'concepts', 'ngôn ngữ nhân tạo dựa trên … (đoạn 5)', '“…‘Voynichese’ is some sort of specially created artificial language, whose words are devised from concepts, rather than linguistics.”',
               'Từ ngữ được tạo ra từ khái niệm chứ không từ ngôn ngữ học → concepts.'),
        37: ex(37, 'computer', 'Friedman tin rằng … sẽ tiếp tục mang lại tiến bộ trong giải mã (đoạn 5)', '“…he suspected that major insights would come from using the device that had already transformed codebreaking: the computer.”',
               'the device that had transformed codebreaking = the computer.'),
        38: ex(38, 'spectral analysis', 'Landini dùng một hệ thống gọi là … (đoạn 6)', '“…published the results of his study of the manuscript using a pattern-detecting method called spectral analysis.”',
               'pattern-detecting method = “a system” → spectral analysis.'),
        39: ex(39, 'table', 'lưới giúp chọn nhanh các ký hiệu xuất hiện trong một … (đoạn 7)', '“…a specially constructed grille is used to pick out symbols from a table.”',
               'Lưới chọn ký hiệu từ một bảng → table.'),
        40: ex(40, 'C', 'mục đích chính của người viết', 'Cả bài kể lại các nỗ lực giải mã: Voynich, Newbold, Friedman, Landini, Zandbergen, Rugg…',
               'Mục đích chính là mô tả nhiều nỗ lực giải mã bản thảo = “describe the numerous attempts to decode the manuscript”.',
               'A: bài nói bản thảo chưa được giải mã. B: danh tính tác giả vẫn chưa rõ. D: bài không bàn tới mức độ truyền thông.'),
    }
    reading = [
        {'type': 'h', 'runs': [R('Đọc từng đoạn (tóm tắt tiếng Việt)', b=True)]},
        P(R('(1) ', b=True), R('Thư viện Beinecke (Yale) giữ bản thảo MS408, không rõ tuổi và tác giả; Wilfrid Voynich mua năm 1912. → Q27, Q28.')),
        P(R('(2) ', b=True), R('Từ người nghiệp dư đến chuyên gia giải mã đều quan tâm; ai cũng có thể xem bản thảo. → Q29, Q32.')),
        P(R('(3) ', b=True), R('Voynich cho rằng tác giả là Roger Bacon; Newbold (1921) ủng hộ, nhưng sau đó bị bác bỏ. 1944: nhóm của Friedman bắt đầu phân tích tần suất ký tự. → Q34, Q35.')),
        P(R('(4) ', b=True), R('Khó xác định bảng chữ cái (hơn 70 ký hiệu); có từ lặp nhiều bất thường. → Q30, Q31.')),
        P(R('(5) ', b=True), R('Friedman: có thể là ngôn ngữ nhân tạo dựa trên khái niệm; ông dự đoán máy tính sẽ giúp ích. → Q36, Q37.')),
        P(R('(6) ', b=True), R('Landini (spectral analysis) thấy có từ thật; Zandbergen thấy entropy phù hợp với ngôn ngữ nhân tạo. → Q38.')),
        P(R('(7) ', b=True), R('Rugg tạo ra văn bản giống bản thảo bằng một tấm lưới và bảng ký hiệu, cho thấy có thể làm giả; những người khác (Zandbergen, Churchill) vẫn tranh luận. → Q33, Q39, Q40.')),
    ]
    return tier_s('the-voynich-manuscript', 14, 'The Voynich Manuscript',
                  'ACTUAL TEST VOL 5\\Print\\print TEST 1 VOL 5.docx', 27, 40, 0, ans, E, 'Vol 5 Test 1 · Reading Passage 3', reading,
                  fix=[('about the pleasure from manuscript’s language', 'about the manuscript’s language'),
                       ('Friedman’s hypothesis commands respect', '‘Friedman’s hypothesis commands respect'),
                       ('crypt analytical', 'cryptanalytical'), ('to bear,’ says Rob Churchill, co-author of The Voynich Manuscript, that still', 'to bear,’ says Rob Churchill, co-author of The Voynich Manuscript, ‘but that still'),
                       ('Gabriel Landin ', 'Gabriel Landini '), ('Ren Zandbergen', 'René Zandbergen'), ('Cardano in 1150', 'Cardano in 1550'),
                       (' Other researchers later', '. Other researchers later'), (' He couldn’t find', '. He couldn’t find'),
                       (' Rugg’s conclusion was', '. Rugg’s conclusion was')])


def deaf_to_music():
    ans = {27: 'D', 28: 'B', 29: 'A', 30: 'C', 31: 'B', 32: 'NO', 33: 'NOT GIVEN', 34: 'YES', 35: 'NOT GIVEN',
           36: 'E', 37: 'C', 38: 'D', 39: 'G', 40: 'B'}
    E = {
        27: ex(27, 'D', 'người bị amusia (đoạn A)', '“…people with tone deafness (or ‘amusia’) are unable to sing in tune, they are also unable to discriminate between tones or recognize familiar melodies.”',
               'Họ không hát đúng tông, không phân biệt được cao độ và không nhận ra giai điệu quen thuộc = “several inabilities in regard to music” (D).',
               'A: bài nói rõ amusia bẩm sinh không liên quan đến vấn đề thính giác. C: ngược lại, họ không nhận ra giai điệu quen thuộc.'),
        28: ex(28, 'B', 'tác giả làm gì ở đoạn B', '“According to the research of Dr. Isabelle Peretz… amusics perform significantly worse at singing and tapping a rhythm along with a melody than do non-amusics.”',
               'Đoạn B tóm tắt các phát hiện trong nghiên cứu của Peretz về người amusia = “summarising some findings” (B).',
               'A: đoạn B không giải thích nguyên nhân. C, D: không có ý so sánh hay nói họ bị thiệt thòi.'),
        29: ex(29, 'A', 'quan hệ giữa ngôn ngữ và âm nhạc (đoạn C)', '“People with brain damage in areas critical to language are often still able to sing, despite being unable to communicate through speech.”',
               'Người không nói được vẫn hát được = “People who are unable to speak can sometimes sing” (A).',
               'B: bài nói hai khả năng độc lập nhau. C: bài nói người nói tiếng có thanh điệu không gặp khó khăn phân biệt từ, không nói họ “hiếm khi” bị amusia. D: bài nói họ vẫn nhận ra người nói qua giọng.'),
        30: ex(30, 'C', 'điều hầu hết người amusia làm được (đoạn C)', '“Amusics are also successful most of the time at detecting the mood of a melody…”',
               'Phát hiện được tâm trạng của giai điệu = phân biệt giai điệu buồn và vui (C).',
               'B, D: người amusia không nhận ra giai điệu quen thuộc và không nhận ra nốt lạc tông.'),
        31: ex(31, 'B', 'tác giả làm gì ở đoạn D', '“Recent work has been focused on locating the part of the brain that is responsible for amusia… New studies, however, have suggested that the deficits in amusics are located outside the auditory cortex.”',
               'Đoạn D điểm lại tiến triển trong việc xác định vùng não liên quan = “outlining progress in understanding the brains of amusics” (B).',
               'A: bài nói tổn thương nằm NGOÀI vỏ thính giác. C: không “chứng minh”. D: không bàn về độ khó của nghiên cứu thính giác.'),
        32: ex(32, 'NO', 'nghiên cứu của Peretz cho rằng amusia là rối loạn có sức thuyết phục (đoạn E)', '“Looking only at the research of Peretz… it would appear that amusia is some sort of disorder. As a student of neurobiology, however, I am skeptical.”',
               'Tác giả công nhận các nghiên cứu là hợp lệ nhưng nghi ngờ kết luận “rối loạn”, nên không thấy nó thuyết phục → NO.',
               'Dễ chọn YES vì tác giả nói “studies … are legitimate”; nhưng ý chính là “however, I am skeptical”.'),
        33: ex(33, 'NOT GIVEN', 'người có năng khiếu âm nhạc hạnh phúc hơn người không có', 'Cả bài không so sánh mức độ hạnh phúc của hai nhóm.',
               'Không có thông tin nào nói về sự hạnh phúc của người có hoặc không có khả năng âm nhạc.'),
        34: ex(34, 'YES', 'không phù hợp khi coi amusia là một rối loạn thực sự (đoạn G)', '“Comparing this ‘disorder’ to learning disorders like a specific language impairment seems to be going too far.”',
               'Tác giả cho rằng gọi amusia là “disorder” như các rối loạn học tập là đi quá xa = “inappropriate to consider it a real disorder” → YES.'),
        35: ex(35, 'NOT GIVEN', 'người amusia thường viết tay xấu (đoạn G)', '“…it is no more a disability than having poor fashion sense or bad handwriting.”',
               'Chữ viết tay xấu chỉ được nhắc như một ví dụ so sánh; bài không nói người amusia thường viết tay xấu.',
               'Từ “bad handwriting” có trong bài nên dễ chọn YES, nhưng quan hệ “người amusia → viết tay xấu” không được đưa ra.'),
        36: ex(36, 'E', 'nguyên nhân khiến một số người sinh ra đã bị amusia (đoạn A)', '“…research has been undertaken in an attempt to discover the cause of congenital amusia (when people are born with the condition)…”',
               'Người ta vẫn đang nghiên cứu để tìm nguyên nhân = “not yet well understood” (E).'),
        37: ex(37, 'C', 'một khó khăn của người amusia (đoạn B)', '“…amusics perform significantly worse at singing and tapping a rhythm along with a melody than do non-amusics.”',
               'Gõ nhịp theo giai điệu kém = “an inability to follow the beat of music” (C).'),
        38: ex(38, 'D', 'phân biệt ý nghĩa trong lời nói (đoạn C)', '“The linguistic cues inherent in speech make discrimination of meaning much easier for amusics.”',
               'Dễ dàng hơn nhiều → với họ không phải vấn đề = “not a problem” (D).',
               'A: bài nói họ không gặp khó khăn phân biệt ngữ điệu trong lời nói.'),
        39: ex(39, 'G', 'phản ứng nhất định trong não người amusia (đoạn D)', '“…when changes in tones are large, their brains overreact, showing twice as much activity on the right side of the brain as a normal brain…”',
               'Hoạt động gấp đôi não bình thường = “more marked than with other people” (G).'),
        40: ex(40, 'B', 'khả năng âm nhạc ở hầu hết các nền văn hoá (đoạn F)', '“Musical ability is culturally valued, and may have been a factor in survival at one point in human history…”',
               '“culturally valued” = “considered to be desirable” (B).'),
    }
    reading = [
        {'type': 'h', 'runs': [R('Đọc từng đoạn (tóm tắt tiếng Việt)', b=True)]},
        P(R('(A) ', b=True), R('Nhạc là bản năng của con người nhưng năng lực rất khác nhau; có người “điếc nhạc” (amusia) – không hát đúng, không phân biệt cao độ, không nhận ra giai điệu quen; amusia bẩm sinh không do tổn thương não hay vấn đề thính giác. → Q27, Q36.')),
        P(R('(B) ', b=True), R('Theo Peretz, amusia phức tạp hơn việc không phân biệt cao độ: không nghe ra nốt lạc tông, hát và gõ nhịp kém. → Q28, Q37.')),
        P(R('(C) ', b=True), R('Amusia đặc thù cho âm nhạc: ngôn ngữ và âm nhạc độc lập nhau; người amusia vẫn nhận ra cảm xúc giai điệu, giọng người nói và âm thanh môi trường. → Q29, Q30, Q38.')),
        P(R('(D) ', b=True), R('Nghiên cứu mới cho thấy khiếm khuyết nằm ngoài vỏ thính giác, ở khâu xử lý giai điệu cấp cao hơn. → Q31, Q39.')),
        P(R('(E) ', b=True), R('Tác giả (sinh viên sinh học thần kinh) nghi ngờ amusia là “rối loạn”; mọi đặc điểm đều nằm trên một dải liên tục. → Q32.')),
        P(R('(F) ', b=True), R('Khả năng âm nhạc được đề cao về văn hoá nhưng ngày nay có lẽ không còn được chọn lọc tiến hoá. → Q40.')),
        P(R('(G) ', b=True), R('Chưa nên coi amusia là khuyết tật nếu chưa chứng minh nó gây bất lợi. → Q34, Q35.')),
    ]
    return tier_s('when-people-are-deaf-to-music', 17, 'When people are ‘deaf’ to music',
                  'ACTUAL TEST VOL 3\\TEST 7 VOL 3_checked.docx', 27, 40, 0, ans, E, 'Vol 3 Test 7 · Reading Passage 3', reading,
                  fix=[('Isabelie', 'Isabelle'), ('Montreat', 'Montreal')], force={27: 'mcq'})


def class_size():
    ans = {27: 'D', 28: 'F', 29: 'A', 30: 'C', 31: 'D', 32: 'A', 33: 'A', 34: 'B', 35: 'C', 36: 'A', 37: 'C', 38: 'A', 39: 'B', 40: 'A'}
    E = {
        27: ex(27, 'D', 'chỉ trích chi tiết về phương pháp của một dự án', '“Eric Hanushek of Stanford, however, criticises some of STAR’s key conclusions… STAR failed to ensure good randomisation of teacher and student assignments.”',
               'Đoạn D nêu hàng loạt chỉ trích phương pháp của dự án STAR: không chứng minh được lợi ích kéo dài, quá nhiều học sinh chuyển lớp, phân ngẫu nhiên chưa tốt.'),
        28: ex(28, 'F', 'so sánh dữ liệu từ các dự án giảm sĩ số lớp', '“Analysts have studied the results of first-grade students in these schools and similar first-grade students elsewhere and found the results accord with those from STAR.”',
               'Đoạn F so sánh kết quả của SAGE với STAR và đối chiếu với cách làm của California.'),
        29: ex(29, 'A', 'mức độ quan tâm của công chúng đến việc giảm sĩ số lớp', '“Class-size reduction… has lately gone from being a subject of primary academic interest to a policy juggernaut with over twenty states aiming at decreasing class sizes.”',
               'Đoạn A cho thấy vấn đề đã trở thành chính sách được hơn 20 bang theo đuổi = mức quan tâm rất lớn.'),
        30: ex(30, 'C', 'biện pháp bảo vệ tính hợp lệ của dự án', '“Students entering kindergarten were randomly assigned… To ensure that teaching quality did not differ, teachers were randomly assigned to small and regular-size classrooms.”',
               'Đoạn C mô tả việc phân ngẫu nhiên học sinh và giáo viên để đảm bảo kết quả đáng tin.'),
        31: ex(31, 'D', 'lý do thành phần lớp thay đổi trong dự án', '“…during the study too many children moved from regular to small classes, probably because school personnel caved in to parent demands.”',
               'Đoạn D giải thích: nhà trường nhượng bộ yêu cầu của phụ huynh nên nhiều trẻ chuyển sang lớp nhỏ.'),
        32: ex(32, 'A', 'thành phần mỗi lớp để cho ngẫu nhiên', '“Students entering kindergarten were randomly assigned to one of three kinds of classes…”',
               'STAR phân học sinh vào lớp bằng ngẫu nhiên = “left to chance” (A).'),
        33: ex(33, 'A', 'tuyên bố cải thiện lâu dài', '“…this advantage persisted even after students returned to larger classes.”',
               'Các nhà nghiên cứu STAR khẳng định lợi thế vẫn còn sau khi học sinh trở lại lớp lớn (A).'),
        34: ex(34, 'B', 'kết quả tương tự ở mọi nhóm xã hội', '“…the effect did not vary for students of different backgrounds.”',
               'Ở California, hiệu quả không khác nhau giữa các nhóm xuất thân (B).'),
        35: ex(35, 'C', 'dự án là bước chuẩn bị cho nghiên cứu toàn diện hơn', '“Wisconsin’s… SAGE was a five-year pilot study to do some of the groundwork for a major project.”',
               'SAGE là nghiên cứu thí điểm, đặt nền móng cho dự án lớn (C).'),
        36: ex(36, 'A', 'nhiều loại lớp học khác nhau', '“…a small class of 13 to 17 students, a regular-size class of 22 to 26 or a regular-size class with both a teacher and a full-time teacher’s aide.”',
               'STAR dùng ba loại lớp (A).'),
        37: ex(37, 'C', 'nhóm trường đặc biệt được chọn', '“…targeting schools at which 30% of the students were below poverty level, compared with California’s across-the-board approach.”',
               'SAGE chỉ nhắm vào các trường có nhiều học sinh nghèo, khác với cách áp dụng đại trà của California (C).'),
        38: ex(38, 'A', 'dùng trợ giảng trong dự án', '“…a regular-size class with both a teacher and a full-time teacher’s aide.”',
               'Một loại lớp của STAR có thêm trợ giảng toàn thời gian (A).'),
        39: ex(39, 'B', 'dự án làm trầm trọng thêm vấn đề sẵn có', '“This is exacerbating the disparity in resources available to rich and poor schools in California…”',
               'Chương trình California làm tăng chênh lệch nguồn lực giữa trường giàu và nghèo (B).'),
        40: ex(40, 'A', 'một số nhóm học sinh được xác định là hưởng lợi', '“They also found that the effect was stronger for black and Hispanic minority groups…”',
               'STAR xác định học sinh da đen và gốc Tây Ban Nha hưởng lợi nhiều hơn (A).'),
    }
    reading = [
        {'type': 'h', 'runs': [R('Đọc từng đoạn (tóm tắt tiếng Việt)', b=True)]},
        P(R('(A) ', b=True), R('Giảm sĩ số lớp đơn giản, hấp dẫn, không gây tranh cãi như kiểm tra giáo viên; từ đề tài học thuật đã thành chính sách của hơn 20 bang. → Q29.')),
        P(R('(B) ', b=True), R('Dữ liệu sẵn có cho thấy sĩ số giảm nhưng điểm thi không cải thiện, song khó kết luận vì nhiều yếu tố nhiễu (tỷ lệ bỏ học, hoàn cảnh gia đình…).')),
        P(R('(C) ', b=True), R('Dự án STAR ở Tennessee: học sinh và giáo viên được phân ngẫu nhiên vào ba loại lớp. → Q30, Q32, Q36, Q38.')),
        P(R('(D) ', b=True), R('Kết quả STAR: lợi ích kéo dài, mạnh hơn với nhóm thiểu số; Hanushek phê bình phương pháp. → Q27, Q31, Q33, Q40.')),
        P(R('(E) ', b=True), R('California: chương trình lớn nhất nhưng thiếu giáo viên, làm tăng chênh lệch giàu nghèo; vẫn có lợi thế, không khác biệt theo nền tảng. → Q34, Q39.')),
        P(R('(F) ', b=True), R('SAGE (Wisconsin): thí điểm, nhắm vào trường nghèo; kết quả phù hợp với STAR; kết luận cần có thông tin vững trước khi quyết định chính sách. → Q28, Q35, Q37.')),
    ]
    return tier_s('does-class-size-matter', 22, 'Does Class Size Matter?',
                  'ACTUAL TEST VOL 7\\READING\\Reading Test 2.docx', 27, 40, 0, ans, E, 'Vol 7 Test 2 · Reading Passage 3', reading,
                  fix=[('he level of public', 'the level of public')])


def tuatara():
    ans = {27: 'C', 28: 'B', 29: 'B', 30: 'D', 31: 'D', 32: 'YES', 33: 'YES', 34: 'NOT GIVEN', 35: 'NO',
           36: 'B', 37: 'G', 38: 'D', 39: 'F', 40: 'H'}
    E = {
        27: ex(27, 'C', 'điều được nói về những người châu Âu đến năm 1769 (đoạn 2)', '“The naturalists who came with the explorers disregarded the tuatara, though it is improbable none were seen.”',
               '“disregarded the tuatara” = không để ý/không quan tâm đến tuatara → “They had no interest in the tuatara”.',
               'A: họ thấy hai hòn đảo lớn (không phải một). B: bài không nói họ không đến để nghiên cứu tự nhiên (họ đi cùng các nhà tự nhiên học). D: mẫu vật chỉ đến Bảo tàng Anh “several decades later”, không phải do những người này gửi.'),
        28: ex(28, 'B', 'điều được nói về Albert Gunther (đoạn 2)', '“He and his contemporaries were products of their age, strongly influenced by Charles Darwin’s theory…”',
               '“products of their age” = tiêu biểu cho thế hệ của ông → “He was typical of his generation of scientists”.',
               'C ngược lại: Gunther chịu ảnh hưởng mạnh của thuyết Darwin. D ngược lại: ông chỉ nhận xét “en passant” rằng tuatara có thể tuyệt chủng và không tỏ ra lo ngại.'),
        29: ex(29, 'B', 'Gunther nghĩ gì về chuột ở New Zealand (đoạn 3)', '“…New Zealand has two species of rat… Gunther failed to recognise the distinction, believing all rats to be a relatively recent introduction.”',
               'Gunther không nhận ra có HAI loài chuột, nên ông cho rằng chỉ có một loài → “There was one species of rat”.',
               'A: ông ghi nhận chuột là kẻ săn tuatara. C: ông cho rằng chuột mới du nhập gần đây. D không được nói tới.'),
        30: ex(30, 'D', 'kết luận của Ian Crook (đoạn 4)', '“Tuatara thrive on offshore islands with no rats. Tuatara never survived on islands with ship’s rats… populations of tuatara occur with the kiore… should not be seen… as evidence that tuatara and kiore can coexist.”',
               'Tổng hợp các phát hiện: tuatara chỉ phát triển ở đảo không có chuột → chuột và tuatara không thể sống chung = “Rats and tuatara cannot live together”.'),
        31: ex(31, 'D', 'kết quả nghiên cứu của Richard Holdaway (đoạn 5)', '“…kiore probably arrived about 1800 years ago, although the human population of New Zealand is thought to be no older than 800 years… tuatara and many other species were already rare or extinct when permanent human inhabitants—the Maori—arrived.”',
               'Chuột kiore đến trước khi có người định cư và đã gây tuyệt chủng nhiều loài → “Rats caused extinctions before any humans settled”.',
               'A: bài nói người Maori đến khoảng 1300, nhưng đó không phải phát hiện của Holdaway. B: người Polynesia đến thăm “but did not settle”.'),
        32: ex(32, 'YES', 'nghiên cứu hiện có ủng hộ giả thuyết của Holdaway nhưng chưa được chứng minh (đoạn 5)', '“This hypothesis is still being debated, but the evidence continues to accumulate in its favour.”',
               '“still being debated” = chưa được chứng minh; “evidence continues to accumulate in its favour” = nghiên cứu ủng hộ giả thuyết → YES.'),
        33: ex(33, 'YES', 'ngày nay có thể tiêu diệt hoàn toàn quần thể chuột trên một đảo nhỏ (đoạn 6)', '“Eradication of rats from any given environment was believed to be virtually impossible until about 1980, but since then has become routine.”',
               '“has become routine” = việc diệt chuột khỏi một môi trường đã trở thành thường lệ, tức là làm được → YES.'),
        34: ex(34, 'NOT GIVEN', 'Crook là người đầu tiên nhận ra tiềm năng của đảo ngoài khơi làm nơi trú ẩn', 'Bài chỉ nói các đảo mới sạch chuột nay là nơi trú ẩn (đoạn 6) và Crook công bố nghiên cứu năm 1973 (đoạn 4).',
               'Không có thông tin nào cho biết ai là người đầu tiên nhận ra tiềm năng này → NOT GIVEN.',
               'Đừng suy ra “first” chỉ vì Crook là người nghiên cứu sau Gunther.'),
        35: ex(35, 'NO', 'số lượng tuatara vẫn tiếp tục giảm (đoạn 6)', '“…for the first time in 1800 years the decline has been reversed.”',
               'Sự suy giảm đã được đảo ngược → số lượng KHÔNG còn tiếp tục giảm → NO.'),
        36: ex(36, 'B', 'kết quả quan trọng nhất là nó giải phóng … của chúng ta (đoạn 7)', '“…the truly significant outcome of this research is that it liberates the imagination.”',
               '“liberates the imagination” = “frees our imagination” → B (imagination).'),
        37: ex(37, 'G', 'có nên đưa … trở lại các dòng sông trên đất liền không (đoạn 7)', '“…mainland aquatic islands where we can once again establish those species of indigenous fish that used to live in our rivers?”',
               '“indigenous fish” = “native fish” → G.'),
        38: ex(38, 'D', 'giữa chuột và … có nhiều điểm giống nhau (đoạn 7)', '“Our rivers… are full of surrogate rats, in the form of introduced species of fish called trout.”',
               '“surrogate rats… trout” → cá hồi trout giống chuột ở chỗ là loài du nhập thay thế hệ động vật bản địa → D (trout).'),
        39: ex(39, 'F', 'con cái chúng ta sẽ tin vào sự … của các loài (đoạn 8)', '“Conservation is thus not primarily about the past but about imagining and then creating the future…”',
               'Bảo tồn là tái tạo/khôi phục lại tương lai → “restoration” (F) của các loài.'),
        40: ex(40, 'H', 'thế hệ chúng ta từ chối chấp nhận … (đoạn 8)', '“Just as we now no longer tolerate extinction…”',
               '“no longer tolerate extinction” = “refuses to accept extinction” → H.'),
    }
    reading = [
        {'type': 'h', 'runs': [R('Đọc từng đoạn (tóm tắt tiếng Việt)', b=True)]},
        P(R('(1) ', b=True), R('Tuatara là biểu tượng của New Zealand, có từ thời khủng long; người dân chấp nhận cần bảo tồn tích cực.')),
        P(R('(2) ', b=True), R('Năm 1769 các nhà tự nhiên học lờ tuatara; Albert Gunther (1876) nhận ra nó kỳ lạ nhưng không lo ngại nó tuyệt chủng — là sản phẩm của thời đại ảnh hưởng bởi Darwin. → Q27, Q28.')),
        P(R('(3) ', b=True), R('Gunther ghi nhận chuột là kẻ săn tuatara nhưng không biết có hai loài chuột (chuột tàu và kiore). → Q29.')),
        P(R('(4) ', b=True), R('Ian Crook (1973): tuatara sống tốt trên đảo không chuột, không tồn tại ở đảo có chuột tàu; quần thể nhỏ cùng kiore chỉ là tuyệt chủng đang diễn ra. → Q30.')),
        P(R('(5) ', b=True), R('Holdaway: kiore đến khoảng 1800 năm trước, do người Polynesia ghé thăm mang theo, gây tuyệt chủng 1000–3000 loài trước khi người Maori định cư (1300). → Q31, Q32.')),
        P(R('(6) ', b=True), R('Từ ~1980 diệt chuột trở thành thường lệ; các đảo sạch chuột là nơi trú ẩn; 1995 đưa 68 con tuatara lên đảo Ti; lần đầu sau 1800 năm đà suy giảm đã bị đảo ngược. → Q33–Q35.')),
        P(R('(7) ', b=True), R('Ý nghĩa lớn nhất: giải phóng trí tưởng tượng — loại bỏ cả loài du nhập phi thú (cá hồi trout) khỏi sông, phục hồi cá bản địa. → Q36–Q38.')),
        P(R('(8) ', b=True), R('Bảo tồn không chỉ về quá khứ mà là tưởng tượng rồi tạo ra tương lai; tuatara từng có khắp New Zealand 80 triệu năm. → Q39, Q40.')),
    ]
    return tier_s('the-tuatara-past-and-future', 10, 'The tuatara past and future', 'dol/tuatara', 27, 40, 0, ans, E,
                  'Real Test 2026 Q3 Test 3 · Reading Passage 3', reading, force={27: 'mcq', 36: 'bank'},
                  shown_title='The tuatara—past and future')


def science_filmmaking():
    ans = {27: 'NOT GIVEN', 28: 'TRUE', 29: 'NOT GIVEN', 30: 'FALSE', 31: 'FALSE',
           32: 'reflection', 33: ['computerized tomography', 'computerised tomography'], 34: 'radiation',
           35: ['three-dimensional map', 'map'], 36: 'algorithms',
           37: ['opaque and flat', 'opaque', 'fully opaque', 'opaque/flat'], 38: 'astrophysics',
           39: ['light reflection', 'fine details of light reflection'],
           40: ['specular and diffuse', 'diffuse and specular', 'specular and diffuse reflection', 'diffuse and specular reflection']}
    E = {
        27: ex(27, 'NOT GIVEN', 'Giải Oscar năm 2004 là giải đầu tiên từng trao cho thành tựu CGI (đoạn 1)', '“In 2004 a notable event took place… researchers from Stanford University in the USA were awarded an Oscar.”',
               'Bài chỉ nói nhóm Stanford nhận Oscar năm 2004; không nói đây có phải lần đầu tiên một giải thưởng được trao cho CGI hay không → NOT GIVEN.',
               '“Notable event” không có nghĩa là “first ever”.'),
        28: ex(28, 'TRUE', 'CGI hiệu quả hơn khi thay đổi diện mạo diễn viên ở cảnh rộng so với cận cảnh (đoạn 1)', '“…this effect only works well if the modified actors are not shown in extreme close-up shots.”',
               'Hiệu ứng chỉ tốt khi KHÔNG quay cận cảnh = hiệu quả hơn ở cảnh rộng → TRUE.'),
        29: ex(29, 'NOT GIVEN', 'nhóm của Marschner là nhóm đầu tiên nhận ra da người trong mờ (đoạn 1)', '“They identified that one of the key problems… is that CGI often treats skin as opaque and flat, whereas real skin is translucent…”',
               'Bài nói họ “identified” vấn đề này nhưng không nói họ là người đầu tiên → NOT GIVEN.'),
        30: ex(30, 'FALSE', 'nguyên lý toán học của subsurface scattering ban đầu được phát triển cho làm phim (đoạn 2)', '“…based on mathematical concepts that date back decades to their use in astrophysics.”',
               'Các khái niệm toán học vốn xuất phát từ thiên văn vật lý (astrophysics), không phải từ làm phim → FALSE.'),
        31: ex(31, 'FALSE', 'mọi công ty hiệu ứng hình ảnh lớn đều dùng kỹ thuật mới trước khi nghiên cứu được công bố (đoạn 2)', '“…within two years of their research being published, every major visual effects company had adopted it…”',
               'Họ áp dụng SAU khi nghiên cứu được công bố (trong vòng hai năm), không phải trước → FALSE.'),
        32: ex(32, 'reflection', 'họ muốn cải thiện cách … ánh sáng được thể hiện (đoạn 3)', '“…believing that the fine details of light reflection still were not reproduced convincingly.”',
               '“light reflection” → chỗ trống là danh từ “reflection”.'),
        33: ex(33, 'computerized tomography', 'họ dùng …, một phương pháp y khoa (đoạn 3)', '“…Marschner’s team used computerized tomography, a medical imaging technique…”',
               'Cụm hai từ: “computerized tomography” (chấp nhận cả “computerised tomography”).'),
        34: ex(34, 'radiation', 'kỹ thuật này dùng … để tạo ảnh ghép từ nhiều góc (đoạn 3)', '“Like traditional X-rays, it uses radiation, but instead of producing a single photographic exposure, it combines images taken from multiple angles…”',
               'Chỗ trống = “radiation”.'),
        35: ex(35, 'three-dimensional map', 'dữ liệu dùng để tạo một … chi tiết của cấu trúc vật liệu (đoạn 4)', '“This advanced imaging provided a highly detailed, three-dimensional map of the microstructure of various materials.”',
               'Cụm trong bài là “three-dimensional map”; chỉ “map” cũng được chấp nhận vì “detailed ___ of material structures” cần danh từ.'),
        36: ex(36, 'algorithms', 'nhóm tạo ra … để mô phỏng sự tương tác của ánh sáng (đoạn 4)', '“…the researchers could develop new algorithms that accurately simulate how light interacts…”',
               'Chỗ trống = “algorithms”.'),
        37: ex(37, 'opaque and flat', 'hệ thống CGI đời đầu đã giả định sai điều gì về da người (đoạn 1)', '“…CGI often treats skin as opaque and flat (two-dimensional), whereas real skin is translucent…” và “Earlier CGI systems that assumed skin was fully opaque…”',
               'Trả lời “opaque and flat” (ba từ) hoặc “opaque”/“fully opaque”.'),
        38: ex(38, 'astrophysics', 'lĩnh vực khoa học nào cung cấp khái niệm toán học ban đầu (đoạn 2)', '“…mathematical concepts that date back decades to their use in astrophysics.”',
               'Câu hỏi về “scientific field” → “astrophysics”.'),
        39: ex(39, 'light reflection', 'vấn đề thị giác cụ thể nhóm giải quyết sau khi thắng Oscar (đoạn 3)', '“…believing that the fine details of light reflection still were not reproduced convincingly.”',
               'Vấn đề cụ thể là các chi tiết nhỏ của sự phản xạ ánh sáng → “light reflection”.'),
        40: ex(40, 'specular and diffuse', 'hai loại phản xạ mà công trình sau này tập trung mô phỏng (đoạn 4)', '“…replicating the phenomenon of specular reflection… and diffuse reflection…”',
               'Hai loại: specular và diffuse (thứ tự nào cũng được).'),
    }
    reading = [
        {'type': 'h', 'runs': [R('Đọc từng đoạn (tóm tắt tiếng Việt)', b=True)]},
        P(R('(1) ', b=True), R('2004: nhóm Stanford của Steve Marschner nhận Oscar; CGI có thể làm diễn viên trẻ/già hơn nhưng khó với cận cảnh vì da và vải khó tái tạo; vấn đề chính là CGI coi da đục và phẳng. → Q27–Q29, Q37.')),
        P(R('(2) ', b=True), R('Hệ thống mô phỏng độ trong mờ của da (subsurface scattering), dựa trên toán học từ thiên văn vật lý; trong 2 năm mọi hãng VFX lớn đều dùng. → Q30, Q31, Q38.')),
        P(R('(3) ', b=True), R('Sau giải, nhóm tiếp tục cải thiện sự phản xạ ánh sáng, dùng chụp cắt lớp vi tính (tia bức xạ, ghép ảnh nhiều góc). → Q32–Q34, Q39.')),
        P(R('(4) ', b=True), R('Bản đồ 3D vi cấu trúc → thuật toán mô phỏng ánh sáng; phản xạ gương (specular) và khuếch tán (diffuse). → Q35, Q36, Q40.')),
    ]
    return tier_s('science-and-filmmaking', 11, 'Science and Filmmaking', 'dol/film', 27, 40, 1, ans, E,
                  'Real Test 2026 Q3 Test 2 · Reading Passage 3', reading)


def strizic():
    ans = {27: 'A', 28: 'D', 29: 'B', 30: 'C', 31: 'F', 32: 'E', 33: 'NO', 34: 'YES', 35: 'NOT GIVEN', 36: 'NO',
           37: 'NO', 38: 'A', 39: 'C', 40: 'D'}
    E = {
        27: ex(27, 'A', 'người cùng Strizic làm một cuốn sách về Melbourne (đoạn 2)', '“…his partnership with the critic and historian David Saunders, with whom he produced Melbourne: A Portrait in 1960.”',
               'Cuốn sách về Melbourne là Melbourne: A Portrait, làm cùng David Saunders → A.'),
        28: ex(28, 'D', 'người biên tập cuốn Involvement (đoạn 6)', '“…Involvement (1968), a limited-edition art book edited by Andrew Grimwade.”',
               '“edited by Andrew Grimwade” → D.'),
        29: ex(29, 'B', 'người thiết kế bìa Melbourne: A Portrait (đoạn 2)', '“The book’s bright and cheerful cover, designed by Leonard French…”',
               '“cover, designed by Leonard French” → B.'),
        30: ex(30, 'C', 'cách thể hiện thành phố trong sách đã truyền cảm hứng cho Melbourne: A Portrait (đoạn 3)', '“…the idea for Melbourne: A Portrait had been shaped by his father’s earlier work… Strizic deliberately sought to emulate this contemplative approach.”',
               'Ý tưởng của cuốn sách chịu ảnh hưởng từ tác phẩm của cha ông → C (Strizic’s father).'),
        31: ex(31, 'F', 'người cộng tác để kết hợp “photochrome” với ảnh hồng ngoại (đoạn 8)', '“…his collaboration with Stanislav Ostoja-Kotkowski in 1970 on a twelve-metre mural… which merged infrared photography with Strizic’s experimental prints.”',
               'Bức tranh tường 1970 kết hợp ảnh hồng ngoại với các bản in thử nghiệm của Strizic → F.'),
        32: ex(32, 'E', 'người viết phần văn bản nhằm đặt sự hợp tác vào khung văn hóa rộng hơn (đoạn 6)', '“The accompanying text, written by Geoffrey Dutton, sought to place the collaboration in a grand cultural framework.”',
               '“provided the written material” = “accompanying text, written by”; “broader cultural significance” = “grand cultural framework” → E.'),
        33: ex(33, 'NO', '2000 Weeks và photo-roman đi kèm thành công với công chúng (đoạn 5)', '“…it failed at the box office, and Strizic’s book met a similar fate.”',
               'Phim thất bại phòng vé và cuốn sách cũng chịu số phận tương tự → NO.'),
        34: ex(34, 'YES', 'chân dung của Strizic trong Involvement được trưng bày tại Phòng tranh quốc gia Victoria năm 1968 (đoạn 6)', '“These images were exhibited in 1968 at the National Gallery of Victoria under the title Some Australian Personalities…”',
               '“These images” chỉ các bức chân dung trong Involvement → YES.'),
        35: ex(35, 'NOT GIVEN', 'Strizic là một trong những người đầu tiên ghi lại tác phẩm Sculptron (đoạn 7)', '“…producing the only surviving photographic record of Bilu’s interactive electronic work Sculptron (1967).”',
               'Bài nói ông tạo ra bản ghi hình ảnh duy nhất còn tồn tại, nhưng không nói ông có phải một trong những người đầu tiên ghi lại hay không → NOT GIVEN.'),
        36: ex(36, 'NO', 'bức tranh tường Ciba-Geigy được làm hoàn toàn từ ảnh hồng ngoại (đoạn 8)', '“…a twelve-metre mural… which merged infrared photography with Strizic’s experimental prints.”',
               'Bức tranh kết hợp ảnh hồng ngoại VỚI các bản in thử nghiệm, không phải “entirely” hồng ngoại → NO.'),
        37: ex(37, 'NO', 'Strizic chỉ được nhớ đến như một nhiếp ảnh gia hoài cổ về Melbourne (đoạn cuối)', '“Yet such a label oversimplifies his contribution.”',
               'Tác giả phản đối cách gọi này vì nó đơn giản hóa → NO (từ “solely” là bẫy).'),
        38: ex(38, 'A', 'Melbourne: A Portrait nhận giải Sách của năm (đoạn 2)', '“In 1961 it was awarded Book of the Year…”', '→ 1961 (A).'),
        39: ex(39, 'C', 'Strizic cộng tác với Robin Boyd trong Living in Australia (đoạn 9)', '“A notable example was his collaboration with Stanislav Ostoja-Kotkowski in 1970… That same year, Strizic worked with… Robin Boyd on Living in Australia…”',
               '“That same year” = 1970 (năm của bức tranh tường ở đoạn trước) → C.',
               '1968 là năm Involvement; 1988 là triển lãm — dễ nhầm nếu không nối “that same year” với 1970.'),
        40: ex(40, 'D', 'Strizic xem lại tư liệu ảnh Melbourne đầu tiên cho một cuộc triển lãm (đoạn 9)', '“In 1988 he returned to his earliest negatives of Melbourne, staging an exhibition…”', '→ 1988 (D).'),
    }
    reading = [
        {'type': 'h', 'runs': [R('Đọc từng đoạn (tóm tắt tiếng Việt)', b=True)]},
        P(R('(1) ', b=True), R('Strizic là nhiếp ảnh gia di cư châu Âu cuối cùng của thế hệ sau Thế chiến II; sự nghiệp đa dạng: nhiều phong cách, in ấn mới, thiết kế sách, tranh tường, giảng dạy.')),
        P(R('(2) ', b=True), R('Từ Zagreb đến Melbourne (1950); cùng David Saunders làm Melbourne: A Portrait (1960), in offset, bìa của Leonard French, Sách của năm 1961. → Q27, Q29, Q38.')),
        P(R('(3) ', b=True), R('Ý tưởng sách chịu ảnh hưởng từ cuốn Light and Shade của cha ông. → Q30.')),
        P(R('(4) ', b=True), R('Thập niên 60–70: chụp ngược sáng, bóng đổ; cuối 70 các bản in màu thử nghiệm làm Melbourne như ảo giác.')),
        P(R('(5) ', b=True), R('Sun Books, 2000 Weeks (photo-roman) thất bại. → Q33.')),
        P(R('(6) ', b=True), R('Involvement (1968): biên tập Andrew Grimwade, văn bản Geoffrey Dutton; thiết kế kém nhưng chân dung được triển lãm 1968. → Q28, Q32, Q34.')),
        P(R('(7) ', b=True), R('Cộng tác với Krimper, John Davis, Asher Bilu (Sculptron). → Q35.')),
        P(R('(8) ', b=True), R('Tranh tường 1970 với Ostoja-Kotkowski. → Q31, Q36.')),
        P(R('(9) ', b=True), R('Living in Australia với Robin Boyd (cùng năm 1970), giảng dạy, triển lãm 1988. → Q39, Q40.')),
        P(R('(10) ', b=True), R('Nhãn “nhà biên niên hoài cổ” là đơn giản hóa; ông xứng đáng vị trí quan trọng trong văn hóa thị giác Úc. → Q37.')),
    ]
    return tier_s('mark-strizic-a-career-of-an-australian-photographer', 15, 'Mark Strizic: The career of an Australian photographer',
                  'dol/strizic', 27, 40, 0, ans, E, 'Real Test 2026 Q3 Test 1 · Reading Passage 3', reading,
                  shown_title='Mark Strizic: A career of an Australian photographer', retitle={27: 'List of People', 38: 'List of Dates'})


def social_history():
    ans = {27: 'C', 28: 'F', 29: 'D', 30: 'H', 31: 'A', 32: 'NO', 33: 'YES', 34: 'NO', 35: 'NOT GIVEN',
           36: 'D', 37: 'B', 38: 'B', 39: 'C', 40: 'A'}
    E = {
        27: ex(27, 'C', 'lịch sử đã quá bận tâm với việc tìm kiếm … của các nhà nghiên cứu muốn thăng tiến (đoạn 1)', '“…the need for the researcher to provide new insights in order to gain professional advancement often counts for more than the intrinsic interest of the topic.”',
               '“new insights” = “originality” → C.'),
        28: ex(28, 'F', 'lịch sử xã hội gắn chặt hơn với … của công chúng (đoạn 2)', '“It mobilises popular enthusiasm and engages popular passions.”',
               '“enthusiasm” và “passions” = “interests and feelings” → F.'),
        29: ex(29, 'D', 'tránh sự tập trung truyền thống vào … (đoạn 2)', '“…directed against the ‘Great Man’ theories that originally characterised history…”',
               '“Great Man” = “important people” → D.'),
        30: ex(30, 'H', 'và sự tập trung về sau vào … (đoạn 2)', '“…the tedious focus on bureaucratic issues that subsequently dominated the 1920s and 30s.”',
               '“bureaucratic issues” = “organisational matters” → H.'),
        31: ex(31, 'A', 'cách giảng dạy …, lấy từ các môn học khác nhau (đoạn 2)', '“…the adoption of multi-disciplinary perspectives rather than a narrow historical interpretation.”',
               '“multi-disciplinary perspectives” trong cách dạy → “methodology” → A.'),
        32: ex(32, 'NO', 'sự trỗi dậy của lịch sử xã hội dẫn đến cuộc cách mạng văn hóa thập niên 1960 (đoạn 3)', '“Social history emerged… from the cultural revolution of the 1960s…”',
               'Quan hệ nhân quả ngược lại: cuộc cách mạng văn hóa sinh ra lịch sử xã hội → NO.'),
        33: ex(33, 'YES', 'sử gia xã hội thường nghiên cứu giai đoạn muộn hơn sử gia truyền thống (đoạn 3)', '“Whereas traditional history had focused on the 12th to 17th centuries, social history was apt to make its historical homeland in the 19th century.”',
               'Thế kỷ 19 muộn hơn thế kỷ 12–17 → YES.'),
        34: ex(34, 'NO', 'điện ảnh Anh thập niên 1960 thiếu nhân vật tầng lớp lao động (đoạn 4)', '“…New Wave British cinema, with its working-class protagonists…”',
               'Điện ảnh Anh có nhân vật chính thuộc tầng lớp lao động → NO.'),
        35: ex(35, 'NOT GIVEN', 'việc mất tôn trọng quyền uy là nguyên nhân chính gây ra các vấn đề xã hội (đoạn 4)', '“…a much more widespread collapse of social deference, and a questioning of authority figures of all kinds.”',
               'Bài nêu hiện tượng mất tôn trọng quyền uy nhưng không nói nó gây ra vấn đề xã hội nào → NOT GIVEN.'),
        36: ex(36, 'D', 'điểm được nêu về “nostalgia industry” (đoạn 5)', '“…emerged as a kind of negative counterpart to the otherwise dominant modernisation of the decade…”',
               '“negative counterpart to the dominant modernisation” = chống lại xu hướng thống trị thời đó → “It opposed the dominant trend of the time”.',
               'B quá mạnh (“abandonment of modernisation”).'),
        37: ex(37, 'B', 'ở đoạn 6, tác giả nêu rằng thập niên 1960 (đoạn 6)', '“Industrial archaeology… elevated disused factories and mills to the status of national monuments.”',
               'Các nhà máy cũ được nâng lên thành di tích quốc gia → có sự quan tâm mới đến các tòa nhà công nghiệp truyền thống → B.'),
        38: ex(38, 'B', 'đến thập niên 1970, các sử gia tin rằng (đoạn 7)', '“…by the 1970s the sense of disenchantment had crystallised into an idealised view of the past…” (disenchantment with post-war social change)',
               'Sự vỡ mộ với thay đổi xã hội thời hậu chiến → quan điểm lý tưởng hóa quá khứ → “modern life is not necessarily an improvement on the past”.'),
        39: ex(39, 'C', 'vấn đề liên quan đến việc dùng chi tiết của sử gia xã hội (đoạn 8)', '“The facts accumulated may leave no conceptual space for the great absences, for the many areas where the documentary record is silent.”',
               'Quá nhiều chi tiết nhỏ có thể bỏ sót những vấn đề lớn hơn → C.'),
        40: ex(40, 'A', 'tác giả khuyên lịch sử xã hội phải (đoạn 10)', '“…far more weight needs to be given to the effects of insecurities and emergencies—the fears that shadow the growing up of children, the oppositions we encounter…”',
               'Cần chú ý hơn đến nỗi sợ, bất an = cảm xúc tiêu cực trong đời sống hằng ngày → A.'),
    }
    reading = [
        {'type': 'h', 'runs': [R('Đọc từng đoạn (tóm tắt tiếng Việt)', b=True)]},
        P(R('(1) ', b=True), R('Lịch sử học thuật bị chi phối bởi nhu cầu tạo ra điều mới của nhà nghiên cứu. → Q27.')),
        P(R('(2) ', b=True), R('Lịch sử xã hội khác: gắn với công chúng, phản đối “Great Man” và các vấn đề hành chính, giảng dạy đa ngành. → Q28–Q31.')),
        P(R('(3) ', b=True), R('Xuất hiện từ cách mạng văn hóa thập niên 60; chọn thế kỷ 19 thay vì 12–17. → Q32, Q33.')),
        P(R('(4) ', b=True), R('Tương đồng với điện ảnh New Wave và Pop art; mất kính trọng quyền uy. → Q34, Q35.')),
        P(R('(5) ', b=True), R('“Nostalgia industry” là đối trọng với hiện đại hóa. → Q36.')),
        P(R('(6) ', b=True), R('Khảo cổ công nghiệp, nhà thợ được phục hồi, câu lạc bộ dân ca. → Q37.')),
        P(R('(7) ', b=True), R('Thập niên 70: nhìn quá khứ lý tưởng hóa, tôn vinh người bình thường. → Q38.')),
        P(R('(8) ', b=True), R('Thiên kiến cũ vẫn còn: tích lũy chi tiết nhưng bỏ sót những khoảng trống. → Q39.')),
        P(R('(9) ', b=True), R('Sự đồng cảm làm ta tự mãn và thiếu tự phản tỉnh.')),
        P(R('(10) ', b=True), R('Muốn có tiềm năng lật đổ, lịch sử xã hội phải “gây bất an” hơn: chú ý nỗi sợ, xung đột. → Q40.')),
        P(R('(11) ', b=True), R('Khái niệm “người bình thường” là hạ cố; Raymond Williams: không có “quần chúng”, chỉ có cách nhìn người khác như quần chúng.')),
    ]
    return tier_s('what-is-social-history', 33, 'What is social history', 'dol/socialhist', 27, 40, 0, ans, E,
                  'Forecast Test 2026 Q4 Test 3 · Reading Passage 3', reading, force={36: 'mcq'},
                  shown_title='What is social history?')


def talbot_park():
    ans = {27: 'vi', 28: 'viii', 29: 'v', 30: 'iii', 31: 'ix', 32: 'iv', 33: 'ii', 34: 'D', 35: 'B', 36: 'C',
           37: 'density', 38: 'architects', 39: 'cost', 40: 'garden'}
    heads = [('i', 'Financial hardship of community'),
             ('ii', 'A good tendency of strengthening the supervision'),
             ('iii', 'Details of plans for the community’s makeover and upgrade'),
             ('iv', 'Architecture suits families of various ethnic origins'),
             ('v', 'Problems arise when the mentality of alienation developed later'),
             ('vi', 'Introduction of a social housing community with unexpected high standard'),
             ('vii', 'A practical design and the need to assist and cooperate in the future'),
             ('viii', 'Closer relationship among neighbors in the original site'),
             ('ix', 'Different needs from a makeup of a low financial background should be considered'),
             ('x', 'How to make the community feel safe'),
             ('xi', 'A plan with details for house structure')]
    lead = match_group(27, 33, [P(R('The passage has seven paragraphs, '), R('A–G', b=True), R('.')),
                                P(R('From the list of headings below choose the most suitable heading for each paragraph.'))],
                       'List of Headings', heads, [f'Paragraph {c}' for c in 'ABCDEFG'])
    E = {
        27: ex(27, 'vi', 'đoạn A', '“It doesn’t look like social housing… There is no reason why public housing should look cheap…” (khu nhà từng bị coi là “ghetto” nay có kiến trúc đẹp như khu giàu).',
               'Đoạn A giới thiệu khu nhà xã hội Talbot Park với chất lượng cao ngoài mong đợi → vi.'),
        28: ex(28, 'viii', 'đoạn B', '“Initially, there was a strong sense of a family-friendly community… We had respect for our neighbours…”',
               'Đoạn B nói về mối quan hệ gần gũi giữa hàng xóm ở khu nhà ban đầu → viii.'),
        29: ex(29, 'v', 'đoạn C', '“…a ‘them and us’ mentality developed, and residents interacted with their neighbours less… buildings were deteriorating… petty crime…”',
               'Đoạn C nói tâm lý xa cách xuất hiện về sau, kéo theo nhiều vấn đề → v.'),
        30: ex(30, 'iii', 'đoạn D', '“…in 2002 Housing New Zealand decided the properties needed upgrading… refurbishing all 108 star flat units, removing the multis and building 111 new homes… mix, match and manage.”',
               'Đoạn D trình bày chi tiết kế hoạch cải tạo → iii.'),
        31: ex(31, 'ix', 'đoạn E', '“…the demographics for the surrounding Tamaki area are sobering… a high concentration of households with incomes in the $5000 to $15,000 range…”',
               'Đoạn E mô tả nền tảng kinh tế thấp của khu vực → ix.'),
        32: ex(32, 'iv', 'đoạn F', '“The design is for people with different culture background,” says architect James Lunday…',
               'Đoạn F nói thiết kế phù hợp những gia đình có nền văn hóa khác nhau → iv.'),
        33: ex(33, 'ii', 'đoạn G', '“…a new standard of social control… ‘intensive tenancy management’… frequent inspections… strict rules…”',
               'Đoạn G nói về việc tăng cường giám sát/kiểm soát → ii.'),
        34: ex(34, 'D', 'thiết kế nên đáp ứng nền văn hóa đa chủng tộc (đoạn F)', '“The design is for people with different culture background,” says architect James Lunday of Common Ground…',
               'Người nói thiết kế phải hợp với nền văn hóa khác nhau là James Lunday → D.'),
        35: ex(35, 'B', 'quy định và kiểm soát xã hội là cần thiết để môi trường sống tốt hơn (đoạn G)', '“The focus is on frequent inspections, helping tenants to get to know each other and trying to create an environment of respect for neighbours,” says Bodman. “…some strict rules…”',
               'Bodman nói về kiểm tra thường xuyên và các quy định nghiêm → B.'),
        36: ex(36, 'C', 'tổ chức nhiều hoạt động cộng đồng để thắt chặt quan hệ (đoạn G)', '“Housing New Zealand has also been active in organising morning teas and street barbecues… ‘…you have to actually help them to live closer together…’ says Bracey.”',
               'Bracey nhấn mạnh phải giúp mọi người sống gần nhau, thông qua các hoạt động gặp gỡ → C.'),
        37: ex(37, 'density', 'kế hoạch không tận dụng tối đa … cho phép (đoạn D)', '“The master renewal plan didn’t take advantage of the maximum accommodation density allowable…”',
               '“density” (một từ).'),
        38: ex(38, 'architects', 'nhiều … cùng thiết kế (đoạn D)', '“Mix up the housing with various plans from a mix of architects…”',
               '“architects”.'),
        39: ex(39, 'cost', 'xây nhà trong … thấp (đoạn D)', '“Inevitably cost comes into the equation. ‘If you’re going to build low-cost homes…’”',
               'Gap “within low ___” → “cost”.'),
        40: ex(40, 'garden', 'nhà truyền thống trong … riêng (đoạn F)', '“…a nice house in its own garden with a bit of space and good indoor-outdoor flow.”',
               '“garden”.'),
    }
    reading = [
        {'type': 'h', 'runs': [R('Đọc từng đoạn (tóm tắt tiếng Việt)', b=True)]},
        P(R('(A) ', b=True), R('Talbot Park (Glen Innes, Auckland) từng là khu nhà xã hội tệ nạn, sau cải tạo 48 triệu đô trông không giống nhà xã hội. → Q27.')),
        P(R('(B) ', b=True), R('Khu đất xây thập niên 1960, ban đầu cộng đồng thân thiện. → Q28.')),
        P(R('(C) ', b=True), R('Cuối thập niên 1970 tâm lý “chúng ta và họ”, nhà xuống cấp, tội phạm vặt. → Q29.')),
        P(R('(D) ', b=True), R('2002: kế hoạch cải tạo “mix, match, manage”, mật độ, kiến trúc sư khác nhau, chi phí thấp. → Q30, Q37–Q39.')),
        P(R('(E) ', b=True), R('Khu Tamaki nghèo: thu nhập thấp, phần lớn là nhà nhà nước. → Q31.')),
        P(R('(F) ', b=True), R('Thiết kế phù hợp nhiều nền văn hóa; nhà riêng có vườn. → Q32, Q34, Q40.')),
        P(R('(G) ', b=True), R('Quản lý thuê nhà chặt chẽ, quy định nghiêm, hoạt động giao lưu. → Q33, Q35, Q36.')),
    ]
    return tier_s('urban-revitalization-transforming-talbot-park-in-auckland', 34, 'Urban Revitalization Transforming Talbot Park in Auckland',
                  'dol/talbot', 27, 40, 0, ans, E, 'DOL Reading Passage (2026)', reading, skip_first=True, lead_groups=[lead],
                  shown_title='Urban Revitalization: Transforming Talbot Park in Auckland',
                  fix=[(' . Finally', '. Finally'), (' , which', ', which')], retitle={34: 'List of People'})


def main():
    ps = [stevenson(), children(), rebranding(), landscapes(), mobile(), origin(), mahy(), rights_for_apes(), music(),
          headphones(), megafauna(), musical_expert(), rome(), voynich(), deaf_to_music(), class_size(),
          tuatara(), science_filmmaking(), strizic(), social_history(), talbot_park()] + focus_december.passages()
    for p in ps:
        for g in p['groups']:
            for n in g['numbers']:
                if g['type'] == 'multi':
                    continue
                assert str(n) in p['key'], (p['slug'], n)
    data = {'topic': 'Focus Reading', 'slug': 'focus-reading', 'numberLabel': 'Passage',
            'groups': ['Tier S+', 'Tier S', 'Tier A', focus_december.GROUP], 'topicNotes': None,
            'sources': {'questions': 'VOL TESTS (Vol 8, 9, 10); December prediction compilation', 'key': 'VOL TESTS (answer keys)'},
            'passages': ps}
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf8')
    print('wrote', OUT, [(p['slug'][:30], sum(len(g['numbers']) for g in p['groups'])) for p in ps])


main()
