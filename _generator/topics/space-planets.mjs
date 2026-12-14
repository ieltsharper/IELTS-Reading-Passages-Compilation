// Space & Planets topic (Reading Passages 1–3 from Actual Test Vol 3, 4, 5, 8): where each part of each unit is in the source file.
// Block numbers come from `node _generator/list-blocks.mjs <questions.docx>`; each [index, 'start of text'] pair
// is checked against the file (after the fixes below), so a changed source stops the build.
// Sources (owner, 2026-12-14): IELTS_Reading_Space_and_Planets.docx and Space_and_Planets_One-shot_Answer_Key.docx
// (key: BƯỚC 1–3 with a "✅ Câu n → answer" paragraph per question, then the evidence / explanation / trap lines).
// As for Food & Health: the Source / Topic lines and the cover table are not shown; the key's notes go in the
// collapsed "Hướng dẫn One-Shot". The source has no Lower / Mid / Upper bands (it says so).
const SPACE = 'Space Exploration';
const MARS = 'Mars';
const PLANETS = 'Planets & Astronomy';
const MAGNETISM = 'Astronomy & Magnetism';

// The word lists of Units 3 and 4 are printed in columns separated by runs of spaces; tabs are put in so that the
// generator reads one option per cell (same words, same order).
const sp = (n) => ' '.repeat(n);
const tabs = (block, pairs) => pairs.map(([before, n, after]) => ({ block, find: before + sp(n) + after, replace: before + '\t' + after }));

