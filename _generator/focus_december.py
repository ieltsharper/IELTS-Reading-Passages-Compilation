"""Focus Reading, December Prediction set (and one Tier A passage).

Passage text is read by script from the OCR of the owner's PDF "TỔNG HỢP ĐỌC" (scanned pages);
only the questions and keys are typed here. Where the printed key disagreed with the passage,
the answer shown is the one the text supports and the printed one is still accepted.
Where the PDF itself has lost lines, the gap is marked […].
"""
import re
from pathlib import Path

import focus_vi_1
import focus_vi_2
import focus_vi_3

VI = {**focus_vi_1.E, **focus_vi_2.E, **focus_vi_3.E}

SRC = Path("D:/HARPER'S WRITING SCORING/exports/realieltsexams/focus/december-ocr.txt")
GROUP = 'December Prediction'

R = lambda t, **f: {'t': t, **f}
P = lambda *runs: {'type': 'p', 'runs': list(runs)}
LINES = SRC.read_text(encoding='utf8').split('\n')


def quotes(s):
    """The OCR lost the spaces around straight double quotes; put them back pairwise."""
    parts = s.split('"')
    if len(parts) % 2 == 0:
        return s
    out = parts[0]
    for i in range(1, len(parts), 2):
        inner, after = parts[i].strip(), parts[i + 1]
        if out and out[-1] not in ' (—-':
            out += ' '
        out += f'“{inner}”'
        if after and (after[0].isalnum() or after[0] in '($£'):
            out += ' '
        out += after
    return out


def tidy(s):
    s = re.sub(r'(?<=\d)%(?=[A-Za-z])', '% ', s)
    s = re.sub(r'(?<=[a-z])(?=[$£]\d)', ' ', s)
    s = re.sub(r'(?<=[a-z”\)])\.(?=[A-Z])', '. ', s)
    for a, b in (('e.g.grandparents', 'e.g. grandparents'), ('short,95', 'short, 95'), ('NepaIi', 'Nepali'), ('thcentury', 'th century'),
                 ('theRockefeller', 'the Rockefeller'), ('WOLP(', 'WOLP ('), ('TraditionaIly', 'Traditionally')):
        s = s.replace(a, b)
    return re.sub(r'\s+', ' ', quotes(s)).strip()


OCR_SLIPS = (('ut thanks to a decade-long', 'But thanks to a decade-long'), ("so-called'submerged forests'", "so-called 'submerged forests'"),
             ("birds'reasons", "birds' reasons"), ("linguists'refusal", "linguists' refusal"), ("leaf-cutters'fungus", "leaf-cutters' fungus"),
             ("ants'nests", "ants' nests"), ("insects'body", "insects' body"), ("ants'cuticle", "ants' cuticle"), ("their'instruments'", "their 'instruments'"),
             ("beyond the'ice barrier'", "beyond the 'ice barrier'"), ("of'The Discovery", "of 'The Discovery"), ("rhythm.'A", "rhythm.' A"),
             ("prevent'copy-cat'", "prevent 'copy-cat' "), ("chemical'cocktails'", "chemical 'cocktails'"),
             ("parents'appearance", "parents' appearance"), ("'instruments'remains", "'instruments' remains"), ("forests'off", "forests' off"))


def body(spec, fixes=(), letters=True):
    """spec: one entry per paragraph, a line number of the OCR file or a tuple of lines to join."""
    paras, used = [], set()
    for i, entry in enumerate(spec):
        lines = entry if isinstance(entry, tuple) else (entry,)
        t = ' '.join(re.sub(r'^\[p\d+\] ', '', LINES[n - 1]) for n in lines)
        letter = None
        if letters:
            letter = 'ABCDEFGHI'[i]
            t = re.sub(rf'^(Section )?{letter} ?', '', t)
            t = re.sub(r'^Section [A-E] ', '', t)
        for k, (a, b) in enumerate(fixes):
            if a in t:
                t = t.replace(a, b)
                used.add(k)
        t = tidy(t)
        for a, b in OCR_SLIPS:
            t = re.sub(r'(?<![A-Za-z])' + re.escape(a), lambda m: b, t)
        paras.append({'letter': letter, 'runs': [R(re.sub(' +', ' ', t))]})
    missing = [fixes[k][0] for k in range(len(fixes)) if k not in used]
    assert not missing, missing
    return paras


def key(ans):
    out = {}
    for n, a in ans.items():
        alts = list(a) if isinstance(a, (list, tuple)) else [a]
        out[str(n)] = {'answer': alts[0], 'accept': alts, 'explanation': []}
    return out


def instr(text):
    return [P(R(text))]


def tf(first, stems, yn=False):
    last = first + len(stems) - 1
    return {'type': 'tfng', 'title': f'Questions {first}–{last}', 'numbers': list(range(first, last + 1)),
            'intro': instr('Do the following statements agree with the information given in the passage?')
            + instr('TRUE if the statement agrees with the information, FALSE if the statement contradicts the information, NOT GIVEN if there is no information on this.'),
            'choices': ['TRUE', 'FALSE', 'NOT GIVEN'],
            'questions': [{'n': first + i, 'stem': [R(s)]} for i, s in enumerate(stems)]}


def mcq(first, items):
    last = first + len(items) - 1
    return {'type': 'mcq', 'title': f'Questions {first}–{last}', 'numbers': list(range(first, last + 1)),
            'intro': instr('Choose the correct letter, A, B, C or D.'),
            'questions': [{'n': first + i, 'stem': [R(s)],
                           'options': [{'key': 'ABCD'[j], 'runs': [R(o)]} for j, o in enumerate(opts)]}
                          for i, (s, opts) in enumerate(items)]}


def options(title, pairs):
    return {'title': [[R(title, b=True)]] if title else None, 'list': [{'key': k, 'runs': [R(v)]} for k, v in pairs]}


def match(first, text, stems, letters=None, opts=None):
    last = first + len(stems) - 1
    g = {'type': 'match', 'title': f'Questions {first}–{last}', 'numbers': list(range(first, last + 1)),
         'intro': instr(text), 'questions': [{'n': first + i, 'stem': [R(s)]} for i, s in enumerate(stems)]}
    if opts:
        g['options'] = opts
    else:
        g['letters'] = list(letters)
    return g


