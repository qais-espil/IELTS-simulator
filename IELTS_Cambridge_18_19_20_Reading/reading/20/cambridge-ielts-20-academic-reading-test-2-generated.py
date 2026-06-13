# -*- coding: utf-8 -*-
import re
import tkinter as tk
from tkinter import ttk, messagebox

# ------------------------------------------------------------
# IELTS Reading Simulation - Cambridge IELTS 20 Academic Reading Test 2
# ------------------------------------------------------------
# Generated from scripting source: scripting/20/cambridge-ielts-20-academic-reading-test-2.json
# Renderer reference: IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py
# Correct answers were not plainly available in the scripting files,
# so submit follows the reference fallback and counts answered questions.
# ------------------------------------------------------------

PRIMARY_BG = "#ffffff"
PANEL_BG = "#f7f7f9"
BAR_BG = "#fafafa"
BTN_BG = "#eeeeee"
HOVER_BG = "#dbeafe"
DANGER = "#dc2626"
NOTE_YELLOW = "#fff9c4"
HL_YELLOW = "#fff59d"
ACTIVE_BLUE = "#2563eb"
EMPTY_BLACK = "#111111"
ANSWERED_WHITE = "#ffffff"

ANSWER_KEY = {}
ORDERLESS_GROUPS = [([23, 24], []), ([25, 26], [])]

