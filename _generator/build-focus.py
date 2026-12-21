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
    body = [{'letter': None, 'runs': [R(clean(p))]} for p in paras]
    g = mcq_group(36, 40, MCQ_INTRO, mcq_items(36, [
        ('What does the writer say about The Magician of Hoad?',
         ['It is partly based on true history.', 'It was restructured in the writing process.',
          'It is quite different from conventional fantasy.', 'It does not reflect the usual themes in Mahy’s work.']),
        ('According to the writer, Bubble Trouble',
         ['was first illustrated in 1991.', 'is written in plain language.', 'is an old favourite for many families.',
          'has not been read aloud by Mahy.']),
        ('The writer’s purpose in the fifth paragraph is to',
         ['show how Mahy’s style has changed.', 'criticise Mahy’s children’s stories.',
          'describe how new media have changed reading.', 'illustrate Mahy’s popularity with different generations.']),
        ('According to the sixth paragraph, which of the following is true?',
         ['Readers sometimes do not finish Mahy’s books.', 'Mahy actively encourages feedback from readers.',
          'Readers are necessary in order to complete a book.', 'Mahy does not realise how important readers are.']),
        ('What is the writer doing in the final paragraph?',
         ['comparing Mahy’s writing to David Hill’s', 'giving an example of Mahy’s influence',
          'explaining why Mahy’s language is humorous', 'criticising the way Mahy plays with words'])]))
    ans = {36: 'B', 37: 'C', 38: 'D', 39: 'C', 40: 'B'}
    E = {
        36: ex(36, 'B', 'The Magician of Hoad', '“The story ballooned at one point to 800 pages and has been through at least two substantial rewrites. Now half its original size…”',
               'Sách phình ra 800 trang, được viết lại ít nhất hai lần rồi rút còn một nửa = được cấu trúc lại trong quá trình viết.',
               'C: ban đầu nó được hình dung là một “entire fantasy” với “classical hero quest”, tức là khá truyền thống; D: tác giả nói “Many of these themes can be found in her new novel”; A không có thông tin.'),
        37: ex(37, 'C', 'Bubble Trouble', '“Perhaps more than any other work, Bubble Trouble is the Mahy that New Zealand children and their parents know so well.”',
               'Trẻ em và cha mẹ đều biết rất rõ → một tác phẩm quen thuộc, được yêu thích lâu năm với nhiều gia đình.',
               'A: lần đầu xuất hiện năm 1991 nhưng bản minh họa mới là lần tái bản; B: nó là “tongue-twister” đầy trò chơi chữ; D: Mahy đã đọc nó ở vô số sự kiện.'),
        38: ex(38, 'D', 'mục đích của đoạn 5', '“I read The Lion in the Meadow … in the late 1960s; my stepdaughter … in the 1970s; my own children … in the 80s and 90s; now … my grandchildren have heard…”',
               'Tác giả liệt kê các thế hệ trong gia đình mình đều đọc sách của Mahy → minh họa sự nổi tiếng của bà qua nhiều thế hệ.',
               'Lưu ý đoạn 5 trong đề gồm cả phần nói về Bubble Trouble lẫn “Those connections are four or five deep now”.'),
        39: ex(39, 'C', 'đoạn 6', '“…a book is not properly finished, she has often said, until it has been read, because a reader brings something important to the book.”',
               'Sách chỉ hoàn chỉnh khi có người đọc → độc giả cần thiết để hoàn thành một cuốn sách.',
               'B: bà duy trì lịch xuất hiện công chúng vì quan tâm đến độc giả, nhưng không nói “khuyến khích phản hồi”; D ngược với ý “espousal of the act of reading”.'),
        40: ex(40, 'B', 'đoạn cuối', '“…he had been affected by her peculiarly alert way of looking at the world, particularly the mad, slippery life of language.”',
               'Câu chuyện của David Hill là ví dụ cho thấy cách nhìn ngôn ngữ của Mahy đã ảnh hưởng tới một nhà văn khác → giving an example of Mahy’s influence.',
               'A: Hill chỉ thừa nhận phong cách khác Mahy, không phải so sánh; C, D: tác giả không giải thích hay chê cách bà chơi chữ.'),
    }
    return passage('the-new-zealand-writer-margaret-mahy', 7, 'Tier S+', 'The New Zealand writer Margaret Mahy', None, body, [],
                   [g], keys_with(ans, E), source='Recent actual test · Reading Passage 3 (Questions 36–40)')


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


def main():
    ps = [stevenson(), children(), rebranding(), landscapes(), mobile(), origin(), mahy(), rights_for_apes(), music()]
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