def paragraphs(first, letters, stems):
    return match(first, f'Which paragraph contains the following information? Write the correct letter, {letters[0]}–{letters[-1]}. You may use any letter more than once.',
                 stems, letters=letters)


def gaps(text):
    runs, pos = [], 0
    for m in re.finditer(r'\{(\d+)\}', text):
        runs.append(R(text[pos:m.start()]))
        runs.append({'gap': int(m.group(1))})
        pos = m.end()
    runs.append(R(text[pos:]))
    return {'type': 'p', 'runs': [r for r in runs if r.get('t') != '']}


def gap(first, last, text, lines, heading=None):
    content = ([{'type': 'h', 'runs': [R(heading, b=True)]}] if heading else []) + [gaps(t) for t in lines]
    return {'type': 'gap', 'title': f'Questions {first}–{last}', 'numbers': list(range(first, last + 1)),
            'intro': instr(text), 'content': content}


def bank(first, last, text, lines, pairs, heading=None):
    g = gap(first, last, text, lines, heading)
    g.update(type='bank', options=options(None, pairs))
    return g


def multi(numbers, stem, opts, answers):
    word = {2: 'TWO', 3: 'THREE'}[len(numbers)]
    return {'type': 'multi', 'title': f'Questions {numbers[0]}–{numbers[-1]}', 'numbers': list(numbers),
            'intro': instr(f'Choose {word} letters, A–{"ABCDEFG"[len(opts) - 1]}.'),
            'label': f'{numbers[0]}–{numbers[-1]}', 'stem': [R(stem)], 'choose': len(numbers),
            'options': [{'key': 'ABCDEFG'[i], 'runs': [R(o)]} for i, o in enumerate(opts)],
            'key': {'answer': ', '.join(answers), 'accept': list(answers), 'explanation': []}}


def make(slug, number, title, paras, groups, ans, standfirst='', group=GROUP):
    return {'slug': slug, 'order': str(number), 'number': str(number), 'group': group, 'head': [],
            'title': [R(title)], 'standfirst': {'runs': [R(standfirst, i=True)]} if standfirst else None,
            'body': paras, 'footnotes': [], 'groups': groups, 'key': key(ans), 'strategy': [], 'reading': []}


# --------------------------------------------------------------------------- the passages
def pencil():
    b = body([4, 5, 6, 7, 8, 9], [('encasement]In', 'encasement. In'), ('lndia', 'India'), ('Elizabeth l,', 'Elizabeth I,'),
                                  ('lead tips o these', 'lead tips of these')])
    g1 = gap(1, 7, 'Complete the sentences below. Choose ONE WORD ONLY from the passage for each answer.', [
        'Graphite was found under a {1} in Borrowdale; it was dirty to use because it was {2}.',
        'Ancient people used graphite to sign {3}.', 'People found graphite {4} in Britain.',
        'The first pencil was graphite wrapped in {5} or animal skin.',
        'Since graphite was too smooth, {6} was added to make it harder.',
        'Russian astronauts preferred {7} pencils to write in outer space.'])
    g2 = tf(8, ['Italy is probably the first country of the whole world to make pencils.',
                'Germany used various kinds of wood to make pencils.', 'Graphite makes a pencil harder and sharper.',
                'In Britain, pencils are not produced any more.', 'American astronauts did not use pencils in outer space.',
                'Pencils are unlikely to be used in the future.'])
    return make('the-history-of-pencil', 1, 'The History of Pencil', b, [g1, g2],
                {1: 'tree', 2: 'soft', 3: 'sheep', 4: 'mines', 5: 'string', 6: 'clay', 7: 'grease', 8: 'TRUE', 9: 'NOT GIVEN',
                 10: 'FALSE', 11: 'FALSE', 12: 'FALSE', 13: 'FALSE'})


def skull():
    head = "A chance discovery in New Zealand has challenged the country's recorded history"
    b = body([23, 24, 25, 26, 27, 28, 29], [(head + ' ', ''), ('memory\'and', "memory' and"), ('with certainly', 'with certainty'),
                                           ('trading-hip', 'trading ship'), ('ashore.lmplausible', 'ashore. Implausible')], letters=False)
    g1 = tf(1, ['The Ruamahanga River often floods.', 'When Tobin first found the object in the river, he mistook it for something else.',
                'Tobin could not decide what part of the body the bone came from.',
                "Tobin's mother was surprised that the skull caused debate among specialists."])
    g2 = gap(5, 9, 'Complete the flowchart below. Choose NO MORE THAN TWO WORDS AND/OR A NUMBER from the passage for each answer.', [
        'Stage 1: Tobin found a human skull.', 'Stage 2: The {5} were initially involved in trying to explain the presence of the skull.',
        'Stage 3: Dr Ferris believed the skull belonged to a female.', 'Stage 4: Dr Koelmeyer suggested it was a {6} skull.',
        "Stage 5: Dr Watt recommended {7} to establish the skull's age.", 'Stage 6: A bone {8} was sent to the GNS.',
        'Stage 7: The age of the skull was about {9} years.'], 'The events after the river flooded')
    g3 = gap(10, 13, 'Complete the notes below. Choose ONE WORD ONLY from the passage for each answer.', [
        'Old bones are common in New Zealand: the Maori have been living there for 800 years.',
        'The Ruamahanga skull is surprising because of its: age, {10} and gender.',
        'Mendana expedition: a possible source of the skull, but it probably did not visit New Zealand. Evidence of this expedition was found elsewhere by {11}.',
        'New Zealand: the first European explorer arrived in 1642. Hagerty and Edgar arrived in 1806 from {12}, where they had been imprisoned.',
        'Possible solution: the Ruamahanga skull may have reached New Zealand in the 17th century after a {13}.'],
        "The problem of the skull's origins")
    return make('ahead-of-its-time', 2, 'Ahead of its Time', b, [g1, g2, g3],
                {1: 'TRUE', 2: 'TRUE', 3: 'FALSE', 4: 'NOT GIVEN', 5: 'police', 6: 'European', 7: ('radiocarbon', 'radiocarbon dating'),
                 8: 'sample', 9: '296', 10: 'race', 11: 'archaeologists', 12: 'Australia', 13: 'shipwreck'}, standfirst=head)