export default {
  topic: 'Space & Planets',
  slug: 'space-planets',
  numberLabel: 'Unit',
  groups: [SPACE, MARS, PLANETS, MAGNETISM],
  keyFormat: 'boxes',
  questionsFile: 'IELTS_Reading_Space_and_Planets.docx',
  keyFile: 'Space_and_Planets_One-shot_Answer_Key.docx',
  fixes: [
    // Unit 3 has the same title as Unit 2 in the source; the cover table and the key call it "Life on Mars? (terraforming)".
    { block: 104, find: 'Life on Mars?', replace: 'Life on Mars? (terraforming)' },
    // Unit 3 word list: columns separated by spaces.
    ...tabs(157, [['cover', 15, 'B\t'], ['create', 10, 'C\t'], ['increase', 10, 'E\t'], ['land', 13, 'F\t'], ['power', 13, 'H\t'], ['rise', 14, 'I\t']]),
    // Unit 4 word list: same.
    ...tabs(202, [['pull', 10, 'B\t'], ['ice', 10, 'C\t'], ['light', 10, 'E\t'], ['Milky Way', 10, 'F\t']]),
    // Unit 5: the paragraph labels "(1) ……" become heading-question markers "1 ……" above each paragraph.
    ...[209, 211, 213, 215, 217, 219, 221].map((b, i) => ({ block: b, find: `(${i + 1})\t`, replace: `${i + 1} ` })),
  ],
  passages: [
    {
      unit: 1,
      group: SPACE,
      slug: 'unit-01-should-space-be-explored-by-robots-or-by-humans',
      title: [6, 'Should space be explored'],
      body: [[9, 'A\tThe advisability'], [14, 'F\tBut if space']],
      groups: [
        { type: 'match', title: [16, 'Questions 14–19'], intro: [[17, 'Reading Passage 2 has'], [19, 'Write the correct']], options: [21, 'List of Headings'], items: [[23, '14\tParagraph A'], [28, '19\tParagraph F']] },
        { type: 'multi', title: [29, 'Questions 20–21'], intro: [[30, 'Choose TWO'], [31, 'Write the correct']], choose: 2, items: [[32, 'According to the writer'], [37, 'E\tRobots will become']], stemWithoutNumbers: true },
        { type: 'gap', title: [38, 'Questions 22–26'], intro: [[39, 'Complete the summary'], [41, 'Write your answers']], content: [[43, 'Humans in space'], [43, 'Humans in space']] },
      ],
    },
    {
      unit: 2,
      group: MARS,
      slug: 'unit-02-life-on-mars',
      title: [47, 'Life on Mars?'],
      body: [[50, 'A\tWhen scientists'], [57, 'H\tBut would']],
      groups: [
        { type: 'match', title: [59, 'Questions 27–32'], intro: [[60, 'Reading Passage 3 has'], [62, 'Write the correct']], items: [[63, '27\tevidence'], [68, '32\ta possibility']], letters: 'ABCDEFGH' },
        { type: 'mcq', title: [69, 'Questions 33–36'], intro: [[70, 'Choose the correct'], [71, 'Write the correct']], items: [[72, '33\tThe 18th'], [91, 'D\tMartian crystals']] },
        { type: 'ynng', title: [92, 'Questions 37–40'], intro: [[93, 'Do the following'], [97, 'NOT GIVEN']], items: [[98, '37\tLowell'], [101, '40\tSpanish']] },
      ],
    },
    {
      unit: 3,
      group: MARS,
      slug: 'unit-03-life-on-mars-terraforming',
      title: [104, 'Life on Mars? (terraforming)'],
      body: [[107, 'Terraforming may'], [114, 'Terraforming Mars,']],
      groups: [
        { type: 'ynng', title: [116, 'Questions 27–31'], intro: [[117, 'Do the following'], [121, 'NOT GIVEN']], items: [[122, '27\tPictures'], [126, '31\tTerraforming']] },
        { type: 'mcq', title: [127, 'Questions 32–35'], intro: [[128, 'Choose the correct'], [129, 'Write the correct']], items: [[130, '32\tWhich one'], [149, 'D\tTo demonstrate']] },
        { type: 'bank', title: [150, 'Questions 36–40'], intro: [[151, 'Complete the summary'], [152, 'Write the correct']], content: [[154, 'One method'], [154, 'One method']], options: [157, 'A\tcover'], tabColumns: true, optionsAfter: true },
      ],
    },
    {
      unit: 4,
      group: PLANETS,
      slug: 'unit-04-theories-of-planet-formation-questioned',
      title: [161, 'Theories of planet'],
      body: [[164, 'A\tThe traditional'], [172, 'I\tIn response']],
      groups: [
        { type: 'match', title: [174, 'Questions 27–32'], intro: [[175, 'Reading Passage 3 has'], [177, 'Write the correct']], items: [[178, '27\tthe significance'], [183, '32\tdescription']], letters: 'ABCDEFGHI' },
        { type: 'match', title: [184, 'Questions 33–37'], intro: [[185, 'Complete each sentence'], [186, 'Write the correct']], options: [193, 'A\tgaseous'], optionsAfter: true, items: [[187, '33\tTraditionally'], [191, '37\tAlan P Boss']] },
        { type: 'bank', title: [195, 'Questions 38–40'], intro: [[196, 'Complete the summary'], [197, 'Write the correct']], content: [[199, 'The core-accretion'], [199, 'The core-accretion']], options: [202, 'A\tgravitational'], tabColumns: true, optionsAfter: true },
      ],
    },
    {
      unit: 5,
      group: MAGNETISM,
      slug: 'unit-05-william-gilbert-and-magnetism',
      title: [206, 'William Gilbert'],
      body: [[209, '1 '], [222, 'His research method']],
      groups: [
        { type: 'headings', title: [223, 'Questions 1–7'], intro: [[224, 'Reading Passage 1 has'], [226, 'Write the correct']], options: [228, 'List of Headings'] },
        { type: 'tfng', title: [237, 'Questions 8–10'], intro: [[238, 'Do the following'], [242, 'NOT GIVEN']], items: [[243, '8\tHe is less'], [245, '10\tHe lost']] },
        { type: 'multi', title: [247, 'Questions 11–13'], intro: [[248, 'Choose THREE'], [249, 'Write the correct']], choose: 3, items: [[250, 'Which THREE'], [256, 'F\tThere are two']], stemWithoutNumbers: true },
      ],
    },
  ],
};