TEST_DATA = {1: {'title': 'Manatees',
     'passage': 'Manatees, also known as sea cows, are aquatic mammals that belong to a group of '
                'animals called Sirenia. This group also contains dugongs. Dugongs and manatees look '
                'quite alike - they are similar in size, colour and shape, and both have flexible '
                'flippers for forelimbs. However, the manatee has a broad, rounded tail, whereas the '
                'dugongs is fluked, like that of a whale. There are three species of manatees: the West '
                'Indian manatee (Trichechus manatus), the African manatee (Trichechus senegalensis) and '
                'the Amazonian manatee (Trichechus inunguis).\n'
                'Unlike most mammals, manatees have only six bones in their neck – most others, '
                'including humans and giraffes, have seven. This short neck allows a manatee to move '
                'its head up and down, but not side to side. To see something on its left or its right, '
                'a manatee must turn its entire body, steering with its flippers. Manatees have '
                'pectoral flippers but no back limbs, only a tail for propulsion. They do have pelvic '
                'bones, however – a leftover from their evolution from a four-legged to a fully aquatic '
                'animal. Manatees share some visual similarities to elephants. Like elephants, manatees '
                'have thick, wrinkled skin. They also have some hairs covering their bodies which help '
                'them sense vibrations in the water around them.\n'
                'Seagrasses and other marine plants make up most of a manatee’s diet. Manatees spend '
                'about eight hours each day grazing and uprooting plants. They eat up to 15% of their '
                'weight in food each day. African manatees are omnivorous – studies have shown that '
                'molluscs and fish make up a small part of their diets. West Indian and Amazonian '
                'manatees are both herbivores.\n'
                'Manatees’ teeth are all molars - flat, rounded teeth for grinding food. Due to '
                'manatees’ abrasive aquatic plant diet, these teeth get worn down and they eventually '
                'fall out, so they continually grow new teeth that get pushed forward to replace the '
                'ones they lose. Instead of having incisors to grasp their food, manatees have lips '
                'which function like a pair of hands to help tear food away from the seafloor.\n'
                'Manatees are fully aquatic, but as mammals, they need to come up to the surface to '
                'breathe. When awake, they typically surface every two to four minutes, but they can '
                'hold their breath for much longer. Adult manatees sleep underwater for 10-12 hours a '
                'day, but they come up for air every 15-20 minutes. Active manatees need to breathe '
                'more frequently. It’s thought that manatees use their muscular diaphragm and breathing '
                'to adjust their buoyancy. They may use diaphragm contractions to compress and store '
                'gas in folds in their large intestine to help them float.\n'
                'The West Indian manatee reaches about 3.5 metros long and weighs on average around 500 '
                'kilo grammes. It moves between fresh water and salt water, taking advantage of coastal '
                'mangroves and coral reefs, rivers, lakes and inland lagoons. There are two subspecies '
                'of West Indian manatee: the Antillean manatee is found in waters from the Bahamas to '
                'Brazil, whereas the Florida manatee is found in US waters, although some individuals '
                'have been recorded in the Bahamas. In winter, the Florida manatee is typically '
                'restricted to Florida. When the ambient water temperature drops below 20°C, it takes '
                'refuge in naturally and artificially warmed water, such as at the warm-water outfalls '
                'from powerplants.\n'
                'The African manatee is also about 3.5 metros long and found in the sea along the west '
                'coast of Africa, from Mauritania down to Angola. The species also makes use of rivers, '
                'with the mammals seen in landlocked countries such as Mali and Niger. The Amazonian '
                'manatee is the smallest species, though it is still a big animal. It grows to about '
                '2.5 metros long and 350 kilo grammes. Amazonian manatees favour calm, shallow waters '
                'that are above 23°C This species is found in fresh water in the Amazon Basin in '
                'Brazil, as well as in Colombia, Ecuador and Peru.\n'
                'All three manatee species are endangered or at a heightened risk of extinction. The '
                'African manatee and Amazonian manatee are both listed as Vulnerable by the '
                'International Union for Conservation of Nature (IUCN). It is estimated that 140,000 '
                'Amazonian manatees were killed between 1935 and 1954 for their meat, fat and skin, '
                'with the latter used to make leather. In more recent years, African manatee decline '
                'has been tied to incidental capture in fishing nets and hunting. Manatee hunting is '
                'now illegal in every country the African species is found in.\n'
                'The two subspecies of West Indian manatee are listed as Endangered by the IUCN. Both '
                'are also expected to undergo a decline of 20% over the next 40 years. A review of '
                'almost 1,800 cases of entanglement in fishing nets and of plastic consumption among '
                'marine mammals in US waters from 2009 to 2020 found that at least 700 cases involved '
                'manatees. The chief cause of death in Florida manatees is boat strikes. However, laws '
                'in certain parts of Florida now limit boat speeds during winter, allowing slow-moving '
                'manatees more time to respond.',
     'qrange': (1, 13),
     'sections': [{'label': 'Questions 1-6 - Completion',
                   'type': 'entry',
                   'intro': 'Questions 1-6\n'
                            'Complete the notes below.\n'
                            'Choose\n'
                            'ONE WORD AND/OR A NUMBER\n'
                            'from the passage for each answer.\n'
                            'Appearance\n'
                            '- look similar to dugongs, but with a differently shaped',
                   'questions': {1: 'elow. Choose ONE WORD AND/OR A NUMBER from the passage for each '
                                    'answer. Appearance - look similar to dugongs, but with a '
                                    'differently shaped ____ Movement - have fewer neck bones than most '
                                    'mammals - need to use their',
                                 2: 'Movement - have fewer neck bones than most mammals - need to use '
                                    'their ____ to help to turn their bodies around in order to look '
                                    'sideways - sense vibrations in the water by means of',
                                 3: 'to help to turn their bodies around in order to look sideways - '
                                    'sense vibrations in the water by means of ____ on their skin '
                                    'Feeding - eat mainly aquatic vegetation, such as',
                                 4: 'on their skin Feeding - eat mainly aquatic vegetation, such as '
                                    '____ - grasp and pull up plants with their',
                                 5: '- grasp and pull up plants with their ____ Breathing - come to the '
                                    'surface for air every 2-4 minutes when awake and every 15-20 while '
                                    'sleeping - may regulate the',
                                 6: 'Breathing - come to the surface for air every 2-4 minutes when '
                                    'awake and every 15-20 while sleeping - may regulate the ____ of '
                                    'their bodies by using muscles of diaphragm to store air '
                                    'internally'}},
                  {'label': 'Questions 7-13 - True False Not Given',
                   'type': 'radio',
                   'options': ['TRUE', 'FALSE', 'NOT GIVEN'],
                   'intro': 'Questions 7-13\n'
                            'Do the following statements agree with the information given in Reading '
                            'Passage?\n'
                            'in boxes\n'
                            'on your answer sheet, write\n'
                            'TRUE\n'
                            'if the statement agrees with the information\n'
                            'FALSE\n'
                            'if the statement contradicts the information\n'
                            'NOT GIVEN\n'
                            'if there is no information on this',
                   'questions': {7: 'West Indian manatees can be found in a variety of different '
                                    'aquatic habitats.',
                                 8: 'The Florida manatee lives in warmer waters than the Antillean '
                                    'manatee.',
                                 9: 'The African manatee’s range is limited to coastal waters between '
                                    'the West African countries of Mauritania and Angola.',
                                 10: 'The extent of the loss of Amazonian manatees in the mid-twentieth '
                                     'century was only revealed many years later.',
                                 11: 'It is predicted that West Indian manatee populations will fall in '
                                     'the coming decades.',
                                 12: 'The risk to manatees from entanglement and plastic consumption '
                                     'increased significantly in the period 2009-2020.',
                                 13: 'There is some legislation in place which aims to reduce the '
                                     'likelihood of boat strikes on manatees in Florida.'}}]},
 2: {'title': 'Procrastination',
     'passage': 'A psychologist explains why we put off important tasks and how we can break this '
                'habit\n'
                'A\n'
                'Procrastination is the habit of delaying a necessary task, usually by focusing on less '
                'urgent, more enjoyable, and easier activities instead. We all do it from time to time. '
                'We might be composing a message to a friend who we have to let down, or putting '
                'together an important report for college or work, we’re doing our best to avoid doing '
                'the job at hand, but deep down we know that we should just be getting on with it. '
                'Unfortunately, berating ourselves won’t stop us procrastinating again. In fact, it’s '
                'one of the worst things we can do. This matters because, as my research shows, '
                'procrastination doesn’t just waste time, but is actually linked to other problems, '
                'too.\n'
                'B\n'
                'Contrary to popular belief, procrastination is not due to laziness or poor time '
                'management. Scientific studies suggest procrastination is, in fact, caused by poor '
                'mood management. This makes sense if we consider that people are more likely to put '
                'off starting or completing tasks that they are really not keen to do. If just thinking '
                'about the task threatens our sense of self-worth or makes us anxious, we will be more '
                'likely to put it off. Research involving brain imaging has found that areas of the '
                'brain linked to detection of threats and emotion regulation are actually different in '
                'people who chronically procrastinate compared to those who don’t procrastinate '
                'frequently.\n'
                'C\n'
                'Tasks that are emotionally loaded or difficult, such as preparing for exams, are prime '
                'candidates for procrastination. People with low self-esteem are more likely to '
                'procrastinate. Another group of people who tend to procrastinate are perfectionists, '
                'who worry their work will be judged harshly by others. We know that if we don’t finish '
                'that report or complete those home repairs, then what we did can’t be evaluated. When '
                'we avoid such tasks, we also avoid the negative emotions associated with them. This is '
                'rewarding, and it conditions us to use procrastination to repair our mood. If we '
                'engage in more enjoyable tasks instead, we get another mood boost. In the long run, '
                'however, procrastination isn’t an effective way of managing emotions. The ‘mood '
                'repair’ we experience is temporary. Afterwards, people tend to be left with a sense of '
                'guilt that not only increases their negative mood, but also reinforces their tendency '
                'to procrastinate.\n'
                'D\n'
                'So why is this such a problem? When most people think of the costs of procrastination, '
                'they think of the toll on productivity. For example, studies have shown that '
                'procrastination negatively impacts on student performance. But putting off reading '
                'textbooks and writing essays may affect other areas of students’ lives. In one study '
                'of over 3,000 German students over a six-month period, those who reported '
                'procrastinating over their university work were also more likely to engage in '
                'study-related misconduct, such as cheating and plagiarism. But the behaviour that '
                'procrastination was most closely linked with was using fraudulent excuses to get '
                'deadline extensions. Other research shows that employees on average spend almost a '
                'quarter of their workday procrastinating, and again this is linked with negative '
                'outcomes. In fact, in one US survey of over 22,000 employees, participants who said '
                'they regularly procrastinated had less annual income and less employment stability. '
                'For every one-point increase on a measure of chronic procrastination, annual income '
                'decreased by US$15,000.\n'
                'E\n'
                'Procrastination also correlates with serious health and well-being problems. A '
                'tendency to procrastinate is linked to poor mental health, including higher levels of '
                'depression and anxiety. Across numerous studies, I’ve found people who regularly '
                'procrastinate report a greater number of health issues, such as headaches, flu and '
                'colds, and digestive issues. They also experience higher levels of stress and poor '
                'sleep quality. They are less likely to practise healthy behaviours, such as eating a '
                'healthy diet and regularly exercising, and use destructive coping strategies to manage '
                'their stress. In one study of over 700 people, I found people prone to procrastination '
                'had a 63% greater risk ofpoor heart health after accounting for other personality '
                'traits and demographics.\n'
                'F\n'
                'Finding better ways of managing our emotions is one route out of the vicious cycle of '
                'procrastination. An important first step is to manage our environment and how we view '
                'the task. There are a number of evidence-based strategies that can help us fend off '
                'distractions that can occupy our minds when we should be focusing on the thing we '
                'should be getting on with. For example, reminding ourselves about why the task is '
                'important and valuable can increase positive feelings towards it. Forgiving ourselves '
                'and feeling compassion when we procrastinate can help break the procrastination cycle. '
                'We should admit that we feel bad, but not be overly critical of ourselves. We should '
                'remind ourselves that we’re not the first person to procrastinate, nor the last. Doing '
                'this can take the edge off the negative feelings we have about ourselves when we '
                'procrastinate. This can all make it easier to get back on track.',
     'qrange': (14, 26),
     'sections': [{'label': 'Questions 14-16 - Matching',
                   'type': 'combo',
                   'choices': ['A', 'B', 'C', 'D', 'E', 'F'],
                   'intro': 'Questions 14-16\n'
                            'Reading Passage has six paragraphs,\n'
                            'Which paragraph contains the following information?\n'
                            'Write the correct letter,\n'
                            'A-F,\n'
                            'in boxes on your answer sheet.\n'
                            'NB\n'
                            'You may use any letter more than once.\n'
                            'A\n'
                            'B\n'
                            'C\n'
                            'D\n'
                            'E\n'
                            'F',
                   'questions': {14: 'mention of false assumptions about why people procrastinate',
                                 15: 'reference to the realisation that others also procrastinate',
                                 16: 'neurological evidence of a link between procrastination and '
                                     'emotion'}},
                  {'label': 'Questions 17-22 - Completion',
                   'type': 'entry',
                   'intro': 'Questions 17-22\n'
                            'Complete the summary below.\n'
                            'Choose\n'
                            'ONE WORD ONLY\n'
                            'from the passage for each answer.\n'
                            'Write your answers in boxes on your answer sheet.\n'
                            'What makes us procrastinate?\n'
                            'Many people think that procrastination is the result of',
                   'questions': {17: 'wer. Write your answers in boxes on your answer sheet. What makes '
                                     'us procrastinate? Many people think that procrastination is the '
                                     'result of ____ Others believe it to be the result of an inability '
                                     'to organise time efficiently. But scientific studies suggest that '
                                     'procrastination is actually due to poor mood management. The '
                                     'tasks we are most likely to put off are those that could damage '
                                     'our self-esteem or cause us to feel',
                                 18: '_ Others believe it to be the result of an inability to organise '
                                     'time efficiently. But scientific studies suggest that '
                                     'procrastination is actually due to poor mood management. The '
                                     'tasks we are most likely to put off are those that could damage '
                                     'our self-esteem or cause us to feel ____ . when we think about '
                                     'them. Research comparing chronic procrastinators with other '
                                     'people even found differences in the brain regions associated '
                                     'with regulating emotions and identifying',
                                 19: '_ . when we think about them. Research comparing chronic '
                                     'procrastinators with other people even found differences in the '
                                     'brain regions associated with regulating emotions and identifying '
                                     '____ . Emotionally loaded and difficult tasks often cause us to '
                                     'procrastinate. Getting ready to take',
                                 20: '_ . Emotionally loaded and difficult tasks often cause us to '
                                     'procrastinate. Getting ready to take ____ might be a typical '
                                     'example of one such task. People who are likely to procrastinate '
                                     'tend to be either',
                                 21: '_ might be a typical example of one such task. People who are '
                                     'likely to procrastinate tend to be either ____ or those with low '
                                     'self-esteem. Procrastination is only a short-term measure for '
                                     'managing emotions. It’s often followed by a feeling of',
                                 22: '_ or those with low self-esteem. Procrastination is only a '
                                     'short-term measure for managing emotions. It’s often followed by '
                                     'a feeling of ____ , which worsens our mood and leads to more '
                                     'procrastination.'}},
                  {'label': 'Questions 23-24 - Choose Two',
                   'type': 'choose_two',
                   'choices': ['A', 'B', 'C', 'D', 'E'],
                   'intro': 'Which TWO comparisons between employees who often procrastinate and those '
                            'who do not are mentioned in the text?\n'
                            'A  Their salaries are lower.\n'
                            'B  The quality of their work is inferior.\n'
                            'C  They don’t keep their jobs for as long.\n'
                            'D  They don’t enjoy their working lives as much.\n'
                            'E  They have poorer relationships with colleagues.',
                   'questions': {23: 'First letter', 24: 'Second letter'}},
                  {'label': 'Questions 25-26 - Choose Two',
                   'type': 'choose_two',
                   'choices': ['A', 'B', 'C', 'D', 'E'],
                   'intro': 'Which TWO recommendations for getting out of a cycle of procrastination '
                            'does the writer give?\n'
                            'A  not judging ourselves harshly\n'
                            'B  setting ourselves manageable aims\n'
                            'C  rewarding ourselves for tasks achieved\n'
                            'D  prioritising tasks according to their importance\n'
                            'E  avoiding things that stop us concentrating on our tasks',
                   'questions': {25: 'First letter', 26: 'Second letter'}}]},
 3: {'title': 'Invasion of the Robot Umpires',
     'passage': 'A few years ago, Fred DeJesus from Brooklyn, New York became the first umpire in a '
                'minor league baseball game to use something called the Automated Ball-Strike System '
                '(ABS), often referred to as the ‘rob-umpire’. Instead of making any judgments himself '
                'about a strike*, DeJesus had decisions fed to him through an earpiece, connected to a '
                'modified missile-tracking system. The contraption looked like a large black pizza box '
                'with one glowing green eye, it was mounted above the press stand.\n'
                'Major League Baseball (MLB), who had commissioned the system, wanted human umpires to '
                'announce the calls, just as they would have done in the past. When the first pitch '
                'came in, a recorded voice told DeJesus it was a strike. Previously, calling a strike '
                'was a judgment call on the part of the umpire. Even if the batter does not hit the '
                'ball, a pitch that passes through the ‘strike zone’ (an imaginary zone about seventeen '
                'inches wide, stretching from the batter’s knees to the middle of his chest) is '
                'considered a strike. During that first game, when DeJesus announced calls, there was '
                'no heckling and no shouted disagreement. Nobody said a word.\n'
                'For a hundred and fifty years or so, the strike zone has been the game’s animating '
                'force - countless arguments between a team’s manager and the umpire have taken place '
                'over its boundaries and whether a ball had crossed through it. The rules of play have '
                'evolved in various stages. Today, everyone knows that you may scream your disagreement '
                'in an umpire’s face, but you must never shout personal abuse at them or touch them. '
                'That’s a no-no. When the robe-umpires came, however, the arguments stopped.\n'
                'During the first robe-umpire season, players complained about some strange calls. In '
                'response, MLB decided to tweak the dimensions of the zone, and the following year the '
                'consensus was that ABS is profoundly consistent. MLB says the device is near-perfect, '
                'precise to within fractions of an inch. “It’ll reduce controversy in the game, and be '
                'good for the game,” says Rob Manfred, who is Commissioner for MLB. But the question is '
                'whether controversy is worth reducing, or whether it is the sign of a human hand.\n'
                'A human, at least, yells back. When I spoke with Frank Viola, a coach for a North '
                'Carolina team, he said that ABS works as designed, but that it was also unforgiving '
                'and pedantic, almost legalistic. “Manfred is a lawyer,” Viola noted. Some pitchers '
                'have complained that, compared with a humans, the robot’s strike zone seems too '
                'precise. Viola was once a major-league player himself. When he was pitching, he '
                'explained, umpires rewarded skill. “Throw it where you aimed, and it would be a '
                'strike, even if it was an inch or two outside. There was a dialogue between pitcher '
                'and umpire.”\n'
                'The executive tasked with running the experiment for MLB is Morgan Sword, who’s in '
                'charge of baseball operations. According to Sword, ABS was part of a larger project to '
                'make baseball more exciting since executives are terrified of losing younger fans, as '
                'has been the case with horse racing and boxing. He explains how they began the process '
                'by asking fans what version of baseball they found most exciting. The results showed '
                'that everyone wanted more action: more hits, more defense, more baserunning. This type '
                'of baseball essentially hasn’t existed since the 1960s, when the hundred-mile-an-hour '
                'fastball, which is difficult to hit and control, entered the game. It flattened the '
                'game into strikeouts, walks, and home runs - a type of play lacking much action.\n'
                'Sword’s team brainstormed potential fixes. Any rule that existed, they talked about '
                'changing - from changing the bats to changing the geometry of the field. But while all '
                'of these were ruled out as potential fixes, ABS was seen as a perfect vehicle for '
                'change. According to Sword, once you get the technology right, you can load any strike '
                'zone you want into the system. “It might be a triangle, or a blob, or something shaped '
                'like Texas. Over time, as baseball evolves, ABS can allow the zone to change with '
                'it.”\n'
                '“In the past twenty years, sports have moved away from judgment calls. Soccer has '
                'Video Assistant Referees (for offside decisions, for example). Tennis has Hawk-Eye '
                '(for line calls, for example). For almost a decade, baseball has used instant replay '
                'on the base paths. This is widely liked, even if the precision can sometimes cause '
                'problems. But these applications deal with something physical: bases, lines, goals. '
                'The boundaries of action are precise, delineated like the keys of a piano. This is not '
                'the case with ABS and the strike zone. Historically, a certain discretion has been '
                'appreciated.”\n'
                'I decided to email Alva Noe, a professor at Berkeley University and a baseball fan, '
                'for his opinion. “Hardly a day goes by that I don’t wake up and run through the '
                'reasons that this [robe-umpires] is such a terrible idea,” he replied. He later told '
                'me, “This is part of a movement to use algorithms to take the hard choices of living '
                'out of life.” Perhaps he’s right. We watch baseball to kill time, not to maximize it. '
                'Some players I have met take a dissenting stance toward the robots too, believing that '
                'accuracy is not the answer.\n'
                'According to Joe Russo, who plays for a New Jersey team, “With technology, people just '
                'want everything to be perfect. That’s not reality. I think perfect would be weird. '
                'Your teams are always winning, work is always just great, there’s always money in your '
                'pocket, your car never breaks down. What is there to talk about?”\n'
                '*strike: a strike is when the batter swings at a ball and misses or when the batter '
                'does not swing at a ball that passes through the strike zone.',
     'qrange': (27, 40),
     'sections': [{'label': 'Questions 27-32 - Yes No Not Given',
                   'type': 'radio',
                   'options': ['YES', 'NO', 'NOT GIVEN'],
                   'intro': 'Questions 27-32\n'
                            'Do the following statements agree with the claims of the writer in Reading '
                            'Passage?\n'
                            'In boxes on your answer sheet, write\n'
                            'YES\n'
                            'if the statement agrees with the claims of the writer\n'
                            'NO\n'
                            'if the statement contradicts the claims of the writer\n'
                            'NOT GIVEN\n'
                            'if it is impossible to say what the writer thinks about this',
                   'questions': {27: 'When DeJesus first used ABS, he shared decision-making about '
                                     'strikes with it.',
                                 28: 'MLB considered it necessary to amend the size of the strike zone '
                                     'when criticisms were received from players.',
                                 29: 'MLB is keen to justify the money spent on improving the accuracy '
                                     'of ABS’s calculations.',
                                 30: 'The hundred-mile-an-hour fastball led to a more exciting style of '
                                     'play.',
                                 31: 'The differing proposals for alterations to the baseball bat led '
                                     'to fierce debate on Sword’s team.',
                                 32: 'ABS makes changes to the shape of the strike zone feasible.'}},
                  {'label': 'Questions 33-37 - Summary Drag Drop',
                   'type': 'summary_drag_drop',
                   'intro': 'Questions 33-37\n'
                            'Complete the summary using the list ofphrases,\n'
                            'A-H,\n'
                            'below.\n'
                            'Write the correct letter,\n'
                            'A-H\n'
                            ', in boxes on your answer sheet.\n'
                            'Calls by the umpire\n'
                            'Even after ABS was developed, MLB still wanted human umpires to shout out '
                            'decisions as they had in their',
                   'summary_title': 'Calls by the umpire',
                   'word_options': [('A',
                                     'ball is considered a strike when the batter does not hit it and '
                                     'it crosses through a <input> extending approximately from the '
                                     'batter’s knee to his chest.'),
                                    ('B', 'numerous disputes'),
                                    ('C', 'team tactics'),
                                    ('D', 'subjective assessment'),
                                    ('E', 'widespread approval'),
                                    ('F', 'former roles'),
                                    ('G', 'total silence'),
                                    ('H', 'perceived area')],
                   'summary_items': [(33,
                                      'Complete the summary using the list ofphrases, A-H, below. Write '
                                      'the correct letter, A-H , in boxes on your answer sheet. Calls '
                                      'by the umpire Even after ABS was developed, MLB still wanted '
                                      'human umpires to shout out decisions as they had in their',
                                      '. The umpire’s job had, at one time, required a'),
                                     (34,
                                      '_ . The umpire’s job had, at one time, required a',
                                      'about whether a ball was a strike. A ball is considered a strike '
                                      'when the batter does not hit it and it crosses through a'),
                                     (35,
                                      '_ about whether a ball was a strike. A ball is considered a '
                                      'strike when the batter does not hit it and it crosses through a',
                                      'extending approximately from the batter’s knee to his chest. In '
                                      'the past,'),
                                     (36,
                                      '_ extending approximately from the batter’s knee to his chest. '
                                      'In the past,',
                                      'over strike calls were not uncommon, but today everyone accepts '
                                      'the complete ban on pushing or shoving the umpire. One '
                                      'difference, however, is that during the first game DeJesus used '
                                      'ABS, strike calls were met with'),
                                     (37,
                                      '_ over strike calls were not uncommon, but today everyone '
                                      'accepts the complete ban on pushing or shoving the umpire. One '
                                      'difference, however, is that during the first game DeJesus used '
                                      'ABS, strike calls were met with',
                                      '')],
                   'questions': {33: 'Answer for question 33',
                                 34: 'Answer for question 34',
                                 35: 'Answer for question 35',
                                 36: 'Answer for question 36',
                                 37: 'Answer for question 37'}},
                  {'label': 'Questions 38-40 - MCQ',
                   'type': 'mcq',
                   'questions': {38: {'prompt': 'What does the writer suggest about ABS in the fifth '
                                                'paragraph?',
                                      'options': ['It is bound to make key decisions that are wrong.',
                                                  'It may reduce some of the appeal of the game.',
                                                  'It will lead to the disappearance of human umpires.',
                                                  'lt may increase calls for the rules of baseball to '
                                                  'be changed.']},
                                 39: {'prompt': 'Morgan Sword says that the introduction of ABS',
                                      'options': ['was regarded as an experiment without a guaranteed '
                                                  'outcome.',
                                                  'was intended to keep up with developments in other '
                                                  'sports.',
                                                  'was a response to changing attitudes about the role '
                                                  'of sport.',
                                                  'was an attempt to ensure baseball retained a young '
                                                  'audience.']},
                                 40: {'prompt': 'Why does the writer include the views of Not and '
                                                'Russo?',
                                      'options': ['to show that attitudes to technology vary widely',
                                                  'to argue that people have unrealistic expectations '
                                                  'of sport',
                                                  'to indicate that accuracy is not the same thing as '
                                                  'enjoyment',
                                                  'to suggest that the number of baseball fans needs to '
                                                  'increase']}}}]}}


class IELTSReadingApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("IELTS Reading - Cambridge IELTS 20 Academic Reading Test 2")
        self.geometry("1280x780")
        self.minsize(1000, 650)
        self.configure(bg=PRIMARY_BG)

        self.part = 1
        self.current_q = TEST_DATA[1]["qrange"][0]
        self.timer = 60 * 60
        self.timer_job = None

        self.answers = {part: {} for part in TEST_DATA}
        self.flags = {
            part: {q: False for q in range(TEST_DATA[part]["qrange"][0], TEST_DATA[part]["qrange"][1] + 1)}
            for part in TEST_DATA
        }

        self.note_counter = 0
        self.notes_by_part = {part: {} for part in TEST_DATA}
        self.current_note_tag = None
        self.note_panel_visible = False
        self.nav_btns = {}

        self.heading_drop_widgets = {}
        self.heading_option_widgets = {}
        self.heading_options_by_value = {}
        self.heading_drag_ghost = None
        self.heading_drag_value = None

        self.summary_drop_widgets = {}
        self.summary_option_widgets = {}
        self.summary_options_by_value = {}
        self.summary_drag_ghost = None
        self.summary_drag_value = None

        self._setup_style()
        self._topbar()
        self._main_area()
        self._bottombar()
        self._build_part(1)
        self._start_timer()

        self.bind("<F11>", self._toggle_fullscreen)
        self.bind("<Escape>", self._exit_fullscreen)

    # ---------------- UI setup ----------------

    def _setup_style(self):
        try:
            style = ttk.Style(self)
            style.theme_use("clam")
            style.configure("TButton", padding=(8, 4), font=("Segoe UI", 10))
            style.configure("TEntry", padding=(4, 4))
            style.configure("TCombobox", padding=(4, 4))
        except Exception:
            pass

    def _topbar(self):
        bar = tk.Frame(self, bg=BAR_BG, height=48)
        bar.pack(fill="x", side="top")
        bar.pack_propagate(False)

        tk.Label(bar, text="IELTS Reading", bg=BAR_BG, font=("Segoe UI", 11, "bold")).pack(side="left", padx=14)
        tk.Label(bar, text="Cambridge IELTS 20 Academic Reading Test 2", bg=BAR_BG, fg="#555", font=("Segoe UI", 10)).pack(side="left", padx=4)

        self.timer_lbl = tk.Label(bar, text="60:00", bg=BAR_BG, font=("Segoe UI", 12, "bold"))
        self.timer_lbl.pack(side="right", padx=14)

        ttk.Button(bar, text="Submit", command=self._submit).pack(side="right", padx=8)
        ttk.Button(bar, text="Reset", command=self._reset_answers).pack(side="right", padx=8)

    def _main_area(self):
        pw = tk.PanedWindow(self, orient="horizontal", bg=PRIMARY_BG, sashwidth=6)
        pw.pack(fill="both", expand=True)

        self.left = tk.Frame(pw, bg=PRIMARY_BG)
        pw.add(self.left, minsize=540)

        self.passage_title = tk.Label(self.left, text="", bg=PRIMARY_BG, font=("Segoe UI", 14, "bold"))
        self.passage_title.pack(anchor="w", padx=16, pady=(8, 4))

        lf = tk.Frame(self.left, bg=PRIMARY_BG)
        lf.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        self.passage = tk.Text(lf, wrap="word", bg=PRIMARY_BG, relief="flat", font=("Segoe UI", 11), padx=8, pady=8)
        lscroll = ttk.Scrollbar(lf, command=self.passage.yview)
        self.passage.configure(yscrollcommand=lscroll.set)
        self.passage.pack(side="left", fill="both", expand=True)
        lscroll.pack(side="right", fill="y")

        self.passage.tag_configure("hl", background=HL_YELLOW)
        self.passage.tag_configure("hl_note", background=HL_YELLOW, underline=True)

        self.menu = tk.Menu(self, tearoff=0)
        self.menu.add_command(label="Highlight", command=lambda: self._highlight("add"))
        self.menu.add_command(label="Add Note", command=self._add_note_to_selection)
        self.menu.add_separator()
        self.menu.add_command(label="Remove highlight", command=lambda: self._highlight("rem"))
        self.menu.add_command(label="Clear note", command=self._clear_note_for_selection)

        self.passage.bind("<Button-3>", self._context_menu_popup)
        self.passage.bind("<Control-Button-1>", self._context_menu_popup)
        self.passage.bind("<Button-1>", self._maybe_open_note_from_click)

        self.right = tk.Frame(pw, bg=PANEL_BG)
        pw.add(self.right, minsize=460)

        hdr = tk.Frame(self.right, bg=PANEL_BG)
        hdr.pack(fill="x", padx=12, pady=(6, 0))
        self.q_header = tk.Label(hdr, text="", bg=PANEL_BG, font=("Segoe UI", 12, "bold"))
        self.q_header.pack(side="left")

        self.notes_btn = ttk.Button(hdr, text="Notes", command=self._toggle_notes)
        self.notes_btn.pack(side="right", padx=6)

        wrap = tk.Frame(self.right, bg=PANEL_BG)
        wrap.pack(fill="both", expand=True, padx=8, pady=8)

        self.canvas = tk.Canvas(wrap, bg=PANEL_BG, bd=0, highlightthickness=0)
        vbar = ttk.Scrollbar(wrap, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=vbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        vbar.pack(side="right", fill="y")

        self.inner = tk.Frame(self.canvas, bg=PANEL_BG)
        self.inner_window = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.inner.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", self._resize_inner)
        self.canvas.bind_all("<MouseWheel>", self._mousewheel)

        self._build_notes_panel()

    def _build_notes_panel(self):
        self.notes_frame = tk.Frame(self.right, bg=NOTE_YELLOW, bd=1, relief="solid")
        top_row = tk.Frame(self.notes_frame, bg=NOTE_YELLOW)
        top_row.pack(fill="x")
        self.note_title_lbl = tk.Label(top_row, text="Notes", bg=NOTE_YELLOW, font=("Segoe UI", 10, "bold"))
        self.note_title_lbl.pack(side="left", padx=8, pady=4)
        tk.Button(top_row, text="A-", bd=0, bg=NOTE_YELLOW, command=self._hide_note_panel).pack(side="right", padx=6, pady=4)

        self.notes_txt = tk.Text(self.notes_frame, height=8, width=38, wrap="word", font=("Segoe UI", 10))
        self.notes_txt.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        save_row = tk.Frame(self.notes_frame, bg=NOTE_YELLOW)
        save_row.pack(fill="x", pady=(0, 8))
        ttk.Button(save_row, text="Save", command=self._save_current_note_text).pack(side="right", padx=8)

    def _bottombar(self):
        bar = tk.Frame(self, bg=BAR_BG, height=62)
        bar.pack(fill="x", side="bottom")
        bar.pack_propagate(False)

        for p in sorted(TEST_DATA):
            ttk.Button(bar, text=f"Part {p}", command=lambda part=p: self._build_part(part)).pack(
                side="left", padx=(12 if p == 1 else 6, 6), pady=8
            )

        self.nav_wrap = tk.Frame(bar, bg=BAR_BG)
        self.nav_wrap.pack(side="left", fill="x", expand=True, padx=10)

        ttk.Button(bar, text=">", width=3, command=self._next).pack(side="right", padx=(0, 12), pady=6)
        ttk.Button(bar, text="<", width=3, command=self._prev).pack(side="right", padx=(2, 6), pady=6)

    def _resize_inner(self, event):
        try:
            self.canvas.itemconfigure(self.inner_window, width=event.width)
        except Exception:
            pass

    def _mousewheel(self, event):
        try:
            widget = self.focus_get()
            if widget is self.passage:
                return
            if self.canvas.winfo_containing(event.x_root, event.y_root) in self.canvas.winfo_children() or self.canvas.winfo_containing(event.x_root, event.y_root) == self.canvas:
                self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        except Exception:
            pass

    # ---------------- Timer ----------------

    def _start_timer(self):
        self._tick_timer()

    def _tick_timer(self):
        m, s = divmod(self.timer, 60)
        self.timer_lbl.config(text=f"{m:02d}:{s:02d}", fg=DANGER if self.timer <= 300 else "#111")
        if self.timer <= 0:
            self._submit()
            return
        self.timer -= 1
        self.timer_job = self.after(1000, self._tick_timer)

    # ---------------- Part/question rendering ----------------

    def _clear_inner(self):
        for w in self.inner.winfo_children():
            w.destroy()

    def _part_question_numbers(self, part):
        nums = []
        for section in TEST_DATA[part]["sections"]:
            nums.extend(section["questions"].keys())
        return sorted(nums)

    def _build_part(self, part: int):
        self._store_open_notes_if_any()
        self.part = part
        self._clear_inner()
        self._hide_note_panel()

        data = TEST_DATA[part]
        self.passage_title.config(text=data["title"])
        self._set_text(self.passage, self._format_passage_text(data["passage"]))
        self._prepare_heading_drop_zones_for_part(part)

        nums = self._part_question_numbers(part)
        self.q_header.config(text=f"Questions {nums[0]}-{nums[-1]}")

        for section in data["sections"]:
            tk.Label(
                self.inner,
                text=section["label"],
                bg=PANEL_BG,
                font=("Segoe UI", 11, "bold"),
                wraplength=560,
                justify="left",
            ).pack(anchor="w", padx=8, pady=(8, 4))

            stype = section["type"]

            # Special interactive blocks render their own prompts/options
            # so they match the IELTS website layout and do not duplicate text.
            if section.get("intro") and stype not in ("entry", "combo", "choose_two", "heading_drag_drop", "summary_drag_drop"):
                tk.Label(
                    self.inner,
                    text=section["intro"],
                    bg=PANEL_BG,
                    wraplength=560,
                    justify="left",
                    font=("Segoe UI", 10),
                ).pack(anchor="w", padx=32, pady=(0, 6))
            if stype == "entry":
                self._q_block_inline_entry_section(section)
            elif stype == "radio":
                for q, prompt in section["questions"].items():
                    self._q_block_radio(q, prompt, section["options"])
            elif stype == "combo":
                self._q_block_matching_table(section)
            elif stype == "heading_drag_drop":
                self._q_block_heading_drag_drop(section)
            elif stype == "summary_drag_drop":
                self._q_block_summary_drag_drop(section)
            elif stype == "choose_two":
                self._q_block_choose_two(section)
            elif stype == "mcq":
                for q, info in section["questions"].items():
                    self._q_block_mcq(q, info["prompt"], info["options"])

        first_q, last_q = data["qrange"]
        self._rebuild_nav(first_q, last_q)
        if not (first_q <= self.current_q <= last_q):
            self.current_q = first_q
        self._refresh_nav()
        self._load_notes_for_part(part)
        self.canvas.yview_moveto(0)

    # ---------------- Matching headings drag/drop ----------------

    def _prepare_heading_drop_zones_for_part(self, part):
        """Embed drop boxes inside the passage for matching-headings questions."""
        self.heading_drop_widgets = {}
        self.heading_option_widgets = {}
        self.heading_options_by_value = {}

        heading_sections = [
            section for section in TEST_DATA[part]["sections"]
            if section.get("type") == "heading_drag_drop"
        ]
        if not heading_sections:
            return

        self.passage.config(state="normal")
        try:
            passage_text = TEST_DATA[part]["passage"]
            matches = list(re.finditer(r"(?m)^([A-G])\n", passage_text))
            for section in heading_sections:
                qnums = sorted(section["questions"].keys())
                pairs = list(zip(qnums, matches))
                # Insert from bottom to top so original character indexes stay valid.
                for q, match in reversed(pairs):
                    paragraph_letter = match.group(1)
                    index = f"1.0 + {match.start()} chars"
                    zone = self._make_heading_drop_zone(q, paragraph_letter)
                    # The embedded widget appears just before the paragraph letter, as on the website.
                    self.passage.window_create(index, window=zone, padx=0, pady=4)
                    self.passage.insert(f"{index} + 1 chars", "\n")
        finally:
            self.passage.config(state="disabled")

    def _make_heading_drop_zone(self, qnum, paragraph_letter):
        frame = tk.Frame(
            self.passage,
            bg="#ffffff",
            bd=1,
            relief="groove",
            highlightbackground="#777777",
            highlightthickness=1,
            cursor="hand2",
        )
        frame.configure(width=760, height=42)
        frame.pack_propagate(False)

        q_lbl = tk.Label(
            frame,
            text=str(qnum),
            bg="#ffffff",
            bd=1,
            relief="solid",
            width=3,
            font=("Segoe UI", 11, "bold"),
        )
        q_lbl.pack(side="left", padx=(10, 8), pady=7)

        answer_lbl = tk.Label(
            frame,
            text="Drop heading here",
            bg="#ffffff",
            fg="#666666",
            font=("Segoe UI", 10, "italic"),
            anchor="w",
            justify="left",
        )
        answer_lbl.pack(side="left", fill="x", expand=True, padx=(0, 8))

        clear_btn = ttk.Button(frame, text="Clear", width=7, command=lambda qq=qnum: self._clear_heading_answer(qq))
        clear_btn.pack(side="right", padx=(0, 8), pady=7)

        for widget in (frame, q_lbl, answer_lbl):
            widget.bind("<Button-1>", lambda e, qq=qnum: self._drop_selected_heading_on_zone(qq))

        self.heading_drop_widgets[qnum] = {
            "frame": frame,
            "q_lbl": q_lbl,
            "answer_lbl": answer_lbl,
            "clear_btn": clear_btn,
            "paragraph_letter": paragraph_letter,
        }
        return frame

    def _heading_options_from_section(self, section):
        options = section.get("heading_options") or []
        if options:
            return list(options)

        # Fallback parser for older embedded data that stored the list in intro text.
        parsed = []
        for line in (section.get("intro") or "").splitlines():
            line = line.strip()
            match = re.match(r"^(i{1,3}|iv|v|vi{0,3}|ix)\.\s+(.+)$", line, re.IGNORECASE)
            if match:
                parsed.append((match.group(1), match.group(2)))
        return parsed

    def _q_block_heading_drag_drop(self, section):
        options = self._heading_options_from_section(section)
        self.heading_options_by_value = {value: text for value, text in options}

        intro = tk.Label(
            self.inner,
            text=section.get("intro", ""),
            bg=PANEL_BG,
            wraplength=560,
            justify="left",
            font=("Segoe UI", 11, "italic"),
        )
        intro.pack(anchor="w", padx=32, pady=(0, 10))

        tk.Label(
            self.inner,
            text="List of Headings",
            bg=PANEL_BG,
            font=("Segoe UI", 11, "bold"),
        ).pack(anchor="w", padx=32, pady=(4, 4))

        help_lbl = tk.Label(
            self.inner,
            text="Drag a heading onto the matching box in the passage. You can also click a heading, then click a drop box.",
            bg=PANEL_BG,
            fg="#555555",
            wraplength=560,
            justify="left",
            font=("Segoe UI", 10, "italic"),
        )
        help_lbl.pack(anchor="w", padx=32, pady=(0, 6))

        list_box = tk.Frame(self.inner, bg="#ffffff", bd=1, relief="solid")
        list_box.pack(fill="x", padx=32, pady=(0, 10))

        self.heading_option_widgets = {}
        for value, label_text in options:
            row = tk.Frame(list_box, bg="#ffffff", bd=1, relief="groove", cursor="hand2")
            row.pack(fill="x", padx=8, pady=4)

            value_lbl = tk.Label(row, text=f"{value}.", bg="#ffffff", width=5, font=("Segoe UI", 10, "bold"))
            value_lbl.pack(side="left", padx=(8, 4), pady=8)

            text_lbl = tk.Label(
                row,
                text=label_text,
                bg="#ffffff",
                anchor="w",
                justify="left",
                wraplength=450,
                font=("Segoe UI", 10, "bold"),
            )
            text_lbl.pack(side="left", fill="x", expand=True, padx=(0, 8), pady=8)

            used_lbl = tk.Label(row, text="", bg="#ffffff", fg="#666666", font=("Segoe UI", 9, "italic"))
            used_lbl.pack(side="right", padx=8)

            self.heading_option_widgets[value] = {
                "row": row,
                "value_lbl": value_lbl,
                "text_lbl": text_lbl,
                "used_lbl": used_lbl,
            }

            for widget in (row, value_lbl, text_lbl):
                widget.bind("<ButtonPress-1>", lambda e, v=value: self._start_heading_drag(e, v))
                widget.bind("<B1-Motion>", self._move_heading_drag)
                widget.bind("<ButtonRelease-1>", self._end_heading_drag)
                widget.bind("<Double-Button-1>", lambda e, v=value: self._select_heading_value(v))

        self._refresh_heading_drag_ui()

    def _select_heading_value(self, value):
        self.heading_drag_value = value
        self._refresh_heading_drag_ui(selected=value)

    def _drop_selected_heading_on_zone(self, qnum):
        if self.heading_drag_value:
            self._assign_heading_answer(qnum, self.heading_drag_value)
            self.heading_drag_value = None
            self._refresh_heading_drag_ui()

    def _start_heading_drag(self, event, value):
        self.heading_drag_value = value
        self._refresh_heading_drag_ui(selected=value)
        self._destroy_heading_drag_ghost()

        text = self.heading_options_by_value.get(value, value)
        ghost = tk.Toplevel(self)
        ghost.overrideredirect(True)
        ghost.attributes("-topmost", True)
        tk.Label(
            ghost,
            text=f"{value}. {text}",
            bg="#ffffff",
            relief="solid",
            bd=1,
            font=("Segoe UI", 10, "bold"),
            padx=10,
            pady=6,
        ).pack()
        ghost.geometry(f"+{event.x_root + 12}+{event.y_root + 12}")
        self.heading_drag_ghost = ghost

    def _move_heading_drag(self, event):
        if self.heading_drag_ghost:
            self.heading_drag_ghost.geometry(f"+{event.x_root + 12}+{event.y_root + 12}")

    def _end_heading_drag(self, event):
        value = self.heading_drag_value
        target_q = None
        for q, info in self.heading_drop_widgets.items():
            widget = info["frame"]
            x1 = widget.winfo_rootx()
            y1 = widget.winfo_rooty()
            x2 = x1 + widget.winfo_width()
            y2 = y1 + widget.winfo_height()
            if x1 <= event.x_root <= x2 and y1 <= event.y_root <= y2:
                target_q = q
                break

        self._destroy_heading_drag_ghost()
        if value and target_q is not None:
            self._assign_heading_answer(target_q, value)
            self.heading_drag_value = None
        self._refresh_heading_drag_ui(selected=self.heading_drag_value)

    def _destroy_heading_drag_ghost(self):
        if self.heading_drag_ghost:
            try:
                self.heading_drag_ghost.destroy()
            except Exception:
                pass
            self.heading_drag_ghost = None

    def _assign_heading_answer(self, qnum, value):
        # Matching headings are one-use in this UI: moving a heading clears it from any old box.
        for q in list(self.answers[self.part].keys()):
            if self.answers[self.part].get(q) == value:
                self.answers[self.part].pop(q, None)
        self.answers[self.part][qnum] = value
        self.current_q = qnum
        self._refresh_nav()
        self._refresh_heading_drag_ui()

    def _clear_heading_answer(self, qnum):
        self.answers[self.part].pop(qnum, None)
        self.current_q = qnum
        self._refresh_nav()
        self._refresh_heading_drag_ui()

    def _refresh_heading_drag_ui(self, selected=None):
        if not self.heading_drop_widgets and not self.heading_option_widgets:
            return

        used_by_value = {}
        for q, value in self.answers[self.part].items():
            if value in self.heading_options_by_value:
                used_by_value[value] = q

        for q, info in self.heading_drop_widgets.items():
            value = self.answers[self.part].get(q, "")
            if value:
                heading_text = self.heading_options_by_value.get(value, value)
                info["answer_lbl"].config(
                    text=f"{value}. {heading_text}",
                    fg="#111111",
                    font=("Segoe UI", 10, "bold"),
                )
                info["frame"].config(bg="#f8fafc", highlightbackground=ACTIVE_BLUE)
                info["q_lbl"].config(bg="#eff6ff")
                info["answer_lbl"].config(bg="#f8fafc")
                info["clear_btn"].state(["!disabled"])
            else:
                info["answer_lbl"].config(
                    text="Drop heading here",
                    fg="#666666",
                    font=("Segoe UI", 10, "italic"),
                    bg="#ffffff",
                )
                info["frame"].config(bg="#ffffff", highlightbackground="#777777")
                info["q_lbl"].config(bg="#ffffff")
                info["clear_btn"].state(["disabled"])

        for value, widgets in self.heading_option_widgets.items():
            row = widgets["row"]
            value_lbl = widgets["value_lbl"]
            text_lbl = widgets["text_lbl"]
            used_lbl = widgets["used_lbl"]
            if value == selected:
                row.config(bg="#dbeafe")
                value_lbl.config(bg="#dbeafe")
                text_lbl.config(bg="#dbeafe")
                used_lbl.config(bg="#dbeafe")
            elif value in used_by_value:
                row.config(bg="#f1f5f9")
                value_lbl.config(bg="#f1f5f9")
                text_lbl.config(bg="#f1f5f9")
                used_lbl.config(bg="#f1f5f9", text=f"used in {used_by_value[value]}")
            else:
                row.config(bg="#ffffff")
                value_lbl.config(bg="#ffffff")
                text_lbl.config(bg="#ffffff")
                used_lbl.config(bg="#ffffff", text="")

    def _q_header_row(self, qnum, text):
        row = tk.Frame(self.inner, bg=PANEL_BG)
        row.pack(fill="x", padx=8, pady=(5, 2))
        tk.Label(row, text=str(qnum), bg=PANEL_BG, font=("Segoe UI", 11, "bold"), width=3).pack(side="left", anchor="n")
        tk.Label(row, text=text, bg=PANEL_BG, wraplength=500, justify="left", font=("Segoe UI", 11)).pack(
            side="left", fill="x", expand=True, padx=4
        )
        btn = ttk.Button(row, text="Unflag" if self.flags[self.part][qnum] else "Flag")
        btn.pack(side="right", anchor="n")

        def _toggle():
            self.flags[self.part][qnum] = not self.flags[self.part][qnum]
            btn.config(text="Unflag" if self.flags[self.part][qnum] else "Flag")
            self._refresh_nav()

        btn.config(command=_toggle)

    def _make_inline_gap_widget(self, qnum, width=14):
        """Small numbered blank used inside completion text."""
        frame = tk.Frame(self.inner, bg=PANEL_BG)
        frame.question_number = qnum

        tk.Label(
            frame,
            text=str(qnum),
            bg="#ffffff",
            fg="#111111",
            bd=1,
            relief="solid",
            width=3,
            font=("Segoe UI", 10, "bold"),
        ).pack(side="left")

        ent = ttk.Entry(frame, width=width, font=("Segoe UI", 10))
        ent.pack(side="left")
        if qnum in self.answers[self.part]:
            ent.insert(0, self.answers[self.part][qnum])
        ent.bind("<KeyRelease>", lambda e, qq=qnum: self._save_ans(qq, e.widget.get()))
        ent.bind("<FocusIn>", lambda e, qq=qnum: self._go(qq, scroll=False))
        return frame

    def _inline_gap_text(self, pieces, padx=32, pady=(1, 4), height=None):
        """Render text with embedded answer boxes without clipping or large gaps."""
        plain_len = sum(len(piece) for piece in pieces if isinstance(piece, str))
        if height is None:
            height = 3 if plain_len > 82 else 2
        else:
            height = max(2, min(3, height))

        widget = tk.Text(
            self.inner,
            height=height,
            wrap="word",
            bg=PANEL_BG,
            bd=0,
            highlightthickness=0,
            padx=0,
            pady=0,
            spacing1=0,
            spacing2=0,
            spacing3=0,
            font=("Segoe UI", 11),
        )
        widget.pack(fill="x", padx=padx, pady=pady)

        for piece in pieces:
            if isinstance(piece, int):
                widget.window_create("end", window=self._make_inline_gap_widget(piece), padx=2, pady=1)
            else:
                widget.insert("end", piece)

        widget.config(state="disabled")
        return widget

    def _q_block_inline_entry_section(self, section):
        intro = section.get("intro", "")
        if intro:
            lines = [line.strip() for line in intro.splitlines()]
            clean_lines = [line for line in lines if line]
            if clean_lines:
                instruction = clean_lines[0]
                title_lines = clean_lines[1:]

                tk.Label(
                    self.inner,
                    text=instruction,
                    bg=PANEL_BG,
                    wraplength=560,
                    justify="left",
                    font=("Segoe UI", 10),
                ).pack(anchor="w", padx=32, pady=(0, 6))

                if title_lines:
                    tk.Label(
                        self.inner,
                        text="\n".join(title_lines),
                        bg=PANEL_BG,
                        wraplength=560,
                        justify="left",
                        font=("Segoe UI", 11, "bold"),
                    ).pack(anchor="w", padx=32, pady=(2, 8))

        for q, prompt in section["questions"].items():
            self._q_block_entry(q, prompt)

    def _q_block_entry(self, q, text):
        # Generic fallback for completion questions: keep the answer box inside the sentence.
        match = re.search(r"_{3,}", text)
        if match:
            before = text[:match.start()]
            after = text[match.end():]
            self._inline_gap_text([before, q, after], padx=32, pady=(1, 4))
        else:
            self._inline_gap_text([text + " ", q], padx=32, pady=(1, 4))


    def _q_block_radio(self, q, text, options):
        self._q_header_row(q, text)
        box = tk.Frame(self.inner, bg=PANEL_BG)
        box.pack(fill="x", padx=44, pady=(0, 5))
        var = tk.StringVar(value=self.answers[self.part].get(q, ""))
        for opt in options:
            ttk.Radiobutton(
                box,
                text=opt,
                value=opt,
                variable=var,
                command=lambda v=var, qq=q: self._save_ans(qq, v.get()),
            ).pack(anchor="w")

    def _q_block_combo(self, q, text, choices, width=8):
        self._q_header_row(q, text)
        box = tk.Frame(self.inner, bg=PANEL_BG)
        box.pack(fill="x", padx=44, pady=(0, 5))
        var = tk.StringVar(value=self.answers[self.part].get(q, ""))
        cb = ttk.Combobox(box, values=choices, textvariable=var, width=width, state="readonly")
        cb.pack(anchor="w")
        cb.bind("<<ComboboxSelected>>", lambda e, qq=q, v=var: self._save_ans(qq, v.get()))
        cb.bind("<FocusIn>", lambda e, qq=q: self._go(qq, scroll=False))

    def _q_block_matching_table(self, section):
        """Table layout like the listening map questions: statements down the left, letters across the top."""
        intro = section.get("intro", "")
        choices = section.get("choices", [])

        intro_lines = [line.strip() for line in intro.splitlines() if line.strip()]
        option_lines = []
        main_lines = []
        for line in intro_lines:
            if len(line) >= 3 and line[0] in choices and line[1].isspace():
                option_lines.append((line[0], line[2:].strip()))
            else:
                main_lines.append(line)

        if main_lines:
            tk.Label(
                self.inner,
                text="\n".join(main_lines),
                bg=PANEL_BG,
                wraplength=560,
                justify="left",
                font=("Segoe UI", 10),
            ).pack(anchor="w", padx=32, pady=(0, 8))

        if option_lines:
            tk.Label(
                self.inner,
                text="List",
                bg=PANEL_BG,
                font=("Segoe UI", 11, "bold"),
            ).pack(anchor="w", padx=32, pady=(0, 4))

            list_box = tk.Frame(self.inner, bg="#ffffff", bd=1, relief="solid")
            list_box.pack(fill="x", padx=32, pady=(0, 12))

            for letter, label_text in option_lines:
                row = tk.Frame(list_box, bg="#ffffff")
                row.pack(fill="x", padx=10, pady=4)
                tk.Label(
                    row,
                    text=letter,
                    bg="#d9d9d9",
                    fg="#000000",
                    width=3,
                    font=("Segoe UI", 10, "bold"),
                ).pack(side="left", padx=(0, 10))
                tk.Label(
                    row,
                    text=label_text,
                    bg="#ffffff",
                    fg="#111111",
                    anchor="w",
                    justify="left",
                    font=("Segoe UI", 10),
                ).pack(side="left", fill="x", expand=True)

        table = tk.Frame(self.inner, bg="#c7c7c7")
        table.pack(fill="x", padx=32, pady=(0, 12))

        cell_bg = "#ffffff"
        header_bg = "#eeeeee"

        tk.Label(
            table,
            text="Information",
            bg=header_bg,
            fg="#000000",
            width=42,
            height=2,
            font=("Segoe UI", 10, "bold"),
            bd=1,
            relief="solid",
            anchor="w",
            padx=8,
        ).grid(row=0, column=0, sticky="nsew")

        for col, letter in enumerate(choices, start=1):
            tk.Label(
                table,
                text=letter,
                bg=header_bg,
                fg="#000000",
                width=4,
                height=2,
                font=("Segoe UI", 11, "bold"),
                bd=1,
                relief="solid",
            ).grid(row=0, column=col, sticky="nsew")

        for row_idx, (q, statement) in enumerate(section["questions"].items(), start=1):
            label_cell = tk.Frame(table, bg=cell_bg, bd=1, relief="solid")
            label_cell.grid(row=row_idx, column=0, sticky="nsew")
            label_cell.question_number = q

            tk.Label(
                label_cell,
                text=str(q),
                bg="#ffffff",
                fg="#000000",
                font=("Segoe UI", 10, "bold"),
                bd=1,
                relief="solid",
                width=3,
            ).pack(side="left", padx=(8, 8), pady=10)

            tk.Label(
                label_cell,
                text=statement,
                bg=cell_bg,
                fg="#000000",
                font=("Segoe UI", 10),
                wraplength=330,
                justify="left",
                anchor="w",
            ).pack(side="left", fill="x", expand=True, padx=(0, 8), pady=10)

            var = tk.StringVar(value=self.answers[self.part].get(q, ""))

            def clear_choice(qq=q, vv=var):
                vv.set("")
                self.answers[self.part].pop(qq, None)
                self.current_q = qq
                self._refresh_nav()

            ttk.Button(label_cell, text="x", width=3, command=clear_choice).pack(side="right", padx=(0, 8), pady=8)

            for col, letter in enumerate(choices, start=1):
                cell = tk.Frame(table, bg=cell_bg, bd=1, relief="solid")
                cell.grid(row=row_idx, column=col, sticky="nsew")
                cell.question_number = q

                rb = ttk.Radiobutton(
                    cell,
                    variable=var,
                    value=letter,
                    command=lambda qq=q, vv=var: self._save_ans(qq, vv.get()),
                )
                rb.pack(expand=True, pady=12)
                rb.bind("<FocusIn>", lambda e, qq=q: self._go(qq, scroll=False))

        for col in range(len(choices) + 1):
            table.grid_columnconfigure(col, weight=1 if col == 0 else 0)


    # ---------------- Summary drag/drop ----------------

    def _q_block_summary_drag_drop(self, section):
        self.summary_drop_widgets = {}
        self.summary_option_widgets = {}
        self.summary_options_by_value = {value: text for value, text in section.get("word_options", [])}
        self.summary_drag_value = None
        self.summary_allow_reuse = section.get("allow_reuse", False)

        outer = tk.Frame(self.inner, bg=PANEL_BG)
        outer.pack(fill="x", padx=12, pady=(4, 12))

        summary_box = tk.Frame(outer, bg="#ffffff", bd=1, relief="solid")
        summary_box.pack(fill="x", pady=(0, 8))

        intro = section.get("intro", "")
        if intro:
            tk.Label(
                summary_box,
                text=intro,
                bg="#ffffff",
                wraplength=560,
                justify="left",
                font=("Segoe UI", 11, "italic"),
            ).pack(anchor="w", padx=12, pady=(12, 8))

        title = section.get("summary_title", "")
        if title:
            tk.Label(
                summary_box,
                text=title,
                bg="#ffffff",
                font=("Segoe UI", 12, "bold"),
            ).pack(anchor="w", padx=12, pady=(0, 8))

        items = section.get("summary_items", [])
        plain_len = sum(len(before) + len(after) for _q, before, after in items)
        text_height = max(4, min(9, (plain_len // 86) + 3))
        text_box = tk.Text(
            summary_box,
            height=text_height,
            wrap="word",
            bg="#ffffff",
            bd=0,
            highlightthickness=0,
            padx=12,
            pady=4,
            spacing1=0,
            spacing2=0,
            spacing3=3,
            font=("Segoe UI", 11),
        )
        text_box.pack(fill="x", padx=0, pady=(0, 12))

        def insert_text(piece):
            if piece:
                text_box.insert("end", piece)

        def needs_space():
            existing = text_box.get("1.0", "end-1c")
            return bool(existing) and not existing[-1].isspace()

        for qnum, before, after in items:
            before = before.strip()
            after = after.strip()
            if before:
                if needs_space():
                    insert_text(" ")
                insert_text(before + " ")
            elif needs_space():
                insert_text(" ")

            zone = self._make_summary_drop_zone(qnum, text_box)
            text_box.window_create("end", window=zone, padx=3, pady=1)

            if after:
                if after[0] in ".,;:?!":
                    insert_text(after)
                else:
                    insert_text(" " + after)
            if after and not after.endswith((" ", "\n")):
                insert_text(" ")

        text_box.config(state="disabled")

        tk.Label(
            summary_box,
            text="Options",
            bg="#ffffff",
            font=("Segoe UI", 10, "bold"),
        ).pack(anchor="w", padx=12, pady=(0, 4))

        options_box = tk.Frame(summary_box, bg="#ffffff", bd=1, relief="solid")
        options_box.pack(fill="x", padx=12, pady=(0, 10))

        help_lbl = tk.Label(
            summary_box,
            text="Drag an option into each blank, or click an option and then click a blank.",
            bg="#ffffff",
            fg="#555555",
            wraplength=560,
            justify="left",
            font=("Segoe UI", 10, "italic"),
        )
        help_lbl.pack(anchor="w", padx=12, pady=(0, 10))

        for value, label_text in section.get("word_options", []):
            row = tk.Frame(options_box, bg="#ffffff", bd=1, relief="groove", cursor="hand2")
            row.pack(fill="x", padx=8, pady=3)

            letter_lbl = tk.Label(row, text=f"{value}.", bg="#ffffff", width=4, font=("Segoe UI", 10, "bold"))
            letter_lbl.pack(side="left", padx=(8, 6), pady=6)

            text_lbl = tk.Label(
                row,
                text=label_text,
                bg="#ffffff",
                anchor="w",
                justify="left",
                font=("Segoe UI", 10),
            )
            text_lbl.pack(side="left", fill="x", expand=True, padx=(0, 8), pady=6)

            used_lbl = tk.Label(row, text="", bg="#ffffff", fg="#666666", font=("Segoe UI", 9, "italic"))
            used_lbl.pack(side="right", padx=8)

            self.summary_option_widgets[value] = {
                "row": row,
                "letter_lbl": letter_lbl,
                "text_lbl": text_lbl,
                "used_lbl": used_lbl,
            }

            for widget in (row, letter_lbl, text_lbl):
                widget.bind("<ButtonPress-1>", lambda e, v=value: self._start_summary_drag(e, v))
                widget.bind("<B1-Motion>", self._move_summary_drag)
                widget.bind("<ButtonRelease-1>", self._end_summary_drag)
                widget.bind("<Double-Button-1>", lambda e, v=value: self._select_summary_value(v))

        self._refresh_summary_drag_ui()

    def _make_summary_drop_zone(self, qnum, parent):
        frame = tk.Frame(parent, bg="#ffffff", cursor="hand2")
        frame.configure(width=190, height=34)
        frame.pack_propagate(False)
        frame.question_number = qnum

        q_lbl = tk.Label(
            frame,
            text=str(qnum),
            bg="#ffffff",
            bd=1,
            relief="solid",
            width=3,
            font=("Segoe UI", 10, "bold"),
        )
        q_lbl.pack(side="left", pady=2)

        answer_lbl = tk.Label(
            frame,
            text="",
            bg="#ffffff",
            fg="#111111",
            bd=1,
            relief="solid",
            width=14,
            anchor="w",
            padx=6,
            font=("Segoe UI", 10),
        )
        answer_lbl.pack(side="left", fill="y", pady=2)

        clear_btn = ttk.Button(frame, text="", width=0, command=lambda qq=qnum: self._clear_summary_answer(qq))

        for widget in (frame, q_lbl, answer_lbl):
            widget.bind("<Button-1>", lambda e, qq=qnum: self._drop_selected_summary_on_zone(qq))
            widget.bind("<Double-Button-1>", lambda e, qq=qnum: self._clear_summary_answer(qq))

        self.summary_drop_widgets[qnum] = {
            "frame": frame,
            "q_lbl": q_lbl,
            "answer_lbl": answer_lbl,
            "clear_btn": clear_btn,
        }
        return frame

    def _select_summary_value(self, value):
        self.summary_drag_value = value
        self._refresh_summary_drag_ui(selected=value)

    def _drop_selected_summary_on_zone(self, qnum):
        if self.summary_drag_value:
            self._assign_summary_answer(qnum, self.summary_drag_value)
            self.summary_drag_value = None
            self._refresh_summary_drag_ui()

    def _start_summary_drag(self, event, value):
        self.summary_drag_value = value
        self._refresh_summary_drag_ui(selected=value)
        self._destroy_summary_drag_ghost()

        text = self.summary_options_by_value.get(value, value)
        ghost = tk.Toplevel(self)
        ghost.overrideredirect(True)
        ghost.attributes("-topmost", True)
        tk.Label(
            ghost,
            text=f"{value}. {text}",
            bg="#ffffff",
            relief="solid",
            bd=1,
            font=("Segoe UI", 10, "bold"),
            padx=10,
            pady=6,
        ).pack()
        ghost.geometry(f"+{event.x_root + 12}+{event.y_root + 12}")
        self.summary_drag_ghost = ghost

    def _move_summary_drag(self, event):
        if self.summary_drag_ghost:
            self.summary_drag_ghost.geometry(f"+{event.x_root + 12}+{event.y_root + 12}")

    def _end_summary_drag(self, event):
        value = self.summary_drag_value
        target_q = None
        for q, info in self.summary_drop_widgets.items():
            widget = info["frame"]
            x1 = widget.winfo_rootx()
            y1 = widget.winfo_rooty()
            x2 = x1 + widget.winfo_width()
            y2 = y1 + widget.winfo_height()
            if x1 <= event.x_root <= x2 and y1 <= event.y_root <= y2:
                target_q = q
                break

        self._destroy_summary_drag_ghost()
        if value and target_q is not None:
            self._assign_summary_answer(target_q, value)
            self.summary_drag_value = None
        self._refresh_summary_drag_ui(selected=self.summary_drag_value)

    def _destroy_summary_drag_ghost(self):
        if self.summary_drag_ghost:
            try:
                self.summary_drag_ghost.destroy()
            except Exception:
                pass
            self.summary_drag_ghost = None

    def _assign_summary_answer(self, qnum, value):
        # The website-style word list is one-use: moving a word clears it from its old blank.
        for q in list(self.answers[self.part].keys()):
            if not self.summary_allow_reuse and self.answers[self.part].get(q) == value and q in self.summary_drop_widgets:
                self.answers[self.part].pop(q, None)
        self.answers[self.part][qnum] = value
        self.current_q = qnum
        self._refresh_nav()
        self._refresh_summary_drag_ui()

    def _clear_summary_answer(self, qnum):
        self.answers[self.part].pop(qnum, None)
        self.current_q = qnum
        self._refresh_nav()
        self._refresh_summary_drag_ui()

    def _refresh_summary_drag_ui(self, selected=None):
        if not self.summary_drop_widgets and not self.summary_option_widgets:
            return

        used_by_value = {}
        if not self.summary_allow_reuse:
            for q, value in self.answers[self.part].items():
                if q in self.summary_drop_widgets and value in self.summary_options_by_value:
                    used_by_value[value] = q

        for q, info in self.summary_drop_widgets.items():
            value = self.answers[self.part].get(q, "")
            if value:
                info["answer_lbl"].config(
                    text=value,
                    fg="#111111",
                    font=("Segoe UI", 10, "bold"),
                    bg="#ffffff",
                )
                info["frame"].config(bg="#ffffff")
                info["q_lbl"].config(bg="#ffffff")
                info["clear_btn"].state(["!disabled"])
            else:
                info["answer_lbl"].config(
                    text="",
                    fg="#111111",
                    font=("Segoe UI", 10),
                    bg="#ffffff",
                )
                info["frame"].config(bg="#ffffff")
                info["q_lbl"].config(bg="#ffffff")
                info["clear_btn"].state(["disabled"])

        for value, widgets in self.summary_option_widgets.items():
            row = widgets["row"]
            letter_lbl = widgets["letter_lbl"]
            text_lbl = widgets["text_lbl"]
            used_lbl = widgets["used_lbl"]
            if value == selected:
                row.config(bg="#dbeafe")
                letter_lbl.config(bg="#dbeafe")
                text_lbl.config(bg="#dbeafe")
                used_lbl.config(bg="#dbeafe")
            elif value in used_by_value:
                row.config(bg="#f1f5f9")
                letter_lbl.config(bg="#f1f5f9")
                text_lbl.config(bg="#f1f5f9")
                used_lbl.config(bg="#f1f5f9", text=f"used in {used_by_value[value]}")
            else:
                row.config(bg="#ffffff")
                letter_lbl.config(bg="#ffffff")
                text_lbl.config(bg="#ffffff")
                used_lbl.config(bg="#ffffff", text="")

    def _save_choose_two(self, qnums, selected_letters):
        ordered = [letter for letter in selected_letters][:2]
        for idx, q in enumerate(qnums):
            value = ordered[idx] if idx < len(ordered) else ""
            if value:
                self.answers[self.part][q] = value
            else:
                self.answers[self.part].pop(q, None)
        if ordered:
            self.current_q = qnums[min(len(ordered) - 1, 1)]
        else:
            self.current_q = qnums[0]
        self._refresh_nav()

    def _q_block_choose_two(self, section):
        qnums = sorted(section["questions"].keys())
        if len(qnums) != 2:
            # Fallback: render as normal combos if the data is malformed.
            for q, prompt in section["questions"].items():
                self._q_block_combo(q, prompt, section["choices"])
            return

        prompt_lines = (section.get("intro") or "").splitlines()
        main_prompt = prompt_lines[0].strip() if prompt_lines else section["label"]

        options = []
        for line in prompt_lines[1:]:
            line = line.strip()
            if not line:
                continue
            if len(line) >= 3 and line[0] in "ABCDE" and line[1].isspace():
                options.append((line[0], line[2:].strip()))

        if not options:
            options = [(choice, choice) for choice in section.get("choices", [])]

        saved_letters = []
        for q in qnums:
            val = str(self.answers[self.part].get(q, "")).strip()
            if val and val not in saved_letters:
                saved_letters.append(val)

        vars_by_letter = {}

        outer = tk.Frame(self.inner, bg=PANEL_BG)
        outer.pack(fill="x", padx=8, pady=(4, 10))

        title_row = tk.Frame(outer, bg=PANEL_BG)
        title_row.pack(fill="x", pady=(0, 4))

        for q in qnums:
            tk.Label(
                title_row,
                text=str(q),
                bg="#ffffff",
                bd=1,
                relief="solid",
                width=3,
                font=("Segoe UI", 10, "bold"),
            ).pack(side="left", padx=(0, 6))

        tk.Label(
            title_row,
            text=main_prompt,
            bg=PANEL_BG,
            font=("Segoe UI", 11, "bold"),
            justify="left",
            wraplength=470,
        ).pack(side="left", anchor="w")

        options_box = tk.Frame(outer, bg=PANEL_BG)
        options_box.pack(anchor="w", padx=(26, 0), pady=(4, 0), fill="x")

        def on_toggle(letter):
            chosen = [ltr for ltr, var in vars_by_letter.items() if var.get()]
            if len(chosen) > 2:
                vars_by_letter[letter].set(False)
                return
            self._save_choose_two(qnums, chosen)

        for letter, opt_text in options:
            row = tk.Frame(options_box, bg=PANEL_BG)
            row.pack(fill="x", anchor="w", pady=2)
            tk.Label(
                row,
                text=letter,
                bg="#d9d9d9",
                width=2,
                font=("Segoe UI", 10, "bold"),
                relief="flat",
            ).pack(side="left", padx=(0, 10))
            var = tk.BooleanVar(value=letter in saved_letters)
            vars_by_letter[letter] = var
            chk = ttk.Checkbutton(
                row,
                text=opt_text,
                variable=var,
                command=lambda l=letter: on_toggle(l),
            )
            chk.pack(side="left", anchor="w")
            chk.bind("<FocusIn>", lambda e, qq=qnums[0]: self._go(qq, scroll=False))

        self._save_choose_two(qnums, [ltr for ltr, var in vars_by_letter.items() if var.get()])

    def _q_block_mcq(self, q, text, options):
        self._q_header_row(q, text)
        box = tk.Frame(self.inner, bg=PANEL_BG)
        box.pack(fill="x", padx=44, pady=(0, 5))
        var = tk.StringVar(value=self.answers[self.part].get(q, ""))
        letters = ["A", "B", "C", "D"]
        for letter, opt in zip(letters, options):
            ttk.Radiobutton(
                box,
                text=f"{letter}. {opt}",
                value=letter,
                variable=var,
                command=lambda v=var, qq=q: self._save_ans(qq, v.get()),
            ).pack(anchor="w", pady=1)

    def _format_passage_text(self, text):
        lines = text.splitlines()
        formatted = []
        for line in lines:
            stripped = line.strip()
            if not stripped:
                if formatted and formatted[-1] != '':
                    formatted.append('')
                continue
            if len(stripped) == 1 and stripped.isalpha() and stripped.isupper():
                if formatted and formatted[-1] != '':
                    formatted.append('')
                formatted.append(stripped)
                continue
            if formatted and formatted[-1] not in ('',) and not formatted[-1].endswith((' ', '-')):
                formatted.append('')
            formatted.append(stripped)
        return '\n'.join(formatted)

    def _set_text(self, widget, text):
        widget.config(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", text)
        widget.config(state="disabled")

    # ---------------- Passage highlighting and notes ----------------

    def _highlight(self, mode):
        try:
            self.passage.config(state="normal")
            if mode == "add":
                self.passage.tag_add("hl", "sel.first", "sel.last")
            else:
                self.passage.tag_remove("hl", "sel.first", "sel.last")
                self.passage.tag_remove("hl_note", "sel.first", "sel.last")
        except Exception:
            pass
        finally:
            self.passage.config(state="disabled")

    def _context_menu_popup(self, event):
        try:
            self.menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.menu.grab_release()

    def _current_note_data(self):
        return self.notes_by_part[self.part]

    def _add_note_to_selection(self):
        try:
            self.passage.config(state="normal")
            start = self.passage.index("sel.first")
            end = self.passage.index("sel.last")
        except Exception:
            self.passage.config(state="disabled")
            return

        self.note_counter += 1
        tag = f"note_hl_{self.part}_{self.note_counter}"
        self.passage.tag_configure(tag, background=HL_YELLOW)
        self.passage.tag_add(tag, start, end)
        self.passage.tag_add("hl", start, end)
        self.passage.tag_bind(tag, "<Button-1>", lambda e, t=tag: self._open_note_for_tag(t))
        self.passage.tag_bind(tag, "<Enter>", lambda e: self.passage.config(cursor="hand2"))
        self.passage.tag_bind(tag, "<Leave>", lambda e: self.passage.config(cursor=""))

        self._current_note_data()[tag] = {"range": (start, end), "text": ""}
        self.current_note_tag = tag
        preview = self.passage.get(start, end).strip().split("\n")[0][:40]
        self.note_title_lbl.config(text=f"Notes - {preview}")
        self.notes_txt.delete("1.0", "end")
        self._place_note_panel()
        self.passage.tag_remove("sel", "1.0", "end")
        self.passage.config(state="disabled")

    def _maybe_open_note_from_click(self, event):
        try:
            idx = self.passage.index(f"@{event.x},{event.y}")
        except Exception:
            return
        for tag in list(self._current_note_data().keys()):
            ranges = self.passage.tag_ranges(tag)
            for i in range(0, len(ranges), 2):
                s = str(ranges[i])
                e = str(ranges[i + 1])
                if self.passage.compare(idx, ">=", s) and self.passage.compare(idx, "<", e):
                    self._open_note_for_tag(tag)
                    return

    def _open_note_for_tag(self, tag):
        if tag not in self._current_note_data():
            return
        self.current_note_tag = tag
        s, e = self._current_note_data()[tag]["range"]
        preview = self.passage.get(s, e).strip().split("\n")[0][:40]
        self.note_title_lbl.config(text=f"Notes - {preview}")
        self.notes_txt.delete("1.0", "end")
        self.notes_txt.insert("1.0", self._current_note_data()[tag]["text"])
        self._place_note_panel()

    def _clear_note_for_selection(self):
        try:
            self.passage.config(state="normal")
            start = self.passage.index("sel.first")
            end = self.passage.index("sel.last")
        except Exception:
            self.passage.config(state="disabled")
            return

        tags_to_remove = []
        for tag in list(self._current_note_data().keys()):
            ranges = self.passage.tag_ranges(tag)
            for i in range(0, len(ranges), 2):
                s = str(ranges[i])
                e = str(ranges[i + 1])
                if not (self.passage.compare(end, "<=", s) or self.passage.compare(start, ">=", e)):
                    tags_to_remove.append(tag)
                    break

        for tag in tags_to_remove:
            s, e = self._current_note_data()[tag]["range"]
            self.passage.tag_remove(tag, s, e)
            self.passage.tag_remove("hl", s, e)
            self.passage.tag_remove("hl_note", s, e)
            del self._current_note_data()[tag]
            if tag == self.current_note_tag:
                self.current_note_tag = None

        if not self.current_note_tag:
            self._hide_note_panel()
        self.passage.config(state="disabled")

    def _place_note_panel(self):
        self.notes_frame.place(relx=1.0, rely=1.0, x=-12, y=-12, anchor="se")
        self.note_panel_visible = True

    def _hide_note_panel(self):
        self.notes_frame.place_forget()
        self.note_panel_visible = False

    def _save_current_note_text(self):
        if not self.current_note_tag or self.current_note_tag not in self._current_note_data():
            return
        txt = self.notes_txt.get("1.0", "end").rstrip("\n")
        self._current_note_data()[self.current_note_tag]["text"] = txt
        s, e = self._current_note_data()[self.current_note_tag]["range"]
        try:
            self.passage.config(state="normal")
            self.passage.tag_remove("hl", s, e)
            self.passage.tag_remove("hl_note", s, e)
            if txt.strip():
                self.passage.tag_add("hl_note", s, e)
            else:
                self.passage.tag_add("hl", s, e)
        finally:
            self.passage.config(state="disabled")

    def _toggle_notes(self):
        if self.note_panel_visible:
            self._hide_note_panel()
        else:
            self._place_note_panel()

    def _store_open_notes_if_any(self):
        if self.current_note_tag:
            self._save_current_note_text()

    def _load_notes_for_part(self, part):
        self.current_note_tag = None
        self.passage.config(state="normal")
        for tag in self.passage.tag_names():
            if tag.startswith("note_hl_"):
                self.passage.tag_delete(tag)
        self.passage.tag_remove("hl", "1.0", "end")
        self.passage.tag_remove("hl_note", "1.0", "end")

        for tag, info in self.notes_by_part[part].items():
            s, e = info["range"]
            self.passage.tag_configure(tag, background=HL_YELLOW)
            self.passage.tag_add(tag, s, e)
            self.passage.tag_bind(tag, "<Button-1>", lambda e, t=tag: self._open_note_for_tag(t))
            self.passage.tag_bind(tag, "<Enter>", lambda e: self.passage.config(cursor="hand2"))
            self.passage.tag_bind(tag, "<Leave>", lambda e: self.passage.config(cursor=""))
            if info["text"].strip():
                self.passage.tag_add("hl_note", s, e)
            else:
                self.passage.tag_add("hl", s, e)
        self.passage.config(state="disabled")

    # ---------------- Answers and navigation ----------------

    def _save_ans(self, q, v):
        self.answers[self.part][q] = v
        self.current_q = q
        self._refresh_nav()

    def _rebuild_nav(self, first_q, last_q):
        for w in self.nav_wrap.winfo_children():
            w.destroy()
        self.nav_btns = {}
        for i, q in enumerate(range(first_q, last_q + 1)):
            b = tk.Button(
                self.nav_wrap,
                text=str(q),
                bg=BTN_BG,
                bd=0,
                relief="flat",
                font=("Segoe UI", 10, "bold"),
                width=4,
                activebackground=HOVER_BG,
                command=lambda n=q: self._go(n),
            )
            b.grid(row=0, column=i, padx=2, pady=4)
            self.nav_btns[q] = b
        self._refresh_nav()

    def _refresh_nav(self):
        for q, b in self.nav_btns.items():
            ans = str(self.answers[self.part].get(q, "")).strip()
            flagged = self.flags[self.part].get(q, False)
            flag_mark = "*" if flagged else ""
            if q == self.current_q:
                b.config(bg=ACTIVE_BLUE, fg="white", text=f"{q}{flag_mark}")
            elif ans:
                b.config(bg=ANSWERED_WHITE, fg="black", text=f"{q}{flag_mark}")
            else:
                b.config(bg=EMPTY_BLACK, fg="white", text=f"{q}{flag_mark}")

    def _find_question_widget(self, parent, q):
        for child in parent.winfo_children():
            if getattr(child, "question_number", None) == q:
                return child
            found = self._find_question_widget(child, q)
            if found is not None:
                return found
        return None

    def _scroll_to_question(self, q):
        try:
            self.inner.update_idletasks()
            target = self._find_question_widget(self.inner, q)
            if target is not None:
                y = target.winfo_rooty() - self.inner.winfo_rooty()
                scrollable = max(1, self.inner.winfo_reqheight() - self.canvas.winfo_height())
                self.canvas.yview_moveto(max(0, min(1, y / float(scrollable))))
                return
            first_q, last_q = TEST_DATA[self.part]["qrange"]
            frac = (q - first_q) / float(max(1, last_q - first_q + 1))
            self.canvas.yview_moveto(max(0, min(1, frac)))
        except Exception:
            pass

    def _go(self, q, scroll=True):
        self.current_q = q
        self._refresh_nav()
        if scroll:
            self._scroll_to_question(q)

    def _prev(self):
        first_q, _ = TEST_DATA[self.part]["qrange"]
        if self.current_q > first_q:
            self._go(self.current_q - 1)

    def _next(self):
        _, last_q = TEST_DATA[self.part]["qrange"]
        if self.current_q < last_q:
            self._go(self.current_q + 1)

    # ---------------- Submit, reset, fullscreen ----------------

    def _normalise_answer(self, value):
        return re.sub(r"\s+", " ", str(value).strip().lower())

    def _answer_matches(self, user_answer, correct_answer):
        user = self._normalise_answer(user_answer)
        if isinstance(correct_answer, (list, tuple, set)):
            return any(user == self._normalise_answer(option) for option in correct_answer)
        return user == self._normalise_answer(correct_answer)

    def _submit(self):
        self._store_open_notes_if_any()
        total_ans = sum(1 for part_answers in self.answers.values() for v in part_answers.values() if str(v).strip())
        flagged = []
        for part in sorted(self.flags):
            flagged.extend([f"P{part}-{q}" for q, f in self.flags[part].items() if f])

        msg = f"Submission received.\n\nAnswered: {total_ans}/40"
        if ANSWER_KEY:
            correct = 0
            checked_questions = set()

            # Mark normal one-question answers, except groups that can be in either order.
            grouped_questions = {q for qs, _answers in ORDERLESS_GROUPS for q in qs}
            for part_answers in self.answers.values():
                for q, user_ans in part_answers.items():
                    if q in ANSWER_KEY and q not in grouped_questions and str(user_ans).strip():
                        checked_questions.add(q)
                        if self._answer_matches(user_ans, ANSWER_KEY[q]):
                            correct += 1

            # Mark choose-two answers where either order is accepted.
            for qnums, correct_set in ORDERLESS_GROUPS:
                submitted = []
                for q in qnums:
                    for part_answers in self.answers.values():
                        if q in part_answers and str(part_answers[q]).strip():
                            submitted.append(str(part_answers[q]).strip().upper())
                            checked_questions.add(q)
                            break
                if len(submitted) == len(qnums) and set(submitted) == {x.upper() for x in correct_set}:
                    correct += len(qnums)
                else:
                    for q, submitted_value in zip(qnums, submitted):
                        if submitted_value == str(ANSWER_KEY.get(q, "")).strip().upper():
                            correct += 1

            msg += f"\nCorrect: {correct}/{len(ANSWER_KEY)}"
            if len(checked_questions) < len(ANSWER_KEY):
                msg += f"\nChecked answered questions: {len(checked_questions)}"
        else:
            msg += "\n\nNo answer key is embedded, so this app only counts answered questions."

        if flagged:
            msg += f"\nFlagged: {', '.join(flagged)}"
        messagebox.showinfo("Submit", msg)

    def _reset_answers(self):
        if not messagebox.askyesno("Reset", "Clear all answers, flags, and notes?"):
            return
        self.answers = {part: {} for part in TEST_DATA}
        self.flags = {
            part: {q: False for q in range(TEST_DATA[part]["qrange"][0], TEST_DATA[part]["qrange"][1] + 1)}
            for part in TEST_DATA
        }
        self.notes_by_part = {part: {} for part in TEST_DATA}
        self.current_note_tag = None
        self.note_counter = 0
        self._build_part(self.part)

    def _toggle_fullscreen(self, event=None):
        self.attributes("-fullscreen", not bool(self.attributes("-fullscreen")))

    def _exit_fullscreen(self, event=None):
        self.attributes("-fullscreen", False)


if __name__ == "__main__":

    from pathlib import Path as _IELTSAuthPath
    import sys as _ielts_auth_sys
    for _ielts_auth_parent in (_IELTSAuthPath(__file__).resolve().parent, *_IELTSAuthPath(__file__).resolve().parents):
        if (_ielts_auth_parent / "auth_portal").is_dir():
            _ielts_auth_sys.path.insert(0, str(_ielts_auth_parent))
            break
    from auth_portal.entrypoint_gate import guard_entrypoint as _ielts_guard_entrypoint
    if _ielts_guard_entrypoint(entrypoint=__file__) is None:
        raise SystemExit
    app = IELTSReadingApp()
    app.mainloop()