def pearl():
    b = body([49, 50, 51, 52, 53, 54, 55], [
        ('core is, much', 'core is much'), ('saItwater', 'saltwater'), ('individual pearls merits', "individual pearl's merits"),
        ('pearl fanner', 'pearl farmer'), ('FakepearIs', 'Fake pearls'), ('on eal pearls', 'on real pearls'), ('jndustry', 'industry'),
        ('almost have o value', 'almost have no value'), ('CuItured', 'Cultured'), ('StiIl', 'Still'), ('lronically', 'Ironically'),
        ('UnIike', 'Unlike'), ('natural created and Collected', 'naturally created and collected'), ('pearl.lf', 'pearl. If')])
    g1 = paragraphs(1, 'ABCDEFG', ['ancient stories around the pearl and customers', 'difficulties in the cultivating process',
                                   'factors that decide the value of natural pearls',
                                   'different growth mechanisms that distinguish cultured pearls from natural ones'])
    g2 = bank(5, 10, 'Complete the summary below. Choose a letter from A–K for each answer.', [
        'In ancient history, pearls had great importance among the rich and rulers. They were treated as a gem for women in {5}, and pearls were even used as medicine and a sex drug by people in {6}. There are essentially three types of pearls: natural, cultured and imitation. Most freshwater cultured pearls sold today come from China, while {7} is famous for its imitation pearl industry. {8} usually produces some of the most glittery cultured ones, while nations such as {9} produce larger pearls due to the favourable environment along the coastline. In the past, one country in the Gulf, {10}, produced the world’s best pearls. Nowadays, the major remaining supply of natural pearls belongs to India.'],
        [('A', 'America'), ('B', 'Ancient Rome'), ('C', 'Australia'), ('D', 'Bahrain'), ('E', 'China'), ('F', 'Japan'), ('G', 'India'),
         ('H', 'Korea'), ('I', 'Mexico'), ('J', 'Persia'), ('K', 'Spain')])
    g3 = tf(11, ["Often a cultured pearl's centre is significantly larger than in a natural pearl.",
                 'Cultured pearls are generally valued the same as natural ones.',
                 'Pearls produced in Japan are usually smaller than those that come from Australia.',
                 'Akoya pearls from Japan glow more deeply than the South Sea pearls of Australia.'])
    return make('the-pearl', 3, 'The Pearl', b, [g1, g2, g3],
                {1: 'A', 2: 'E', 3: 'F', 4: 'C', 5: 'B', 6: 'J', 7: 'K', 8: 'F', 9: 'C', 10: 'D', 11: 'TRUE', 12: 'FALSE', 13: 'TRUE', 14: 'NOT GIVEN'})


def flood():
    b = body([75, 76, 77, (78, 79), 80, 81, 82], [
        ('Rhöne is south-east', 'Rhône in south-east'), ('tall-sides', 'tall-sided'), ('raimforecasts', 'rain forecasts'),
        ('ou need a new', 'you need a new'), ('not just Agency—countryfl billion', 'not just […] Agency […] country £1 billion'),
        ('"to help keep London\'s upstream', '" […] to help keep London\'s […] upstream'), ('spentf100', 'spent £100'),
        ('wants out cities', 'wants our cities'), ('Berlin is their governed', 'Berlin is their […] governed'), ('Herald Kraft', 'Harald Kraft'),
        ('rainwater as giant Potsdamer', 'rainwater as […] giant Potsdamer'), ('that Should recharge', 'that should recharge'),
        ('more waterfor', 'more water for'), ('expe Sive', 'expensive')])
    g1 = paragraphs(1, 'ABCDEFG', ['A new approach carried out in the UK', 'Reasons why the twisty path and dykes failed',
                                   'Illustration of an alternative plan in LA which seems very unrealistic',
                                   'The traditional way of tackling floods', 'The effort made in the Netherlands and Germany',
                                   'One project on a river benefits three nations'])
    g2 = gap(7, 11, 'Complete the summary below. Use NO MORE THAN TWO WORDS from the passage for each answer.', [
        'Floods make a river shorter than it used to be, which means faster speed and more damage to constructions on a flood plain. Not only European rivers pose such a threat; the same thing happens to the powerful {7} in the US. In Europe, one innovative approach carried out by the UK’s Environment Agency is that a wetland instead of concrete walls is generated not far from the city of {8} to protect it from flooding. In 1995, the Rhine flooded again and thousands of people left the country of {9}. A league of engineers suggested that cities should be porous; {10} set a good example for others. Another city devastated by heavy storms is {11}, though its government pours billions of dollars each year into solving the problem.'])
    g3 = multi([12, 13], 'What TWO benefits will the new approach in the UK and Austria bring to us according to this passage?', [
        'We can prepare before the flood comes', 'It may stop the flood involving the whole area',
        'Decrease strong rainfalls around the Alps simply by engineering constructions',
        'Reserve water to protect downstream towns', 'Store tons of water in the downstream area'], ['B', 'D'])
    return make('can-we-hold-back-the-flood', 4, 'Can We Hold Back the Flood?', b, [g1, g2, g3],
                {1: 'D', 2: 'B', 3: 'G', 4: 'A', 5: 'F', 6: 'E', 7: ('Mississippi', 'the Mississippi'), 8: 'London',
                 9: ('the Netherlands', 'Netherlands'), 10: 'Berlin', 11: ('Los Angeles', 'LA')})


