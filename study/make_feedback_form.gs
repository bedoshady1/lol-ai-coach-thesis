/**
 * Builds the participant feedback form for the user study.
 *
 * How to use: open https://script.google.com, New project, paste this whole file,
 * set CONTACT (above makeFeedbackForm) to your contact email,
 * choose the function makeFeedbackForm, press Run, allow access, then read the
 * two links in the execution log (one to edit, one to send to testers).
 * The first page of the form is the information and consent; nothing else can be reached
 * without ticking every agreement box.
 *
 * Run it once. Running it again makes a second form.
 *
 * Question sources:
 *   IMI interest/enjoyment and pressure/tension, reworded to "that match".
 *   CORGIS (Denisova et al., 2020), SHORTENED: 13 of the 21 cognitive, performative and
 *     decision-making items. We removed near-duplicates; the kept items are worded as in the authors' file
 *     https://city.figshare.com/articles/dataset/9221843 (file "Data in Brief.xlsx", tab "CORGIS - Final").
 *     Emotional challenge left out, as in LeagueBot. The shortened set has not been validated.
 *   System Usability Scale (Brooke, 1996).
 *   Background, review, replay and final feedback questions: our own.
 *
 * SCORING (keep with the results)
 *   Enjoyment = mean of E1..E7, with E3 and E4 scored 8 - answer.
 *   Tension   = mean of T1..T5, with T1 and T3 scored 8 - answer.
 *   Challenge = mean per subscale, 1 to 7 (no reversed items). A subscale with a skipped item is not scored.
 *               Do not compare with published CORGIS sums.
 *   SUS       = odd items answer - 1, even items 5 - answer; sum x 2.5.
 *   Review items: report each one on its own.
 *   Order of IMI items in the form: E1 T2 E3 T1 E5 T4 E2 T3 E6 T5 E4 E7.
 */

var IMI_MIXED = [
  'I enjoyed playing that match very much.',                                    // E1
  'I felt very tense while playing.',                                           // T2
  'I thought it was a boring match.',                                           // E3 reversed
  'I did not feel nervous at all while playing.',                               // T1 reversed
  'I would describe that match as very interesting.',                           // E5
  'I was anxious while playing.',                                               // T4
  'That match was fun to play.',                                                // E2
  'I was very relaxed while playing.',                                          // T3 reversed
  'I thought that match was quite enjoyable.',                                  // E6
  'I felt pressured while playing.',                                            // T5
  'That match did not hold my attention at all.',                               // E4 reversed
  'While I was playing that match, I was thinking about how much I enjoyed it.' // E7
];

var CORGIS_COGNITIVE = [
  'Succeeding in the game required much planning',
  'I had to memorise a lot of different things when playing the game',
  'Playing the game requires great effort',
  'I felt challenged when playing the game',
  'I had lots of different things to think about at once in the game',
  'I had to constantly keep track of what was going on in the game',
  'I had to think actively when playing the game'
];

var CORGIS_PERFORMATIVE = [
  'I had to react quickly when playing the game',
  'Thinking fast was an important part of the game',
  'I had to make snap decisions when playing the game'
];

var CORGIS_DECISION = [
  'There were some decisions in the game that I regretted',
  'I had to make difficult choices in the game',
  'The game made me think hard about my decisions'
];

var REVIEW_ITEMS = [
  'The review helped me understand what happened in my match.',
  'I know what to try in my next match.',
  'I trust what the review told me.',
  'The review made me feel encouraged.',
  'The review made me feel frustrated or blamed.',
  'The review was useful to me.',
  'The review was easy to understand.'
];

var SUS_ITEMS = [
  'I think that I would like to use this system frequently.',
  'I found the system unnecessarily complex.',
  'I thought the system was easy to use.',
  'I think that I would need the support of a technical person to be able to use this system.',
  'I found the various functions in this system were well integrated.',
  'I thought there was too much inconsistency in this system.',
  'I would imagine that most people would learn to use this system very quickly.',
  'I found the system very cumbersome to use.',
  'I felt very confident using the system.',
  'I needed to learn a lot of things before I could get going with this system.'
];

var REPORT_PARTS = [
  'Main points to work on',
  'What I did well and the encouragement',
  'Comments about my team',
  'Key fight notes and verdicts',
  'Item advice',
  'Charts and numbers'
];

// BEFORE RUNNING: put the address participants can write to with questions or complaints.
// The script stops until this is changed, so a form is never sent out with a blank contact.
var CONTACT = 'REPLACE_WITH_YOUR_CONTACT_EMAIL';

