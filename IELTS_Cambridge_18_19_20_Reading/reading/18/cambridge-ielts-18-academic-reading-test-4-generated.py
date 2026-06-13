# -*- coding: utf-8 -*-
import re
import tkinter as tk
from tkinter import ttk, messagebox

# ------------------------------------------------------------
# IELTS Reading Simulation - Cambridge IELTS 18 Academic Reading Test 4
# ------------------------------------------------------------
# Generated from scripting source: scripting/18/cambridge-ielts-18-academic-reading-test-4.json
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
ORDERLESS_GROUPS = [([10, 11], []), ([12, 13], [])]

TEST_DATA = {1: {'title': 'Green roofs',
     'passage': 'A\n'
                'Rooftops covered with grass, vegetable gardens and lush foliage are now a common sight '
                'in many cities around the world. More and more private companies and city authorities '
                'are investing in green roofs, drawn to their wide-ranging benefits. Among the benefits '
                'are saving on energy costs, mitigating the risk of floods, making habitats for urban '
                'wildlife, tackling air pollution and even growing food. These increasingly radical '
                'urban designs can help cities adapt to the monumental problems they face, such as '
                'access to resources and a lack of green space due to development. But the involvement '
                'of city authorities, businesses and other institutions is crucial to ensuring their '
                'success – as is research investigating different options to suit the variety of '
                'rooftop spaces found in cities. The UK is relatively new to developing green roofs, '
                'and local governments and institutions are playing a major role in spreading the '
                'practice. London is home to much of the UK’s green roof market, mainly due to '
                'forward-thinking policies such as the London Plan, which has paved the way to more '
                'than doubling the area of green roofs in the capital.\n'
                'B\n'
                'Ongoing research is showcasing how green roofs in cities can integrate with ‘living '
                'walls’: environmentally friendly walls which are partially or completely covered with '
                'greenery, including a growing medium, such as soil or water. Research also indicates '
                'that green roofs can be integrated with drainage systems on the ground, such as street '
                'trees, so that the water is managed better and the built environment is made more '
                'sustainable. There is also evidence to demonstrate the social value of green roofs. '
                'Doctors are increasingly prescribing time spent gardening outdoors for patients '
                'dealing with anxiety and depression. And research has found that access to even the '
                'most basic green spaces can provide a better quality of life for dementia sufferers '
                'and help people avoid obesity.\n'
                'C\n'
                'In North America, green roofs have become mainstream, with a wide array of expansive, '
                'accessible and food-producing roofs installed in buildings. Again, city leaders and '
                'authorities have helped push the movement forward – only recently, San Francisco, USA, '
                'created a policy requiring new buildings to have green roofs. Toronto, Canada, has '
                'policies dating from the 1990s, encouraging the development of urban farms on '
                'rooftops. These countries also benefit from having newer buildings than in many parts '
                'of the world, which makes it easier to install green roofs. Being able to keep enough '
                'water at roof height and distribute it right across the rooftop is crucial to '
                'maintaining the plants on any green roof – especially on ‘edible roofs’ where fruit '
                'and vegetables are farmed. And it’s much easier to do this in newer buildings, which '
                'can typically hold greater weight, than to retro-fit old ones. Having a stronger roof '
                'also makes it easier to grow a greater variety of plants, since the soil can be '
                'deeper.\n'
                'D\n'
                'For green roofs to become the norm for new developments, there needs to be support '
                'from public authorities and private investors. Those responsible for maintaining '
                'buildings may have to acquire new skills, such as landscaping, and in some cases, '
                'volunteers may be needed to help out. Other considerations include installing drainage '
                'paths, meeting health and safety requirements and perhaps allowing access for the '
                'public, as well as planning restrictions and disruption from regular activities in and '
                'around the buildings during installation. To convince investors and developers that '
                'installing green roofs is worthwhile, economic arguments are still the most important. '
                'The term ‘natural capital’ has been developed to explain the economic value of nature; '
                'for example, measuring the money saved by installing natural solutions to protect '
                'against flood damage, adapt to climate change or help people lead healthier and '
                'happier lives.\n'
                'E\n'
                'As the expertise about green roofs grows, official standards have been developed to '
                'ensure that they are designed, constructed and maintained properly, and function well. '
                'Improvements in the science and technology underpinning green roof development have '
                'also led to new variations in the concept. For example, ‘blue roofs’ enable buildings '
                'to hold water over longer periods of time, rather than draining it away quickly – '
                'crucial in times of heavier rainfall. There are also combinations of green roofs with '
                'solar panels, and ‘brown roofs’ which are wilder in nature and maximise biodiversity. '
                'If the trend continues, it could create new jobs and a more vibrant and sustainable '
                'local food economy – alongside many other benefits. There are still barriers to '
                'overcome, but the evidence so far indicates that green roofs have the potential to '
                'transform cities and help them function sustainably long into the future. The success '
                'stories need to be studied and replicated elsewhere, to make green, blue, brown and '
                'food-producing roofs the norm in cities around the world.',
     'qrange': (1, 13),
     'sections': [{'label': 'Questions 1-5 - Matching',
                   'type': 'combo',
                   'choices': ['A', 'B', 'C', 'D', 'E'],
                   'intro': 'Questions 1-5\n'
                            'The Reading Passage has five paragraphs,\n'
                            'A-E\n'
                            '.\n'
                            'Which paragraph contains the following information?\n'
                            'Write the correct letter,\n'
                            'A-E\n'
                            ', in boxes on your answer sheet.\n'
                            'NB\n'
                            'You may use any letter more than once.\n'
                            'A\n'
                            'B\n'
                            'C\n'
                            'D\n'
                            'E',
                   'questions': {1: 'mention of several challenges to be overcome before a green roof '
                                    'can be installed',
                                 2: 'reference to a city where green roofs have been promoted for many '
                                    'years',
                                 3: 'a belief that existing green roofs should be used as a model for '
                                    'new ones',
                                 4: 'examples of how green roofs can work in combination with other '
                                    'green urban initiatives',
                                 5: 'the need to make a persuasive argument for the financial benefits '
                                    'of green roofs'}},
                  {'label': 'Questions 6-9 - Completion',
                   'type': 'entry',
                   'intro': 'Questions 6-9\n'
                            'Complete the summary below.\n'
                            'Choose\n'
                            'ONE WORD ONLY\n'
                            'from the passage for each answer.\n'
                            'Write your answers in boxes on your answer sheet.\n'
                            'Advantages of green roofs\n'
                            'City rooftops covered with greenery have many advantages. These include '
                            'lessening the likelihood that floods will occur, reducing how much money '
                            'is spent on',
                   'questions': {6: 'ered with greenery have many advantages. These include lessening '
                                    'the likelihood that floods will occur, reducing how much money is '
                                    'spent on ____ and creating environments that are suitable for '
                                    'wildlife. In many cases, they can also be used for producing',
                                 7: 'and creating environments that are suitable for wildlife. In many '
                                    'cases, they can also be used for producing ____ . There are also '
                                    'social benefits of green roofs. For example, the medical '
                                    'profession recommends',
                                 8: '. There are also social benefits of green roofs. For example, the '
                                    'medical profession recommends ____ as an activity to help people '
                                    'cope with mental health issues. Studies have also shown that the '
                                    'availability of green spaces can prevent physical problems such as',
                                 9: 'as an activity to help people cope with mental health issues. '
                                    'Studies have also shown that the availability of green spaces can '
                                    'prevent physical problems such as ____ .'}},
                  {'label': 'Questions 10-11 - Choose Two',
                   'type': 'choose_two',
                   'choices': ['A', 'B', 'C', 'D', 'E'],
                   'intro': 'Which TWO advantages of using newer buildings for green roofs are '
                            'mentioned in Paragraph C of the passage?\n'
                            'A  a longer growing season for edible produce\n'
                            'B  more economical use of water\n'
                            'C  greater water-storage capacity\n'
                            'D  ability to cultivate more plant types\n'
                            'E  a large surface area for growing plants',
                   'questions': {10: 'First letter', 11: 'Second letter'}},
                  {'label': 'Questions 12-13 - Choose Two',
                   'type': 'choose_two',
                   'choices': ['A', 'B', 'C', 'D', 'E'],
                   'intro': 'Which TWO aims of new variations on the concept of green roofs are '
                            'mentioned in Paragraph E of the passage?\n'
                            'A  to provide habitats for a wide range of species\n'
                            'B  to grow plants successfully even in the wettest climates\n'
                            'C  to regulate the temperature of the immediate environment\n'
                            'D  to generate power from a sustainable source\n'
                            'E  to collect water to supply other buildings',
                   'questions': {12: 'First letter', 13: 'Second letter'}}]},
 2: {'title': 'The growth mindset',
     'passage': 'Over the past century, a powerful idea has taken root in the educational landscape. '
                'The concept of intelligence as something innate has been supplanted by the idea that '
                'intelligence is not fixed, and that, with the right training, we can be the authors of '
                'our own cognitive capabilities. Psychologist Alfred Binet, the developer of the first '
                'intelligence tests, was one of many 19th-century scientists who held that earlier view '
                'and sought to quantify cognitive ability. Then, in the early 20th century, progressive '
                'thinkers revolted against the notion that inherent ability is destiny. Instead, '
                'educators such as John Dewey argued that every child’s intelligence could be '
                'developed, given the right environment.\n'
                '‘Growth mindset theory’ is a relatively new – and extremely popular – version of this '
                'idea. In many schools today you will see hallways covered in motivational posters and '
                'hear speeches on the mindset of great sporting heroes who simply\n'
                'believed\n'
                'their way to the top. A major focus of the growth mindset in schools is coaxing '
                'students away from seeing failure as an indication of their ability, and towards '
                'seeing it as a chance to improve that ability. As educationalist Jeff Howard noted '
                'several decades ago: ‘Smart is not something that you just are, smart is something '
                'that you can get.’\n'
                'The idea of the growth mindset is based on the work of psychologist Carol Dweck in '
                'California in the 1990s. In one key experiment, Dweck divided a group of 10- to '
                '12-year-olds into two groups. All were told that they had achieved a high score on a '
                'test but the first group were praised for their intelligence in achieving this, while '
                'the others were praised for their effort. The second group – those who had been '
                'instilled with a ‘growth mindset’ – were subsequently far more likely to put effort '
                'into future tasks. Meanwhile, the former took on only those tasks that would not risk '
                'their sense of worth. This group had inferred that success or failure is due to innate '
                'ability, and this ‘fixed mindset’ had led them to fear of failure and lack of effort. '
                'Praising ability actually made the students perform worse, while praising effort '
                'emphasised that change was possible.\n'
                'One of the greatest impediments to successfully implementing a growth mindset, '
                'however, is the education system itself: in many parts of the world, the school '
                'climate is obsessed with performance in the form of constant testing, analysing and '
                'ranking of students – a key characteristic of the fixed mindset. Nor is it unusual for '
                'schools to create a certain cognitive dissonance, when they applaud the benefits of a '
                'growth mindset but then hand out fixed target grades in lessons based on performance.\n'
                'Aside from the implementation problem, the original growth mindset research has also '
                'received harsh criticism. The statistician Andrew Gelman claims that ‘their research '
                'designs have enough degrees of freedom that they could take their data to support just '
                'about any theory at all’. Professor of Psychology Timothy Bates, who has been trying '
                'to replicate Dweck’s work, is finding that the results are repeatedly null. He notes '
                'that: ‘People with a growth mindset don’t cope any better with failure … Kids with the '
                'growth mindset aren’t getting better grades, either before or after our intervention '
                'study.’\n'
                'Much of this criticism is not lost on Dweck, and she deserves great credit for '
                'responding to it and adapting her work accordingly. In fact, she argues that her work '
                'has been misunderstood and misapplied in a range of ways. She has also expressed '
                'concerns that her theories are being misappropriated in schools by being conflated '
                'with the self-esteem movement: ‘For me the growth mindset is a tool for learning and '
                'improvement. It’s not just a vehicle for making children feel good.’\n'
                'But there is another factor at work here. The failure to translate the growth mindset '
                'into the classroom might reflect a misunderstanding of the nature of teaching and '
                'learning itself. Growth mindset supporters David Yeager and Gregory Walton claim that '
                'interventions should be delivered in a subtle way to maximise their effectiveness. '
                'They say that if adolescents perceive a teacher’s intervention as conveying that they '
                'are in need of help, this could undo its intended effects.\n'
                'A lot of what drives students is their innate beliefs and how they perceive '
                'themselves. There is a strong correlation between self-perception and achievement, but '
                'there is evidence to suggest that the actual effect of achievement on self-perception '
                'is stronger than the other way round. To stand up in a classroom and successfully '
                'deliver a good speech is a genuine achievement, and that is likely to be more '
                'powerfully motivating than vague notions of ‘motivation’ itself.\n'
                'Recent evidence would suggest that growth mindset interventions are not the elixir of '
                'student learning that its proponents claim it to be. The growth mindset appears to be '
                'a viable construct in the lab, which, when administered in the classroom via targeted '
                'interventions, doesn’t seem to work. It is hard to dispute that having faith in the '
                'capacity to change is a good attribute for students. Paradoxically, however, that '
                'aspiration is not well served by direct interventions that try to instil it.\n'
                'Motivational posters and talks are often a waste of time, and might well give students '
                'a deluded notion of what success actually means. Teaching concrete skills such as how '
                'to write an effective introduction to an essay then praising students’ effort in '
                'getting there is probably a far better way of improving confidence than telling them '
                'how unique they are, or indeed how capable they are of changing their own brains. '
                'Perhaps growth mindset works best as a philosophy and not an intervention.',
     'qrange': (14, 26),
     'sections': [{'label': 'Questions 14-16 - MCQ',
                   'type': 'mcq',
                   'questions': {14: {'prompt': 'What can we learn from the first paragraph?',
                                      'options': ['where the notion of innate intelligence first began',
                                                  'when ideas about the nature of intelligence began to '
                                                  'shift',
                                                  'how scientists have responded to changing views of '
                                                  'intelligence',
                                                  'why thinkers turned away from the idea of '
                                                  'intelligence being fixed']},
                                 15: {'prompt': 'The second paragraph describes how schools encourage '
                                                'students to',
                                      'options': ['identify their personal ambitions.',
                                                  'help each other to realise their goals.',
                                                  'have confidence in their potential to succeed.',
                                                  'concentrate on where their particular strengths '
                                                  'lie.']},
                                 16: {'prompt': 'In the third paragraph, the writer suggests that '
                                                'students with a fixed mindset',
                                      'options': ['tend to be less competitive.',
                                                  'generally have a low sense of self-esteem.',
                                                  'will only work hard if they are given constant '
                                                  'encouragement.',
                                                  'are afraid to push themselves beyond what they see '
                                                  'as their limitations.']}}},
                  {'label': 'Questions 17-22 - Matching',
                   'type': 'combo',
                   'choices': ['A', 'B', 'C', 'D', 'E'],
                   'intro': 'Questions 17-22\n'
                            'Look at the following statements and the list of people below.\n'
                            'Match each statement with the correct person or people,\n'
                            'A-E\n'
                            '.\n'
                            'Write the correct letter,\n'
                            'A-E\n'
                            ', in boxes on your answer sheet.\n'
                            'NB\n'
                            'You may use any letter more than once.\n'
                            'List of People\n'
                            'Alfred Binet\n'
                            'Carol Dweck\n'
                            'Andrew Gelman\n'
                            'Timothy Bates\n'
                            'David Yeager and Gregory Walton\n'
                            'List\n'
                            'A  Alfred Binet\n'
                            'B  Carol Dweck\n'
                            'C  Andrew Gelman\n'
                            'D  Timothy Bates\n'
                            'E  David Yeager and Gregory Walton',
                   'questions': {17: 'The methodology behind the growth mindset studies was not strict '
                                     'enough.',
                                 18: 'The idea of the growth mindset has been incorrectly interpreted.',
                                 19: 'Intellectual ability is an unchangeable feature of each '
                                     'individual.',
                                 20: 'The growth mindset should be promoted without students being '
                                     'aware of it.',
                                 21: 'The growth mindset is not simply about boosting students’ morale.',
                                 22: 'Research shows that the growth mindset has no effect on academic '
                                     'achievement.'}},
                  {'label': 'Questions 23-26 - Yes No Not Given',
                   'type': 'radio',
                   'options': ['YES', 'NO', 'NOT GIVEN'],
                   'intro': 'Questions 23-26\n'
                            'Do the following statements agree with the views of the writer in The '
                            'Reading Passage?\n'
                            'In boxes on your answer sheet, write\n'
                            'YES\n'
                            'if the statement agrees with the views of the writer\n'
                            'NO\n'
                            'if the statement contradicts the views of the writer\n'
                            'NOT\n'
                            'GIVEN\n'
                            'if it is impossible to say what the writer thinks about this',
                   'questions': {23: 'Dweck has handled criticisms of her work in an admirable way.',
                                 24: 'Students’ self-perception is a more effective driver of '
                                     'self-confidence than actual achievement is.',
                                 25: 'Recent evidence about growth mindset interventions has attracted '
                                     'unfair coverage in the media.',
                                 26: 'Deliberate attempts to encourage students to strive for high '
                                     'achievement may have a negative effect.'}}]},
 3: {'title': 'Alfred Wegener: science, exploration and the theory of continental drift',
     'passage': 'by Mott T Greene\n'
                'Introduction\n'
                'This is a book about the life and scientific work of Alfred Wegener, whose reputation '
                'today rests with his theory of continental displacements, better known as ‘continental '
                'drift’. Wegener proposed this theory in 1912 and developed it extensively for nearly '
                '20 years. His book on the subject,\n'
                'The Origin of Continents\n'
                'and\n'
                'Oceans\n'
                ', went through four editions and was the focus of an international controversy in his '
                'lifetime and for some years after his death.\n'
                'Wegener’s basic idea was that many mysteries about the Earth’s history could be solved '
                'if one supposed that the continents moved laterally, rather than supposing that they '
                'remained fixed in place. Wegener showed in great detail how such continental movements '
                'were plausible and how they worked, using evidence from a large number of sciences '
                'including geology, geophysics, paleontology, and climatology. Wegener’s idea – that '
                'the continents move – is at the heart of the theory that guides Earth sciences today: '
                'namely plate tectonics. Plate tectonics is in many respects quite different from '
                'Wegener’s proposal, in the same way that modern evolutionary theory is very different '
                'from the ideas Charles Darwin proposed in the 1850s about biological evolution. Yet '
                'plate tectonics is a descendant of Alfred Wegener’s theory of continental drift, in '
                'quite the same way that modern evolutionary theory is a descendant of Darwin’s theory '
                'of natural selection.\n'
                'When I started writing about Wegener’s life and work, one of the most intriguing '
                'things about him for me was that, although he came up with a theory on continental '
                'drift, he was not a geologist. He trained as an astronomer and pursued a career in '
                'atmospheric physics. When he proposed the theory of continental displacements in 1912, '
                'he was a lecturer in physics and astronomy at the University of Marburg, in southern '
                'Germany. However, he was not an ‘unknown’. In 1906 he had set a world record (with his '
                'brother Kurt) for time aloft in a hot-air balloon: 52 hours. Between 1906 and 1908 he '
                'had taken part in a highly publicized and extremely dangerous expedition to the coast '
                'of northeast Greenland. He had also made a name for himself amongst a small circle of '
                'meteorologists and atmospheric physicists in Germany as the author of a textbook,\n'
                'Thermodynamics of the Atmosphere\n'
                '(1911), and of a number of interesting scientific papers.\n'
                'As important as Wegener’s work on continental drift has turned out to be, it was '
                'largely a sideline to his interest in atmospheric physics, geophysics, and '
                'paleoclimatology*, and thus I have been at great pains to put Wegener’s work on '
                'continental drift in the larger context of his other scientific work, and in the even '
                'larger context of atmospheric sciences in his lifetime. This is a ‘continental drift '
                'book’ only to the extent that Wegener was interested in that topic and later became '
                'famous for it. My treatment of his other scientific work is no less detailed, though I '
                'certainly have devoted more attention to the reception of his ideas on continental '
                'displacement, as they were much more controversial than his other work.\n'
                'Readers interested in the specific detail of Wegener’s career will see that he often '
                'stopped pursuing a given line of investigation (sometimes for years on end), only to '
                'pick it up later. I have tried to provide guideposts to his rapidly shifting interests '
                'by characterizing different phases of his life as careers in different sciences, which '
                'is reflected in the titles of the chapters. Thus, the index should be a sufficient '
                'guide for those interested in a particular aspect of Wegener’s life but perhaps not '
                'all of it. My own feeling, however, is that the parts do not make as much sense on '
                'their own as do all of his activities taken together. In this respect I urge readers '
                'to try to experience Wegener’s life as he lived it, with all the interruptions, '
                'changes of mind, and renewed efforts this entailed.\n'
                'Wegener left behind a few published works but, as was standard practice, these '
                'reported the results of his work – not the journey he took to reach that point. Only a '
                'few hundred of the many thousands of letters he wrote and received in his lifetime '
                'have survived and he didn’t keep notebooks or diaries that recorded his life and '
                'activities. He was not active (with a few exceptions) in scientific societies, and did '
                'not seek to find influence or advance his ideas through professional contacts and '
                'politics, spending most of his time at home in his study reading and writing, or in '
                'the field collecting observations.\n'
                'Some famous scientists, such as Newton, Darwin, and Einstein, left mountains of '
                'written material behind, hundreds of notebooks and letters numbering in the tens of '
                'thousands. Others, like Michael Faraday, left extensive journals of their thoughts and '
                'speculations, parallel to their scientific notebooks. The more such material a '
                'scientist leaves behind, the better chance a biographer has of forming an accurate '
                'picture of how a scientist’s ideas took shape and evolved.\n'
                'I am firmly of the opinion that most of us, Wegener included, are not in any real '
                'sense the authors of our own lives. We plan, think, and act, often with apparent '
                'freedom, but most of the time our lives ‘happen to us’, and we only retrospectively '
                'turn this happenstance into a coherent narrative of fulfilled intentions. This book, '
                'therefore, is a story both of the life and scientific work that Alfred Wegener planned '
                'and intended and of the life and scientific work that actually ‘happened to him’. '
                'These are, as I think you will soon see, not always the same thing.\n'
                '—————\n'
                '* Paleoclimatology – The study of past climates',
     'qrange': (27, 40),
     'sections': [{'label': 'Questions 27-30 - Yes No Not Given',
                   'type': 'radio',
                   'options': ['YES', 'NO', 'NOT GIVEN'],
                   'intro': 'Questions 27-30\n'
                            'Do the following statements agree with the claims of the writer in The '
                            'Reading Passage?\n'
                            'In boxes on your answer sheet, write\n'
                            'YES\n'
                            'if the statement agrees with the claims of the writer\n'
                            'NO\n'
                            'if the statement contradicts the claims of the writer\n'
                            'NOT\n'
                            'GIVEN\n'
                            'if it is impossible to say what the writer thinks about this',
                   'questions': {27: 'Wegener’s ideas about continental drift were widely disputed '
                                     'while he was alive.',
                                 28: 'The idea that the continents remained fixed in place was defended '
                                     'in a number of respected scientific publications.',
                                 29: 'Wegener relied on a limited range of scientific fields to support '
                                     'his theory of continental drift',
                                 30: 'The similarities between Wegener’s theory of continental drift '
                                     'and modern-day plate tectonics are enormous.'}},
                  {'label': 'Questions 31-36 - Summary Drag Drop',
                   'type': 'summary_drag_drop',
                   'intro': 'Questions 31-36\n'
                            'Complete the summary using the list of phrases,\n'
                            'A-J\n'
                            ', below.\n'
                            'Write the correct letter,\n'
                            'A-J\n'
                            ', in boxes on your answer sheet.\n'
                            'Wegener’s life and work\n'
                            'One of the remarkable things about Wegener from a',
                   'summary_title': 'One of the remarkable things about Wegener from a',
                   'word_options': [('A', 'modest fame'),
                                    ('B', 'vast range'),
                                    ('C', 'record-breaking achievement'),
                                    ('D', 'research methods')],
                   'summary_items': [(31,
                                      'Complete the summary using the list of phrases, A-J , below. '
                                      'Write the correct letter, A-J , in boxes on your answer sheet. '
                                      'Wegener’s life and work One of the remarkable things about '
                                      'Wegener from a',
                                      'is that although he proposed a theory of continental drift, he '
                                      'was not a geologist. His'),
                                     (32,
                                      '_ is that although he proposed a theory of continental drift, he '
                                      'was not a geologist. His',
                                      'were limited to atmospheric physics. However, at the time he '
                                      'proposed his theory of continental drift in 1912, he was already '
                                      'a person of'),
                                     (33,
                                      '_ were limited to atmospheric physics. However, at the time he '
                                      'proposed his theory of continental drift in 1912, he was already '
                                      'a person of',
                                      '. Six years previously, there had been his'),
                                     (34,
                                      '_ . Six years previously, there had been his',
                                      'of 52 hours in a hot-air balloon, followed by his '
                                      'well-publicised but'),
                                     (35,
                                      '_ of 52 hours in a hot-air balloon, followed by his '
                                      'well-publicised but',
                                      'of Greenland’s coast. With the publication of his textbook on '
                                      'thermodynamics, he had also come to the attention of a'),
                                     (36,
                                      '_ of Greenland’s coast. With the publication of his textbook on '
                                      'thermodynamics, he had also come to the attention of a',
                                      'of German scientists.')],
                   'questions': {31: 'Answer for question 31',
                                 32: 'Answer for question 32',
                                 33: 'Answer for question 33',
                                 34: 'Answer for question 34',
                                 35: 'Answer for question 35',
                                 36: 'Answer for question 36'}},
                  {'label': 'Questions 37-40 - MCQ',
                   'type': 'mcq',
                   'questions': {37: {'prompt': 'What is Mott T Greene doing in the fifth paragraph?',
                                      'options': ['describing what motivated him to write the book',
                                                  'explaining why it is desirable to read the whole '
                                                  'book',
                                                  'suggesting why Wegener pursued so many different '
                                                  'careers',
                                                  'indicating what aspects of Wegener’s life interested '
                                                  'him most']},
                                 38: {'prompt': 'What is said about Wegener in the sixth paragraph?',
                                      'options': ['He was not a particularly ambitious person.',
                                                  'He kept a record of all his scientific observations.',
                                                  'He did not adopt many of the scientific practices of '
                                                  'the time.',
                                                  'He enjoyed discussing new discoveries with other '
                                                  'scientists.']},
                                 39: {'prompt': 'What does Greene say about some other famous '
                                                'scientists?',
                                      'options': ['Their published works had a greater impact than '
                                                  'Wegener’s did.',
                                                  'They had fewer doubts about their scientific ideas '
                                                  'than Wegener did.',
                                                  'Their scientific ideas were more controversial than '
                                                  'Wegener’s.',
                                                  'They are easier subjects to write about than '
                                                  'Wegener.']},
                                 40: {'prompt': 'What is Greene’s main point in the final paragraph?',
                                      'options': ['It is not enough in life to have good intentions.',
                                                  'People need to plan carefully if they want to '
                                                  'succeed.',
                                                  'People have little control over many aspects of '
                                                  'their lives.',
                                                  'It is important that people ensure they have the '
                                                  'freedom to act.']}}}]}}


class IELTSReadingApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("IELTS Reading - Cambridge IELTS 18 Academic Reading Test 4")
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
        tk.Label(bar, text="Cambridge IELTS 18 Academic Reading Test 4", bg=BAR_BG, fg="#555", font=("Segoe UI", 10)).pack(side="left", padx=4)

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