def mother_tongue():
    b = body([106, 107, 108, (109, 110), 111, 112, 113], [
        ('diverse Lang communities', 'diverse language communities'), ('disappear.lf', 'disappear. If'),
        ('citizensqncluding', 'citizens (including'), ('cultural linguistic,', 'cultural, linguistic,'), ('tine resources of he', 'the resources of the'),
        ('gaina', 'gain a'), ('dose not truly', 'does not truly'), ('children; s', "children's"), ('succed', 'succeed'),
        ('exampie', 'example'), ('literracy', 'literacy'), ('SimilarIy', 'Similarly'), ('there, is', 'there is'), ('time.In', 'time. In'), ('development.In', 'development. In')])
    g1 = mcq(1, [
        ('What point did the writer make in the second paragraph?', ['Some present studies on children’s mother tongues are misleading.',
            'A culturally rich education programme benefits some children more than others.',
            'Bilingual children can make a valuable contribution to the wealth of a country.',
            'The law on mother tongue use at school should be strengthened.']),
        ('Why does the writer refer to something that Goethe said?', ['to lend weight to his argument', 'to contradict some research',
            'to introduce a new concept', 'to update current thinking']),
        ('The writer believes that when young children have a firm grasp of their mother tongue', ['they can teach older family members what they learnt at school.',
            'they go on to do much better throughout their time at school.', 'they can read stories about their cultural background.',
            'they develop stronger relationships with their family than with their peers.']),
        ('Why are some people suspicious about mother tongue-based teaching programmes?', ['They worry that children will be slow to learn to read in either language.',
            'They think that children will confuse words in the two languages.',
            'They believe that the programmes will make children less interested in their lessons.',
            'They fear that the programmes will use up valuable time in the school day.'])])
    g2 = bank(5, 9, 'Complete the summary using the list of words, A–J, below.', [
        'It is often recorded that bilingual children acquire the {5} to converse in the majority language remarkably quickly. The fact that the mother tongue can disappear at a similar {6} is less well understood. This phenomenon depends, to a certain extent, on the proportion of people with the same linguistic background that have settled in a particular {7}. If this is limited, children are likely to lose the active use of their mother tongue, and thus no longer employ it even with {8}, although they may still understand it. It follows that teenage children in these circumstances experience a sense of {9} in relation to all aspects of their lives.'],
        [(k, v) for k, v in zip('ABCDEFGHIJ', ['teachers', 'schools', 'dislocation', 'rate', 'time', 'family', 'communication', 'type', 'ability', 'area'])],
        'Bilingual Children')
    g3 = tf(10, ['Less than half of the children who attend kindergarten in Toronto have English as their mother tongue.',
                 "Research proves that learning the host country language at school can have an adverse effect on a child's mother tongue.",
                 'The Foyer program is accepted by the French education system.', 'Bilingual children are taught to tell the time earlier than monolingual children.',
                 'Bilingual children can apply reading comprehension strategies acquired in one language when reading in the other.'])
    return make('mother-tongue-in-education', 5, 'Mother Tongue in Education', b, [g1, g2, g3],
                {1: 'C', 2: 'A', 3: 'B', 4: 'D', 5: 'I', 6: 'D', 7: 'J', 8: 'F', 9: 'C', 10: 'TRUE', 11: 'FALSE', 12: 'NOT GIVEN', 13: 'NOT GIVEN', 14: 'TRUE'})


def franklin():
    b = body([149, 150, 151, 152, 153, 154, 155, 156, 157], [
        ('broke out.he turned his attention to, and', 'broke out, he turned his attention to […] and'), ('1822. Franklin', '1822, Franklin'),
        ("goer{'the man who ate his boots'was", "goer ('the man who ate his boots' was"), ('FrankIin', 'Franklin'), ("'ice barrier'?", "'ice barrier'?"),
        ('memoirs. Franklin', 'memoirs, Franklin'), (":('slowness', or'calmness')", ": 'slowness', or 'calmness'"),
        ("' The Discovery", "'The Discovery"), ('—depicts', ' depicts'), ('boy.playing', 'boy, playing'), ("with'their way of doing things'", "with 'their way of doing things'"),
        ("the'open water and the time without hours and days'which", "the 'open water and the time without hours and days' which"),
        ("a place'where nobody would find him too slow'.lce is a slow mover.lce", "a place 'where nobody would find him too slow'. Ice is a slow mover. Ice"),
        ("call'tholing'", "call 'tholing'"), ("memorizes'entire fleets of words and batteries of response'", "memorizes 'entire fleets of words and batteries of response'"),
        ('language.In', 'language. In'), ("sir.l use my own rhythm.'", "sir, I use my own rhythm.'"), ("him:'Because", "him: 'Because"),
        ('Germany in 1983. The', 'Germany in 1983, The'), ('languages.It', 'languages. It'), ("twenty'contemporary classics'", "twenty 'contemporary classics'"),
        ('been as a manual and by', 'been […] as a manual […] and by'), ("to'the compulsion to be constantly occupied'", "to 'the compulsion to be constantly occupied'"),
        ("idea that'someone was better if he could do the same thing fast.'Several", "idea that 'someone was better if he could do the same thing fast.' Several"),
        ('in their and focus groups', 'in their […] and focus groups'), ("A centre scheme (a'march of slowness'or'of the slow'), inspired by the novel.", "A centre […] scheme (a 'march of slowness' or 'of the slow'), inspired by the novel […]."),
        ('for RIO.a', 'for RIO, a'), ("proclaiming'unhurriedness'a slogan", "proclaiming 'unhurriedness', a slogan"),
        ("is a'major event", "as a 'major event"), ("systems-thinking, issues'.It's", "systems-thinking issues'. It's"),
        ("profitability:'As", "profitability: 'As"), ("right one.the lost one and the premature one'.'What", "right one, the lost one and the premature one'. 'What")])
    g1 = paragraphs(1, 'ABCDEFGHI', ["What was Sir John Franklin's occupation before he began a career in arctic exploration?",
                                     'A story of John Franklin reacting strangely when he was bullied by other children',
                                     'The reason for the popularity of the book The Discovery of Slowness',
                                     "A depiction that Sten Nadolny's biography of John Franklin is not much based on facts",
                                     'The particular career Sir John Franklin took up after his unmatched expedition',
                                     'The central scheme and environment conveyed by the book The Discovery of Slowness'])
    g2 = bank(7, 10, 'Complete the summary. Choose one word from the box below for each answer.', [
        'In his personal correspondence and in his published memoirs, John Franklin was depicted as a man dedicated to exploration, and Sten Nadolny used the word “slowness” to define his {7}. When Franklin was in his childhood, his determination not to copy the {8} of the schoolboys meant that he was too slow to fall into step. Franklin was said to be a boy dreaming of finding a place in the Arctic where he could enjoy the {9}. Later, in the 20th century, the biography on the discovery of slowness was adopted as a {10} for movements such as sustainable development, management science and motoring policy.'],
        [(k, v) for k, v in zip('ABCDEFGHIJK', ['exploration', 'blandness', 'personality', 'policy', 'pressure', 'guidebook', 'management', 'timelessness', 'sports', 'bully', 'evidence'])])
    g3 = mcq(11, [
        ('The author mentions that ice is a slow mover in order to demonstrate the idea', ['of the difficulties Franklin conquered.',
            'that Franklin had a dream since his childhood.', 'of fascination with Arctic exploration.', 'that an explorer like Franklin should possess the quality of being patient.']),
        ('When Franklin was on board with sailors, how did he speak to them?', ['He spoke in a way mocking his followers.',
            'He spoke a bric-a-brac language to show his languid attitude.', 'He spoke in words and phrases he had previously memorized.', 'He spoke in a rhythmical tune to save chatting time.']),
        ('His way of dealing with his slowness in his maritime life finally won him', ['understanding of his personality.', 'a capacity for coping with boredom.',
            'respect, as he insisted on doing things his own way.', 'valuable time he could use to finish a report.']),
        ('Why has the book The Discovery of Slowness sold more than a million copies?', ['It contains aspects of the life people would like to enjoy.',
            'It contains information about the flag language used on ships.', 'It provokes a debate about speed limits in Germany.', 'It contains the technique for symposia in German churches.'])])
    return make('john-franklin-the-discovery-of-slowness', 6, 'John Franklin: The Discovery of Slowness', b, [g1, g2, g3],
                {1: 'A', 2: 'D', 3: 'H', 4: 'C', 5: 'B', 6: 'H', 7: 'C', 8: 'J', 9: 'H', 10: 'F', 11: 'D', 12: 'C', 13: 'C', 14: 'A'})