function makeFeedbackForm() {
  if (CONTACT.indexOf('REPLACE_') === 0) {
    throw new Error('Set CONTACT (line above makeFeedbackForm) to your contact email, then run again.');
  }
  var form = FormApp.create('AI Post-Match Coach: tester feedback');
  form.setDescription(
    'Bachelor thesis study, German International University. ' +
    'Please read the information and consent on this page first. You must agree to it to continue. ' +
    'Do not write your name or Riot ID anywhere in this form. Use your participant code. ' +
    'There are no right or wrong answers, and you can skip any question about your experience.\n\n' +
    'This study is not endorsed by Riot Games and does not reflect the views of Riot Games ' +
    'or anyone officially involved in producing or managing League of Legends.');
  form.setCollectEmail(false);
  form.setProgressBar(true);

  // 0. Information and consent (first page, before everything else)
  consent_(form);

  var session = form.addPageBreakItem().setTitle('Your session');
  form.addTextItem().setTitle('Participant code').setRequired(true);
  choice_(form, 'Session number', ['1', '2'], true);
  choice_(form, 'In this session, did you review your match with the AI report?', ['Yes', 'No'], true);
  var part = form.addMultipleChoiceItem().setTitle('Which part are you filling in now?').setRequired(true);

  // A. Background
  var a = form.addPageBreakItem().setTitle('A. About you (asked once)');
  form.addTextItem().setTitle('How old are you?');
  choice_(form, 'How long have you played League of Legends?',
    ['Less than 1 year', '1 to 2 years', '3 to 5 years', 'More than 5 years']);
  choice_(form, 'How many games do you play in a typical week?',
    ['1 to 5', '6 to 15', '16 to 30', 'More than 30']);
  choice_(form, 'What is your usual rank?',
    ['Unranked', 'Iron', 'Bronze', 'Silver', 'Gold', 'Platinum', 'Emerald', 'Diamond', 'Master or higher']);
  choice_(form, 'What is your main role?', ['Top', 'Jungle', 'Mid', 'Bot', 'Support', 'No main role']);
  choice_(form, 'Have you used a coaching app or site for the game before?', ['Yes', 'No']);
  form.addTextItem().setTitle('If yes, which one?');

  // B. After the review (both conditions)
  var b = form.addPageBreakItem().setTitle('B. After the review')
    .setHelpText('"The review" means what you just looked at: the AI report, or the end screen and match history.');
  scales_(form, REVIEW_ITEMS, 7, 'Strongly disagree', 'Strongly agree');

  // C. After match 2 (both conditions)
  var c = form.addPageBreakItem().setTitle('C. About the match you just played')
    .setHelpText('Answer about your second match of this session.');
  scales_(form, IMI_MIXED, 7, 'Not at all true', 'Very true');
  form.addSectionHeaderItem().setTitle('Challenge')
    .setHelpText('In these sentences "the game" means the match you just played.');
  scales_(form, CORGIS_COGNITIVE.concat(CORGIS_PERFORMATIVE, CORGIS_DECISION),
    7, 'Strongly disagree', 'Strongly agree');
  form.addSectionHeaderItem().setTitle('One last question about this match');
  scales_(form, ['I want to play another match now.'], 7, 'Strongly disagree', 'Strongly agree');

  // D. Usability (coach session)
  var d = form.addPageBreakItem().setTitle('D. Using the report page')
    .setHelpText('"The system" means the AI report page.');
  scales_(form, SUS_ITEMS, 5, 'Strongly disagree', 'Strongly agree');

  // E. Final feedback
  var e = form.addPageBreakItem().setTitle('E. Your feedback on the coach');
  form.addGridItem().setTitle('How useful was each part of the report?')
    .setRows(REPORT_PARTS)
    .setColumns(['Not useful', 'Slightly', 'Moderately', 'Very useful', 'Did not look at it']);
  text_(form, 'Which part of the report was most useful? Why?');
  text_(form, 'Was anything in the report wrong, unfair or annoying? What?');
  text_(form, 'How did the comments about your team make you feel?');
  text_(form, 'How did your two sessions feel different?');
  text_(form, 'Did you change anything in your next match because of the report? What?');
  choice_(form, 'Would you use this coach after your own games?', ['Yes', 'Maybe', 'No']);
  text_(form, 'Why or why not?');
  text_(form, 'What would you change or add?');

  // Each part ends the form instead of running into the next one.
  // setGoToPage on a break applies to the page BEFORE that break.
  [b, c, d, e].forEach(function (pageBreak) {
    pageBreak.setGoToPage(FormApp.PageNavigationType.SUBMIT);
  });
  part.setChoices([
    part.createChoice('A. About you (session 1 only)', a),
    part.createChoice('B. After the review', b),
    part.createChoice('C. After my second match', c),
    part.createChoice('D. Usability (only after the session with the AI report)', d),
    part.createChoice('E. Final feedback (after session 2)', e)
  ]);

  Logger.log('Edit the form: ' + form.getEditUrl());
  Logger.log('Send this link to testers: ' + form.getPublishedUrl());
}