def ants():
    b = body([193, 194, 195, 196, 197, 198, 199, 200], [
        ('laden With', 'laden with'), ('MueIler', 'Mueller'), ('MuelIer', 'Mueller'), ("' You know", "'You know"), ('infections.In', 'infections. In'),
        ('David Mairoch', 'David Malloch'), ('underneath.In', 'underneath. In'), ('AIthough', 'Although'), ('infections.It', 'infections. It'),
        ('PeopIe', 'People'), ('mold.lf', 'mold. If'), ('wax.It', 'wax. It'), ('Mr.Cameron and colleagues', 'Mr. Currie and colleagues')])
    g1 = match(14, 'Match the activities or features of ants below with the options A–C. You may use any letter more than once.', [
        'can use toxic leaves to feed fungus', 'build small nests and live with different foreign fungus', 'use dead vegetation to feed fungus',
        'raise a single fungus which does not live with other varieties of foreigners', 'normally keep a highly dangerous parasite under control',
        'use special strategies to fight against Escovopsis'],
        opts=options(None, [('A', 'Leaf-cutting ants'), ('B', 'Lower attine ants'), ('C', 'Both leaf-cutting ants and lower attine ants')]))
    g2 = match(20, 'Which paragraph contains the following information? Write the correct letter, A–H.', [
        'Dangerous outcome of Escovopsis', 'Risk of growing a single fungus', 'Comparison of the features of two different nests for feeding gardens',
        'Discovery of significant achievements made by ants earlier than by humans', 'Advantages of growing a new breed of fungus in the ant farm'], letters='ABCDEFGH')
    g3 = mcq(25, [
        ('What does the author think of Currie’s opinion on the saying “ants keep their gardens free of parasites”?', ['His viewpoint was verified later.',
            'His earlier study had sufficient evidence immediately.', 'There is no detail mentioned in the article.', 'His opinion was proved to be wrong later on.']),
        ('What did scientists find on the skin of ants under the microscope?', ['some white cloud mold embedded in their skin', 'that wax is all over their skin',
            'a substance which is useful to humans', 'a substance which suppresses the growth of all fungus'])])
    return make('leaf-cutting-ants-and-fungus', 7, 'Leaf-cutting Ants and Fungus', b, [g1, g2, g3],
                {14: 'A', 15: 'B', 16: 'B', 17: 'A', 18: ('C', 'A'), 19: 'C', 20: 'E', 21: 'D', 22: 'C', 23: 'H', 24: 'F', 25: 'A', 26: 'C'})


def malaria():
    b = body([231, 232, 233, (234, 235), 236, 237], [
        ('1 1m Italians', '11m Italians'), ('permanentIy', 'permanently'), ('zones the', 'zones, the'), ('hereditary.In', 'hereditary. In'),
        ('malana.ltaly', 'malaria. Italy'), ('såccessful', 'successful'), ('In addition, ltaly', 'In addition, Italy'), ('campaigns.It', 'campaigns. It'),
        ('"ltalians', '"Italians'), ('1944.1t', '1944. It'), ('/ockefeller', 'Rockefeller'), ('SnowdenIs', "Snowden's"), ('rampant.It', 'rampant. It')])
    g1 = gap(14, 18, 'Complete the summary below using NO MORE THAN TWO WORDS from the passage.', [
        'Before the link between malaria and {14} was established, there were many popular theories circulating among the public, one of which points to {15}, the unclean air. The lack of proper treatment affected the country so badly that rural people in malaria-infested places had an extremely short {16}. The disease spread so quickly, especially in the south of Italy, thus giving rise to the idea that the disease was {17}. People believed in these theories until the mosquito was found to be the {18} in the 1880s.'])
    g2 = tf(19, ['The volunteers in the Italian experiments that provided assuring evidence were from all over Italy.',
                 "It's possible to come out of malarial zones alive.", 'The government successfully managed to give all people quinine medication.'])
    g3 = match(22, 'Which paragraph contains the following information? Write the correct letter, A–F.', [
        'A breakthrough in the theory of the cause of malaria', "A story for today's readers",
        "A description of an expert who didn't do anything to restrict the spread of disease",
        'A setback in the battle against malaria due to government policies', 'A description of how malaria affects the human body'], letters='ABCDEF')
    return make('malaria-combat-in-italy', 8, 'Malaria Combat in Italy', b, [g1, g2, g3],
                {14: ('mosquitoes', 'insects', 'mosquito', 'insect'), 15: 'miasma', 16: 'life expectancy', 17: 'hereditary', 18: ('real culprit', 'culprit'),
                 19: 'NOT GIVEN', 20: 'TRUE', 21: 'FALSE', 22: 'B', 23: 'F', 24: 'E', 25: 'D', 26: 'A'})


def graffiti():
    b = body([255, 256, 257, (258, 259), 260, 261, 262], [
        ('pervasive, as a result the', 'pervasive, as a result of the'), ('AIso', 'Also'), ('they ca become', 'they can become'),
        ('lead to move serious forms ofvandahsm', 'lead to more serious forms of vandalism'), ("as'tags'", "as 'tags'"), ('treatment.lf', 'treatment. If'),
        ('SurveiIIance', 'Surveillance'), ('A physical barriers', 'Physical barriers'), ('impact measures have', 'impact such measures have'), ('worst cases, they', 'worst cases, they'),
        ('prevent.In', 'prevent. In')])
    g1 = paragraphs(14, 'ABCDEFG', ['why chemically cleaning graffiti may cause damage', 'the benefit of a precautionary strategy for gentle removal',
                                    'the damaging and accumulative impact of graffiti on the community',
                                    'the need for different preventive measures to be taken to cope with graffiti',
                                    'a legal proposal made to the owner of the building against graffiti', 'the reasons for removing graffiti as soon as possible'])
    g2 = multi([20, 21], 'Which TWO statements are true concerning the removal of graffiti?', [
        'Cocktail removal can be safer than water treatment', 'A small patch trial is advisable before applying large-scale removal',
        'Chemical treatments are the most expensive way of removing graffiti', 'There are risks in both chemical and mechanical methods',
        'Mechanical removals are much more applicable than chemical treatments'], ['B', 'D'])
    g3 = multi([22, 23], 'Which TWO of the following preventive measures against graffiti are mentioned as effective in the passage?', [
        'organising more anti-graffiti movements in city communities', 'increasing police patrols on the street',
        'constructing new buildings with water-repelling material', 'installing more visible security cameras',
        'providing a whole new surface with a chemical coat'], ['B', 'D'])
    g4 = gap(24, 27, 'Complete the summary. Use NO MORE THAN TWO WORDS from the passage for each answer.', [
        'Ancient graffiti is of significance and records the {24}, with details of life in that period. The police can recognise newly committed incidents of graffiti by the signature, called a {25}, that they are familiar with. Operatives ought to comply with the relevant rules during the operation, and put on suitable {26}. Removal of graffiti from a new type of coated surface can be much more convenient, usually needing only low-pressure {27}.'])
    return make('is-graffiti-art-or-crime', 9, 'Is Graffiti Art or Crime?', b, [g1, g2, g3, g4],
                {14: 'D', 15: 'G', 16: 'B', 17: 'E', 18: 'C', 19: 'B', 24: ('social history', 'the social history'), 25: ('tag', 'tags'),
                 26: ('protective equipment', 'equipment'), 27: 'water'})


def deserts():
    b = body([290, 291, 292, 293, 294, 295, 296, 297, 298], [('the West Africa', 'West Africa')])
    g1 = paragraphs(14, 'ABCDEFGHI', ['the reference to irregular movement of particles', 'an account of productive land turning into a desert in the 20th century',
                                      'the types of deserts', 'the method of tackling the problems of deserts', 'the effect of migration on desertification',
                                      'the lack of agreement among scientists about the causes of desertification', 'an example of the fatal effects of farming practice'])
    g2 = tf(21, ['It is difficult to ascertain where the deserts begin in some areas.', 'Farming animals will increase soil erosion.',
                 'The most common cause of desertification is the lack of rainfall.', 'The problems in West Africa are yet to be solved.',
                 'The media is uninterested in the problems of desertification.',
                 'Technology for studying the relationship between people, livestock and desertification is yet to be invented.'])
    return make('how-deserts-are-formed', 10, 'How Deserts Are Formed', b, [g1, g2],
                {14: 'C', 15: 'E', 16: 'A', 17: 'I', 18: 'F', 19: 'H', 20: ('G', 'D'), 21: 'TRUE', 22: 'TRUE', 23: 'FALSE', 24: 'NOT GIVEN', 25: 'FALSE', 26: 'FALSE'})


def birds():
    b = body([350, 351, (352, 353), 354, 355, 356, 357], [
        ('that man as developed', 'that man has developed'), ('The seem also', 'They seem also'), ('powers arc the', 'powers are the'),
        ('to sec the', 'to see the'), ('one clay before', 'one day before'), ('birds arc blown', 'birds are blown')])
    heads = [('i', 'The best moment to migrate'), ('ii', 'The unexplained rejection of closer feeding grounds'), ('iii', 'The influence of weather on the migration route'),
             ('iv', 'Physical characteristics that allow birds to migrate'), ('v', 'The main reason why birds migrate'), ('vi', 'The best wintering grounds for birds'),
             ('vii', 'Research findings on how birds migrate'), ('viii', 'Successful migration despite trouble with wind'),
             ('ix', 'Contrast between long-distance migration and short-distance migration'), ('x', 'Mysterious migration despite lack of teaching')]
    g1 = match(14, 'Choose the correct heading for each paragraph from the list of headings below.', [f'Paragraph {c}' for c in 'ABCDEFG'],
               opts=options('List of Headings', heads))
    g2 = multi([21, 22], 'Which TWO of the following statements are true of bird migration?', [
        'Birds often fly further than they need to.', 'Birds travelling in family groups are safe.', 'Birds flying at night need less water.',
        'Birds have much sharper eyesight than humans.', 'Only shorebirds are resistant to strong winds.'], ['A', 'C'])
    g3 = gap(23, 26, 'Complete the sentences below using NO MORE THAN TWO WORDS from the passage.', [
        'It is a great mystery that young birds like cuckoos can find their wintering grounds without {23}.',
        'Evidence shows birds can tell directions like a {24} by observing the sun and the stars.',
        'One advantage for birds flying at night is that they can avoid contact with {25}.',
        'Laboratory tests show that birds can detect weather changes without {26} signs.'])
    return make('birds-migration', 11, 'Birds Migration', b, [g1, g2, g3],
                {14: 'iv', 15: 'v', 16: 'ii', 17: 'x', 18: 'vii', 19: 'i', 20: 'viii', 23: 'parental guidance', 24: 'compass',
                 25: ('predators', 'daytime predators'), 26: 'visible'})