// Consent page. Headings follow the GIU consent form template, with the text written for this study
// (the template's own text is about a different study). Wording of facts follows the information sheet.
function consent_(form) {
  form.addSectionHeaderItem().setTitle('Information and consent')
    .setHelpText('Study: Enhancing Gaming Experience Through AI Coaching (bachelor thesis).\n' +
      'Researcher: Abdelrhman Shady, German International University, Cairo.\n' +
      'Supervisors: Dr. Amal Abdelkarim and Dr. Youmna.');
  section_(form, 'Description',
    'You are invited to take part in a research study on an AI coach for League of Legends. After a match, ' +
    'the tool reads the match record and writes a report with advice, encouragement and notes on key fights. ' +
    'The study asks whether this changes how players experience the game, and what in the report is useful or wrong. ' +
    'You are not being tested. Your skill is not judged.');
  section_(form, 'Time involvement',
    'Two sessions of about 90 minutes each, on different days. In each session you play two normal games, ' +
    'review the first one, and answer short questionnaires like this form. In one session you review with the ' +
    'AI report, in the other without it. At the end there may be a short interview.');
  section_(form, 'Data collection',
    'We collect: your Riot ID and server, used only to request your match from Riot Games (it is not typed into this form); ' +
    'the match record (champions, kills, items, gold, positions and similar game data; it also contains data about ' +
    'the other players, which we do not use or publish); your answers to this form, including background answers such ' +
    'as age and rank; notes from the session; and, only if you agree below, an audio recording of the interview. ' +
    'The tool does not read chat and does not record your screen. You never give us your password.');
  section_(form, 'Risks and benefits',
    'The AI advice can be wrong; treat it as a suggestion. Feedback about your play, or the match itself, may be ' +
    'frustrating or stressful. Playing for a long time can tire your eyes or wrists, and you can take breaks at any time. ' +
    'Other players in a match may behave badly, which is outside the researcher\'s control. You may or may not find the ' +
    'feedback helpful. There is no payment. Whether or not you take part will not affect your grades.');
  section_(form, 'How your data is protected',
    'Your answers are stored under a participant code, not your name; the list linking codes to names is kept ' +
    'separately. The report is written by an AI model running on the researcher\'s own computer, so your match data is ' +
    'not sent to an AI company. This form is hosted by Google Forms, and only the researcher can open the answers. ' +
    'Supervisors and examiners may see data without names. Your name, Riot ID and contact details are deleted when ' +
    'the study is finished. The thesis reports results without your name or Riot ID.');
  section_(form, 'Participant\'s rights',
    'Taking part is voluntary. You can stop at any time, skip any question, or withdraw without giving a reason and ' +
    'without any penalty. You can ask for your data to be deleted until the results are written up; after that it is ' +
    'part of results that no longer identify you.');
  section_(form, 'Contact information',
    'If you have questions, concerns or complaints about this research, contact: ' + CONTACT);

  form.addMultipleChoiceItem().setTitle('Questionnaire and feedback data (select one)')
    .setChoiceValues([
      'I allow my anonymized questionnaire responses, ratings and feedback to be used and published as part of this research study.',
      'I do not allow my questionnaire responses, ratings and feedback to be published.'])
    .setRequired(true);
  form.addMultipleChoiceItem().setTitle('Audio recording of the interview (select one)')
    .setChoiceValues([
      'I allow the interview to be audio-recorded for research documentation purposes.',
      'I do not allow the interview to be audio-recorded.'])
    .setRequired(true);
  form.addMultipleChoiceItem().setTitle('Quotes (select one)')
    .setChoiceValues([
      'Short quotes of what I write or say may be used without my name.',
      'Do not use quotes from me.'])
    .setRequired(true);

  // Each statement is its own required box, so the form cannot be continued unless all are ticked.
  agree_(form, 'I have read and understood the information above.');
  agree_(form, 'I understand that taking part is voluntary and that I can stop or withdraw at any time without penalty.');
  agree_(form, 'I understand that the advice is written by an AI and can be wrong.');
  agree_(form, 'I agree that my answers, and the match data requested with my Riot ID, are collected and used as described above.');
  agree_(form, 'By ticking this box I confirm that I agree to the terms and conditions and agree to take part.');
}

function section_(form, title, text) {
  form.addSectionHeaderItem().setTitle(title).setHelpText(text);
}

function agree_(form, text) {
  form.addCheckboxItem().setTitle('Consent').setChoiceValues([text]).setRequired(true);
}

function choice_(form, title, values, required) {
  form.addMultipleChoiceItem().setTitle(title).setChoiceValues(values).setRequired(!!required);
}

function scales_(form, titles, top, lowLabel, highLabel) {
  titles.forEach(function (title) {
    form.addScaleItem().setTitle(title).setBounds(1, top).setLabels(lowLabel, highLabel);
  });
}

function text_(form, title) {
  form.addParagraphTextItem().setTitle(title);
}