def coastal():
    b = body([384, 385, 386, (387, 388), 389, 390, 391, 392, 393], [
        ('physical for of', 'physical form of'), ('sea evel', 'sea level'), ('occupation.lts', 'occupation. Its'), ('Humbeqestuary', 'Humber estuary'),
        ('BoatbuiIding', 'Boatbuilding'), ('recog-nised', 'recognised'), ('England.lts', 'England. Its')], letters=False)
    g1 = mcq(14, [
        ('What has caused public interest in coastal archaeology in recent years?', ["The rapid development of England's coastal archaeology",
            'The rising awareness of climate change', 'The discovery of an underwater forest', 'The systematic research conducted on coastal archaeological findings']),
        ('What does the passage say about the evidence of boats?', ["There's enough knowledge of the boatbuilding technology of the prehistoric people.",
            'Many of the boats discovered were found in harbours.', 'The use of boats had not been recorded for a thousand years.', 'Boats were first used for fishing.']),
        ('What can be discovered from the air?', ['Salt mines', 'Roman towns', 'Harbours', 'Fisheries'])])
    g2 = tf(17, ['England lost much of its land after the Ice Age due to the rising sea level.', 'The coastline of England has changed periodically.',
                 'Coastal archaeological evidence may be well protected by sea water.', 'The design of boats used by pre-modern people was very simple.',
                 'Similar boats were also discovered in many other European countries.', 'There are few documents relating to mineral exploitation.',
                 'Large passenger boats are causing increasing damage to the seashore.'])
    g3 = multi([24, 25, 26], 'Which THREE of the following statements are mentioned in the passage?', [
        'How coastal archaeology was originally discovered.', 'It is difficult to understand how many people lived close to the sea.',
        'How much the prehistoric communities understood climate change.', 'Our knowledge of boat evidence is limited.',
        'Some fishing grounds were converted to ports.', 'Human development threatens the archaeological remains.',
        'Coastal archaeology will become more important in the future.'], ['B', 'D', 'F'])
    return make('coastal-archaeology-of-britain', 12, 'Coastal Archaeology of Britain', b, [g1, g2, g3],
                {14: 'B', 15: 'C', 16: 'D', 17: 'TRUE', 18: 'FALSE', 19: 'TRUE', 20: 'FALSE', 21: 'NOT GIVEN', 22: 'TRUE', 23: 'TRUE'})


def music_speech():
    b = body([615, (618, 619, 620), (621, 622, 623, 624), (626, 627, 628), (629, 630)], [
        ('speciesl', "species' "), ('tones t the', 'tones to the'), ('infantslemotional', "infants' emotional"),
        ('music.lf', 'music. If'), ('AlternateIy', 'Alternately'), ('which Just happens', 'which just happens')])
    b[0]['runs'][0]['t'] += ' ' + tidy(re.sub(r'^\[p\d+\] ', '', LINES[616 - 1]))
    heads = [('i', 'Communication in music with animals'), ('ii', 'New discoveries on animal music'), ('iii', 'Music and language contrasted'),
             ('iv', 'Current research on music'), ('v', 'Music is beneficial for infants'), ('vi', 'Music transcends cultures'),
             ('vii', 'Look back at some of the historical theories'), ('viii', 'Are we genetically designed for music?')]
    g1 = match(27, 'The passage has five sections, A–E. Choose the correct heading for each section from the list of headings below.',
               [f'Section {c}' for c in 'ABCDE'], opts=options('List of Headings', heads))
    g2 = match(32, 'Match each person with the correct statement, A–G.', [
        'Steven Pinker', 'Musicologists', 'Greek philosopher Pythagoras', 'Schwartz, Howe, and Purves', 'Marc Hauser and Josh McDermott', 'Charles Rosen', 'Sandra Trehub'],
        opts=options('List of Statements', [('A', 'Music exists outside of the world it is created in.'), ('B', 'Music has a universal character despite cultural influences on it.'),
            ('C', 'Music is a necessity for humans.'), ('D', 'Music preference is related to the surrounding influences.'), ('E', 'He discovered the mathematical basis of music.'),
            ('F', "Music doesn't enjoy the same status of research interest as language."), ('G', 'Humans and monkeys have similar traits in perceiving sound.')]))
    g3 = mcq(39, [
        ('Why was the study of animal music inconclusive?', ["Animals don't have the same auditory system as humans.", 'Tests on animal music are limited.',
            "Animals can't make up new tunes.", "There aren't enough tests on a wide range of animals."]),
        ('What is the main theme of this passage?', ['Language and learning', 'The evolution of music', 'The role of music in human society', 'Music for animals'])])
    return make('music-language-we-all-speak', 13, 'Music: Language We All Speak', b, [g1, g2, g3],
                {27: ('iii', 'vi'), 28: ('iv', 'vii'), 29: ('vii', 'iv'), 30: ('ii', 'i'), 31: ('viii', 'v'),
                 32: 'F', 33: 'B', 34: 'E', 35: 'D', 36: 'G', 37: 'A', 38: 'C', 39: 'B', 40: 'C'})


def babies():
    b = body([669, 670, 671, 672, 673, (674, 675), 676], [
        ('England o investigate', 'England, to investigate'), ('ifs already', "it's already"), ('DaniePs', "Daniel's"), ('Piagetxs', "Piaget's"),
        ('lain Jackson', 'Iain Jackson'), ('31/2', '3½'), ('M.I.Ts', "M.I.T.'s"), ('"ltxs', '"It\'s'), ('21/2', '2½'), ('babyxs', "baby's")])
    g1 = tf(27, ["The baby's behaviour after being left alone is not surprising.", 'Parents are over-estimating what babies know.',
                 'Only 100 experiments have been done but they can prove the theories about what we know.', "Piaget's theory was rejected by parents in the 1920s.",
                 "Sylvain Sirois's conclusion on infants' cognition is similar to Piaget's.",
                 'Sylvain Sirois found serious flaws in the experimental designs by Baillargeon and Elizabeth Spelke.'])
    endings = [('A', 'before they are born.'), ('B', 'before they learn from experience.'), ('C', 'when they have seen the same thing for a while.'),
               ('D', 'when facing the possible and impossible events.'), ('E', 'when the previous things appear again in their lives.')]
    g2 = match(33, 'Complete each sentence with the correct ending, A–E, below.', [
        "Jean Piaget thinks infants younger than 9 months won't know that something exists", 'Jean Piaget thinks babies only get the knowledge',
        'Some cognitive scientists think babies have the mechanism to learn a language', 'Sylvain Sirois thinks that babies can reflect a response to stimuli that are novel',
        "Sylvain Sirois thinks babies' attention level will drop"], opts=options('Endings', endings))
    g3 = mcq(38, [
        ('What can we know about Daniel in the third paragraph?', ["Daniel's attention level rose when he saw a blue train.", "The child's attention fell when he was accustomed to the changes.",
            "The child's brain activity was monitored by special equipment.", 'The size of the train changed when it came out of the tunnel.']),
        ('What can we learn from the writer in the fourth paragraph?', ['The theories about what babies know have changed over time.',
            'Why the experiments that had been done before were rejected.', 'Infants have innate knowledge of the external environment.',
            'Piaget\'s “constructivist” theories were massively influential on parents.']),
        ('What can we learn from the argument about the experiment with the baby in the sixth paragraph?', ['Infants are attracted by the various colours of the trains all the time.',
            'Sylvain Sirois accuses current experiments of using misleading approaches.', 'Sylvain Sirois indicates that only impossible events make children interested.',
            "Sylvain Sirois suggests that novel things attract a baby's attention."])])
    return make('what-do-babies-know', 14, 'What Do Babies Know?', b, [g1, g2, g3],
                {27: 'TRUE', 28: 'NOT GIVEN', 29: 'FALSE', 30: 'NOT GIVEN', 31: 'TRUE', 32: 'FALSE', 33: 'B', 34: 'E', 35: 'A', 36: 'D', 37: 'C', 38: 'B', 39: 'A', 40: 'D'})


def world_languages():
    b = body([472, 473, 474, 475, 476, (477, 478), 479, (480, 481), 482, 483, 484], [
        ('to be out by', 'to die out by'), ('withanthropologists', 'with anthropologists'), ('af30,000', 'a £30,000'), ('r corded', 'recorded'),
        ('"l wrote', '"I wrote'), ('"l call', '"I call'), ('enough.It', 'enough. It'), ('them.It', 'them. It'), ('diversity But', 'diversity. But'), ('modem doesn', 'modern doesn')], letters=False)
    g1 = bank(27, 31, 'Complete the summary using the list of words, A–J, below.', [
        "Of the world's 6,500 living languages, about half are expected to become extinct. Most of the world's languages are spoken by a {27} of people. However, Professor Turin set up a project, WOLP, to prevent the {28} of these languages. The project provides communities with {29} to enable people to record their endangered languages. The oral tradition has a great cultural {30}. An important {31} between languages spoken by few people and languages with celebrated written documents existed in many communities."],
        [(k, v) for k, v in zip('ABCDEFGHIJ', ['similarity', 'significance', 'funding', 'minority', 'education', 'difference', 'education', 'diversity', 'majority', 'disappearance'])])
    g2 = tf(32, ['Turin argued that anthropologists and linguists usually think carefully before selecting an area to research.',
                 'Turin concluded that the Thangmi language had few similarities with other languages.',
                 'Turin has written that the 1000-page document was inappropriate for the Thangmi community.',
                 'Some Nepalese schools lack resources to devote to language teaching.'])
    g3 = mcq(36, [
        ('Why does Turin say people do PhDs on the apostrophe in French?', ['He believes that researchers have a limited role in the research of languages.',
            'He compares the methods of research into languages.', 'He thinks research should result in a diverse cultural outlook.', 'He holds that research into French should focus on more general aspects.']),
        ('What is discussed in the ninth paragraph?', ['Forces driving people to believe endangered languages can survive.', 'The community where people distrust language revival.',
            'The methods of research that have improved language restoration.', 'Initiatives the World Oral Literature Project is bringing to Israel.']),
        ("How is the WOLP's prospect?", ['It would not raise enough funds to achieve its aims.', 'It will help keep languages alive.', 'It will be embraced by a large number of people.',
            'It has a chance to succeed in protecting the endangered languages.']),
        ("What is Turin's main point about globalisation?", ['Globalisation is the main reason for endangered languages.', 'Globalisation has both advantages and disadvantages.',
            'We should have a more critical view of globalisation.', 'We should foremost protect our identity in the face of globalisation.']),
        ('What does Turin suggest that community people should do?', ['Learn other languages.', 'Only have a sense of identity.',
            'Keep up with modern society without losing their language.', 'Join the race to protect as many languages as possible but be realistic.'])])
    return make('the-future-of-the-worlds-languages', 38, "The Future of the World's Languages", b, [g1, g2, g3],
                {27: 'D', 28: 'J', 29: 'C', 30: 'B', 31: 'F', 32: 'FALSE', 33: 'NOT GIVEN', 34: 'TRUE', 35: 'NOT GIVEN', 36: 'A', 37: 'A', 38: 'D', 39: 'B', 40: 'C'},
                group='Tier A')


def block(label, answer, quote, why, trap=None):
    out = [P(R(f'✅ Câu {label} → {answer}', b=True)),
           P(R('Dẫn chứng:', b=True), R(f' “{quote}”')),
           P(R('Giải thích:', b=True), R(f' {why}'))]
    if trap:
        out.append(P(R('Bẫy:', b=True), R(f' {trap}')))
    return out


def explain(p):
    """Attach the Vietnamese explanations (focus_vi_*.py); every question must have one."""
    entries = dict(VI[p['slug']])
    for g in p['groups']:
        if g['type'] == 'multi':
            g['key']['explanation'] = block(g['label'], g['key']['answer'], *entries.pop(g['numbers'][0]))
    for n, k in p['key'].items():
        k['explanation'] = block(n, k['answer'], *entries.pop(int(n)))
    assert not entries, (p['slug'], list(entries))
    return p


def passages():
    return [explain(p) for p in [pencil(), skull(), pearl(), flood(), mother_tongue(), franklin(), ants(), malaria(), graffiti(), deserts(), birds(),
            coastal(), music_speech(), babies(), world_languages()]]
