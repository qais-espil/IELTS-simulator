# -*- coding: utf-8 -*-
import re
import tkinter as tk
from tkinter import ttk, messagebox

# ------------------------------------------------------------
# IELTS Reading Simulation - Cambridge IELTS 18 Academic Reading Test 3
# ------------------------------------------------------------
# Generated from scripting source: scripting/18/cambridge-ielts-18-academic-reading-test-3.json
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
ORDERLESS_GROUPS = []

TEST_DATA = {1: {'title': 'Materials to take us beyond concrete',
     'passage': 'Concrete is everywhere, but it’s bad for the planet, generating large amounts of '
                'carbon dioxide – alternatives are being developed\n'
                'A\n'
                'Concrete is the second most used substance in the global economy, after water – and '
                'one of the world’s biggest single sources of greenhouse gas emissions. The chemical '
                'process by which cement, the key ingredient of concrete, is created results in large '
                'quantities of carbon dioxide. The UN estimates that there will be 9.8 billion people '
                'living on the planet by mid-century. They will need somewhere to live. If concrete is '
                'the only answer to the construction of new cities, then carbon emissions will soar, '
                'aggravating global warming. And so scientists have started innovating with other '
                'materials, in a scramble for alternatives to a universal commodity that has '
                'underpinned our modem life for many years.\n'
                'B\n'
                'The problem with replacing concrete is that it is so very good at what it does. Chris '
                'Cheeseman, an engineering professor at Imperial College London, says the key thing to '
                'consider is the extent to which concrete is used around the world, and is likely to '
                'continue to be used. ‘Concrete is not a high-carbon product. Cement is high carbon, '
                'but concrete is not. But it is the scale on which it is used that makes it high '
                'carbon. The sheer scale of manufacture is so huge, that is the issue.’\n'
                'C\n'
                'Not only are the ingredients of concrete relatively cheap and found in abundance in '
                'most places around the globe, the stuff itself has marvellous properties: Portland '
                'cement, the vital component of concrete, is mouldable and pourable, but quickly sets '
                'hard. Cheeseman also notes another advantage: concrete and steel have similar thermal '
                'expansion properties, so steel can be used to reinforce concrete, making it far '
                'stronger and more flexible as a building material than it could be on its own. '
                'According to Cheeseman, all these factors together make concrete hard to beat. '
                '‘Concrete is amazing stuff. Making anything with similar properties is going to be '
                'very difficult.’\n'
                'D\n'
                'A possible alternative to concrete is wood. Making buildings from wood may seem like a '
                'rather medieval idea, but climate change is driving architects to turn to treated '
                'timber as a possible resource. Recent years have seen the emergence of tall buildings '
                'constructed almost entirely from timber. Vancouver, Vienna and Brumunddal in Norway '
                'are all home to constructed tall, wooden buildings.\n'
                'E\n'
                'Using wood to construct buildings, however, is not straightforward. Wood expands as it '
                'absorbs moisture from the air and is susceptible to pests, not to mention fire. But '
                'treating wood and combining it with other materials can improve its properties. '
                'Cross-laminated timber is engineered wood. An adhesive is used to stick layers of '
                'solid-sawn timber together, crosswise, to form building blocks. This material is light '
                'but has the strength of concrete and steel. Construction experts say that wooden '
                'buildings can be constructed at a greater speed than ones of concrete and steel and '
                'the process, it seems, is quieter.\n'
                'F\n'
                'Stora Enso is Europe’s biggest supplier of cross-laminated timber, and its '
                'vice-president Markus Mannstrom reports that the company is seeing increasing demand '
                'globally for building in wood, with climate change concerns the key driver. Finland, '
                'with its large forests, where Stora Enso is based, has been leading the way, but the '
                'company is seeing a rise in demand for its timber products across the world, including '
                'in Asia. Of course, using timber in a building also locks away the carbon that it '
                'absorbed as it grew. But even treated wood has its limitations and only when a wider '
                'range of construction projects has been proven in practice will it be possible to see '
                'wood as a real alternative to concrete in constructing tall buildings.\n'
                'G\n'
                'Fly ash and slag from iron ore are possible alternatives to cement in a concrete mix. '
                'Fly ash, a byproduct of coal-burning power plants, can be incorporated into concrete '
                'mixes to make up as much as 15 to 30% of the cement, without harming the strength or '
                'durability of the resulting mix. Iron-ore slag, a byproduct of the iron-ore smelting '
                'process, can be used in a similar way. Their incorporation into concrete mixes has the '
                'potential to reduce greenhouse gas emissions.\n'
                'But Anna Surgenor, of the UK’s Green Building Council, notes that although these waste '
                'products can save carbon in the concrete mix, their use is not always straightforward. '
                '‘It’s possible to replace the cement content in concrete with waste products to lower '
                'the overall carbon impact. But there are several calculations that need to be '
                'considered across the entire life cycle of the building- these include factoring in '
                'where these materials are being shipped from. If they are transported over long '
                'distances, using fossil fuels, the use of alternative materials might not make sense '
                'from an overall carbon reduction perspective.’\n'
                'H\n'
                'While these technologies are all promising ideas, they are either unproven or based on '
                'materials that are not abundant. In their overview of innovation in the concrete '
                'industry, Felix Preston and Johanna Lehne of the UK’s Royal Institute of International '
                'Affairs reached the conclusion that, ‘Some novel cements have been discussed for more '
                'than a decade within the research community, without breaking through. At present, '
                'these alternatives are rarely as cost-effective as conventional cement, and they face '
                'raw-material shortages and resistance from customers.’',
     'qrange': (1, 13),
     'sections': [{'label': 'Questions 1-4 - Matching',
                   'type': 'combo',
                   'choices': ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H'],
                   'intro': 'Questions 1-4\n'
                            'The Reading Passage has eight sections,\n'
                            'A-H\n'
                            '.\n'
                            'Which section contains the following information?\n'
                            'Write the correct letter,\n'
                            'A-H\n'
                            ', in boxes on your answer sheet.\n'
                            'A\n'
                            'B\n'
                            'C\n'
                            'D\n'
                            'E\n'
                            'F\n'
                            'G\n'
                            'H',
                   'questions': {1: 'an explanation of the industrial processes that create potential '
                                    'raw materials for concrete',
                                 2: 'a reference to the various locations where high-rise wooden '
                                    'buildings can be found',
                                 3: 'an indication of how widely available the raw materials of '
                                    'concrete are',
                                 4: 'the belief that more high-rise wooden buildings are needed before '
                                    'wood can be regarded as a viable construction material'}},
                  {'label': 'Questions 5-8 - Completion',
                   'type': 'entry',
                   'intro': 'Questions 5-8\n'
                            'Complete the summary below.\n'
                            'Choose\n'
                            'ONE WORD ONLY\n'
                            'from the passage for each answer.\n'
                            'Write your answers in boxes on your answer sheet.\n'
                            'Making buildings with wood\n'
                            'Wood is a traditional building material, but current environmental '
                            'concerns are encouraging',
                   'questions': {5: 'n your answer sheet. Making buildings with wood Wood is a '
                                    'traditional building material, but current environmental concerns '
                                    'are encouraging ____ to use wood in modern construction projects. '
                                    'Using wood, however, has its challenges. For example, as',
                                 6: 'to use wood in modern construction projects. Using wood, however, '
                                    'has its challenges. For example, as ____ in the atmosphere enters '
                                    'wood, it increases in size. In addition, wood is prone to pests '
                                    'and the risk of fire is greater. However, wood can be turned into '
                                    'a better construction material if it is treated and combined with '
                                    'other materials. In one process,',
                                 7: 'in the atmosphere enters wood, it increases in size. In addition, '
                                    'wood is prone to pests and the risk of fire is greater. However, '
                                    'wood can be turned into a better construction material if it is '
                                    'treated and combined with other materials. In one process, ____ of '
                                    'solid wood are glued together to create building blocks. These '
                                    'blocks are lighter than concrete and steel but equal them in '
                                    'strength. Experts say that wooden buildings are an improvement on '
                                    'those made of concrete and steel in terms of the',
                                 8: 'of solid wood are glued together to create building blocks. These '
                                    'blocks are lighter than concrete and steel but equal them in '
                                    'strength. Experts say that wooden buildings are an improvement on '
                                    'those made of concrete and steel in terms of the ____ with which '
                                    'they can be constructed and how much noise is generated by the '
                                    'process.'}},
                  {'label': 'Questions 9-13 - Matching',
                   'type': 'combo',
                   'choices': ['A', 'B', 'C', 'D'],
                   'intro': 'Questions 9-13\n'
                            'Look at the following statements and the list of people below.\n'
                            'Match each statement with the correct person,\n'
                            ',\n'
                            ',\n'
                            'or\n'
                            '.\n'
                            'Write the correct letter,\n'
                            ',\n'
                            ',\n'
                            'or\n'
                            ', in boxes on your answer sheet.\n'
                            'NB\n'
                            'You may use any letter more than once.\n'
                            'List of People\n'
                            'Chris Cheeseman\n'
                            'Markus Mannstrom\n'
                            'Anna Surgenor\n'
                            'Felix Preston and Johanna Lehne\n'
                            'List\n'
                            'A  ,\n'
                            'B  ,\n'
                            'C  or\n'
                            'D  .',
                   'questions': {9: 'The environmental advantage of cement alternatives may not be as '
                                    'great as initially assumed.',
                                 10: 'It would be hard to create a construction alternative to concrete '
                                     'that offers so many comparable benefits.',
                                 11: 'Worries about the environment have led to increased interest in '
                                     'wood as a construction material.',
                                 12: 'Expense has been a factor in the negative response to the '
                                     'development of new cements.',
                                 13: 'The environmental damage caused by concrete is due to it being '
                                     'produced in large quantities.'}}]},
 2: {'title': 'The steam car',
     'passage': 'The successes and failures of the Doble brothers and their steam cars\n'
                'A\n'
                'When primitive automobiles first began to appear in the 1800s, their engines were '
                'based on steam power. Steam had already enjoyed a long and successful career in the '
                'railways, so it was only natural that the technology evolved into a miniaturized '
                'version which was separate from the trains. But these early cars inherited steam’s '
                'weaknesses along with its strengths. The boilers had to be lit by hand, and they '
                'required about twenty minutes to build up pressure before they could be driven. '
                'Furthermore, their water reservoirs only lasted for about thirty miles before needing '
                'replenishment. Despite such shortcomings, these newly designed self-propelled '
                'carriages offered quick transportation, and by the early 1900s it was not uncommon to '
                'see such machines shuttling wealthy citizens around town.\n'
                'B\n'
                'But the glory days of steam cars were few. A new technology called the Internal '
                'Combustion Engine soon appeared, which offered the ability to drive down the road just '
                'moments after starting up. At first, these noisy gasoline cars were unpopular because '
                'they were more complicated to operate and they had difficult hand-crank starters, '
                'which were known to break arms when the engines backfired. But in 1912 General Motors '
                'introduced the electric starter, and over the following few years steam power was '
                'gradually phased out.\n'
                'C\n'
                'Even as the market was declining, four brothers made one last effort to rekindle the '
                'technology. Between 1906 and 1909, while still attending high school, Abner Doble and '
                'his three brothers built their first steam car in their parents’ basement. It '
                'comprised parts taken from a wrecked early steam car but reconfigured to drive an '
                'engine of their own design. Though it did not run well, the Doble brothers went on to '
                'build a second and third prototype in the following years. Though the Doble boys’ '
                'third prototype, nicknamed the Model B, still lacked the convenience of an internal '
                'combustion engine, it drew the attention of automobile trade magazines due to its '
                'numerous improvements over previous steam cars. The Model B proved to be superior to '
                'gasoline automobiles in many ways. Its high-pressure steam drove the engine pistons in '
                'virtual silence, in contrast to clattering gas engines which emitted the aroma of '
                'burned hydrocarbons. Perhaps most impressively, the Model B was amazingly swift. It '
                'could accelerate from zero to sixty miles per hour in just fifteen seconds, a feat '
                'described as ‘remarkable acceleration’ by\n'
                'Automobile\n'
                'magazine in 1914.\n'
                'D\n'
                'The following year Abner Doble drove the Model B from Massachusetts to Detroit in '
                'order to seek investment in his automobile design, which he used to open the General '
                'Engineering Company. He and his brothers immediately began working on the Model C, '
                'which was intended to expand upon the innovations of the Model B. The brothers added '
                'features such as a key-based ignition in the cabin, eliminating the need for the '
                'operator to manually ignite the boiler. With these enhancements, the Dobles’ new car '
                'company promised a steam vehicle which would provide all of the convenience of a '
                'gasoline car, but with much greater speed, much simpler driving controls, and a '
                'virtually silent powerplant. By the following April, the General Engineering Company '
                'had received 5,390 deposits for Doble Detroits, which were scheduled for delivery in '
                'early 1918.\n'
                'E\n'
                'Later that year Abner Doble delivered unhappy news to those eagerly awaiting the '
                'delivery of their modem new cars. Those buyers who received the handful of completed '
                'cars complained that the vehicles were sluggish and erratic, sometimes going in '
                'reverse when they should go forward. The new engine design, though innovative, was '
                'still plagued with serious glitches.\n'
                'F\n'
                'The brothers made one final attempt to produce a viable steam automobile. In early '
                '1924, the Doble brothers shipped a Model E to New York City to be road-tested by the '
                'Automobile Club of America. After sitting overnight in freezing temperatures, the car '
                'was pushed out into the road and left to sit for over an hour in the frosty morning '
                'air. At the turn of the key, the boiler lit and reached its operating pressure inside '
                'of forty seconds. As they drove the test vehicle further, they found that its evenly '
                'distributed weight lent it surprisingly good handling, even though it was so heavy. As '
                'the new Doble steamer was further developed and tested, its maximum speed was pushed '
                'to over a hundred miles per hour, and it achieved about fifteen miles per gallon of '
                'kerosene with negligible emissions.\n'
                'G\n'
                'Sadly, the Dobles’ brilliant steam car never was a financial success. Priced at around '
                '$18,000 in 1924, it was popular only among the very wealthy. Plus, it is said that no '
                'two Model Es were quite the same, because Abner Doble tinkered endlessly with the '
                'design. By the time the company folded in 1931, fewer than fifty of the amazing Model '
                'E steam cars had been produced. For his whole career, until his death in 1961, Abner '
                'Doble remained adamant that steam-powered automobiles were at least equal to gasoline '
                'cars, if not superior. Given the evidence, he may have been right. Many of the Model E '
                'Dobles which have survived are still in good working condition, some having been '
                'driven over half a million miles with only normal maintenance. Astonishingly, an '
                'unmodified Doble Model E runs clean enough to pass the emissions laws in California '
                'today, and they are pretty strict. It is true that the technology poses some difficult '
                'problems, but you cannot help but wonder how efficient a steam car might be with the '
                'benefit of modem materials and computers. Under the current pressure to improve '
                'automotive performance and reduce emissions, it is not unthinkable that the steam car '
                'may rise again.',
     'qrange': (14, 26),
     'sections': [{'label': 'Questions 14-20 - Matching Headings',
                   'type': 'heading_drag_drop',
                   'intro': 'Questions 14-20\n'
                            'The Reading Passage has seven paragraphs,\n'
                            'A-G\n'
                            '.\n'
                            'Choose the correct heading for each paragraph from the list of headings '
                            'below.\n'
                            'Write the correct number,\n'
                            'i-viii\n'
                            ', in boxes on your answer sheet.',
                   'heading_options': [('i',
                                        'A period in cold conditions before the technology is assessed'),
                                       ('ii', 'Marketing issues lead to failure'),
                                       ('iii', 'Good and bad aspects of steam technology are passed on'),
                                       ('iv', 'A possible solution to the issues of today'),
                                       ('v', 'Further improvements lead to commercial orders'),
                                       ('vi',
                                        'Positive publicity at last for this quiet, clean, fast '
                                        'vehicle'),
                                       ('vii', 'A disappointing outcome for customers'),
                                       ('viii', 'A better option than the steam car arises')],
                   'questions': {14: 'Paragraph A',
                                 15: 'Paragraph B',
                                 16: 'Paragraph C',
                                 17: 'Paragraph D',
                                 18: 'Paragraph E',
                                 19: 'Paragraph F',
                                 20: 'Paragraph G'}},
                  {'label': 'Questions 21-23 - MCQ',
                   'type': 'mcq',
                   'questions': {21: {'prompt': 'What point does the writer make about the steam car in '
                                                'Paragraph B?',
                                      'options': ['Its success was short-lived.',
                                                  'Not enough cars were made.',
                                                  'Car companies found them hard to sell.',
                                                  'People found them hard to drive.']},
                                 22: {'prompt': 'When building their first steam car, the Doble '
                                                'brothers',
                                      'options': ['constructed all the parts themselves.',
                                                  'made written notes at each stage of the '
                                                  'construction.',
                                                  'needed several attempts to achieve a competitive '
                                                  'model.',
                                                  'sought the advice of experienced people in the car '
                                                  'industry.']},
                                 23: {'prompt': 'In order to produce the Model C, the Doble brothers',
                                      'options': ['moved production to a different city.',
                                                  'raised financial capital.',
                                                  'employed an additional worker.',
                                                  'abandoned their earlier designs.']}}},
                  {'label': 'Questions 24-26 - Completion',
                   'type': 'entry',
                   'intro': 'Questions 24-26\n'
                            'Complete the summary below.\n'
                            'Choose ONE WORD ANDIOR A NUMBER from the passage for each answer.\n'
                            'Write your answers in boxes on your answer sheet.\n'
                            'The Model E\n'
                            'The Model E was road-tested in 1924 by the Automobile Club of America. '
                            'They found it easy to drive, despite its weight, and it impressed the '
                            'spectators. A later version of the Model E raised its',
                   'questions': {24: 'lub of America. They found it easy to drive, despite its weight, '
                                     'and it impressed the spectators. A later version of the Model E '
                                     'raised its ____ , while keeping its emissions extremely low. The '
                                     'steam car was too expensive for many people and its design was '
                                     'constantly being altered. Under',
                                 25: '_ , while keeping its emissions extremely low. The steam car was '
                                     'too expensive for many people and its design was constantly being '
                                     'altered. Under ____ cars were produced before the company went '
                                     'out of business. However, even today, there are Model Es on the '
                                     'road in the US. They are straightforward to maintain, and they '
                                     'satisfy California’s',
                                 26: '_ cars were produced before the company went out of business. '
                                     'However, even today, there are Model Es on the road in the US. '
                                     'They are straightforward to maintain, and they satisfy '
                                     'California’s ____ emissions laws. Perhaps today’s technology and '
                                     'materials would help us revive the steam car.'}}]},
 3: {'title': 'The case for mixed-ability classes',
     'passage': 'Picture this scene. It’s an English literature lesson in a UK school, and the teacher '
                'has just read an extract from Shakespeare’s\n'
                'Romeo\n'
                'and\n'
                'Juliet\n'
                'with a class of 15-year-olds. He’s given some of the students copies of\n'
                'No\n'
                'Fear\n'
                'Shakespeare\n'
                ', a kid-friendly translation of the original. For three students, even these literacy '
                'demands are beyond them. Another girl simply can’t focus and he gives her pens and '
                'paper to draw with. The teacher can ask the\n'
                'No\n'
                'Fear\n'
                'group to identify the key characters and maybe provide a tentative plot summary. He '
                'can ask most of the class about character development, and five of them might be able '
                'to support their statements with textual evidence. Now two curious students are '
                'wondering whether Shakespeare advocates living a life of moderation or one of '
                'passionate engagement.\n'
                'As a teacher myself, I’d think my lesson would be going rather well if the discussion '
                'went as described above. But wouldn’t this kind of class work better if there weren’t '
                'such a huge gap between the top and the bottom? If we put all the kids who needed '
                'literacy support into one class, and all the students who want to discuss the virtue '
                'of moderation into another?\n'
                'The practice of ‘streaming’, or ‘tracking’, involves separating students into classes '
                'depending on their diagnosed levels of attainment. At a macro level, it requires the '
                'establishment of academically selective schools for the brightest students, and '
                'comprehensive schools for the rest. Within schools, it means selecting students into a '
                '‘stream’ of general ability, or ‘sets’ of subject-specific ability. The practice is '
                'intuitively appealing to almost every stakeholder.\n'
                'I have heard the mixed-ability model attacked by way of analogy: a group hike. The '
                'fittest in the group take the lead and set a brisk pace, only to have to stop and wait '
                'every 20 minutes. This is frustrating, and their enthusiasm wanes. Meanwhile, the '
                'slowest ones are not only embarrassed but physically struggling to keep up. What’s '
                'worse, they never get a long enough break. They honestly just want to quit. Hiking, '
                'they feel, is not for them.\n'
                'Mixed-ability classes bore students, frustrate parents and bum out teachers. The '
                'brightest ones will never summit Mount Qomolangma, and the stragglers won’t enjoy the '
                'lovely stroll in the park they are perhaps more suited to. Individuals suffer at the '
                'demands of the collective, mediocrity prevails. So: is learning like hiking?\n'
                'The current pedagogical paradigm is arguably that of constructivism, which emerged out '
                'of the work of psychologist Lev Vygotsky. In the 1930s, Vygotsky emphasised the '
                'importance of targeting a student’s specific ‘zone of proximal development’ (ZPD). '
                'This is the gap between what they can achieve only with support – teachers, textbooks, '
                'worked examples, parents and so on – and what they can achieve independently. The '
                'purpose of teaching is to provide and then gradually remove this ‘scaffolding’ until '
                'they are autonomous. If we accept this model, it follows that streaming students with '
                'similar ZPDs would be an efficient and effective solution. And that forcing everyone '
                'on the same hike – regardless of aptitude – would be madness.\n'
                'Despite all this, there is limited empirical evidence to suggest that streaming '
                'results in better outcomes for students. Professor John Hattie, director of the '
                'Melbourne Education Research Institute, notes that ‘tracking has minimal effects on '
                'learning outcomes’. What is more, streaming appears to significantly – and negatively '
                '– affect those students assigned to the lowest sets. These students tend to have much '
                'higher representation of low socioeconomic class. Less significant is the small '
                'benefit for those lucky clever students in the higher sets. The overall result is that '
                'the smart stay smart and the dumb get dumber, further entrenching the social divide.\n'
                'In the latest update of Hattie’s influential meta-analysis of factors influencing '
                'student achievement, one of the most significant factors is the teachers’ estimate of '
                'achievement. Streaming students by diagnosed achievement automatically limits what the '
                'teacher feels the student is capable of. Meanwhile, in a mixed environment, teachers’ '
                'estimates need to be more diverse and flexible.\n'
                'While streaming might seem to help teachers effectively target a student’s ZPD, it can '
                'underestimate the importance of peer-to-peer learning. A crucial aspect of '
                'constructivist theory is the role of the MKO – ‘more knowledgeable other’ – in '
                'knowledge construction. While teachers are traditionally the MKOs in classrooms, the '
                'value of knowledgeable student peers must not go unrecognised either.\n'
                'I find it amazing to watch students get over an idea to their peers in ways that I '
                'would never think of. They operate with different language tools and different social '
                'tools from teachers and, having just learnt it themselves, they possess similar '
                'cognitive structures to their struggling classmates. There is also something exciting '
                'about passing on skills and knowledge that you yourself have just mastered – a certain '
                'pride and zeal, a certain freshness to the interaction between ‘teacher’ and ‘learner’ '
                'that is often lost by the expert for whom the steps are obvious and the joy of '
                'discovery forgotten.\n'
                'Having a variety of different abilities in a collaborative learning environment '
                'provides valuable resources for helping students meet their learning needs, not to '
                'mention improving their communication and social skills. And today, more than ever, we '
                'need the many to flourish – not suffer at the expense of a few bright stars. Once a '
                'year, I go on a hike with my class, a mixed bunch of students. It is challenging. The '
                'fittest students realise they need to encourage the reluctant. There are lookouts who '
                'report back, and extra items to carry for others. We make it – together.',
     'qrange': (27, 40),
     'sections': [{'label': 'Questions 27-30 - MCQ',
                   'type': 'mcq',
                   'questions': {27: {'prompt': 'The writer describes the Romeo and Juliet lesson in '
                                                'order to demonstrate',
                                      'options': ['how few students are interested in literature.',
                                                  'how a teacher handles a range of learning needs.',
                                                  'how unsuitable Shakespeare is for most teenagers.',
                                                  'how weaker students can disrupt their classmates’ '
                                                  'learning.']},
                                 28: {'prompt': 'What does the writer say about streaming in the third '
                                                'paragraph?',
                                      'options': ['It has a very broad appeal.',
                                                  'It favours cleverer students.',
                                                  'It is relatively simple to implement.',
                                                  'It works better in some schools than others.']},
                                 29: {'prompt': 'What idea is suggested by the reference to Mount '
                                                'Qomolangma in the fifth paragraph?',
                                      'options': ['students following unsuitable paths',
                                                  'students attempting interesting tasks',
                                                  'students not achieving their full potential',
                                                  'students not being aware of their limitations']},
                                 30: {'prompt': 'What does the word ‘scaffolding’ in the sixth '
                                                'paragraph refer to?',
                                      'options': ['the factors which prevent a student from learning '
                                                  'effectively',
                                                  'the environment where most of a student’s learning '
                                                  'takes place',
                                                  'the assistance given to a student in their initial '
                                                  'stages of learning',
                                                  'the setting of appropriate learning targets for a '
                                                  'student’s aptitude']}}},
                  {'label': 'Questions 31-35 - Summary Drag Drop',
                   'type': 'summary_drag_drop',
                   'intro': 'Questions 31-35\n'
                            'Complete the summary using the list of phrases,\n'
                            'A-l\n'
                            ', below.\n'
                            'Write the correct letter,\n'
                            'A-l\n'
                            ', in boxes on your answer sheet.\n'
                            'Is streaming effective?\n'
                            'According to Professor John Hattie of the Melbourne Education Research '
                            'Institute there is very little indication that streaming leads to',
                   'summary_title': 'Is streaming effective?',
                   'word_options': [('A', 'wrong classes'),
                                    ('B', 'lower expectations'),
                                    ('C', 'average learners'),
                                    ('D', 'bottom sets')],
                   'summary_items': [(31,
                                      'Complete the summary using the list of phrases, A-l , below. '
                                      'Write the correct letter, A-l , in boxes on your answer sheet. '
                                      'Is streaming effective? According to Professor John Hattie of '
                                      'the Melbourne Education Research Institute there is very little '
                                      'indication that streaming leads to',
                                      '. He points out that, in schools which use streaming, the most '
                                      'significant impact is on those students placed in the'),
                                     (32,
                                      '_ . He points out that, in schools which use streaming, the most '
                                      'significant impact is on those students placed in the',
                                      ', especially where a large proportion of them have'),
                                     (33,
                                      '_ , especially where a large proportion of them have',
                                      '. Meanwhile, for the'),
                                     (34,
                                      '_ . Meanwhile, for the',
                                      ', there appears to be only minimal advantage. A further issue is '
                                      'that teachers tend to have'),
                                     (35,
                                      '_ , there appears to be only minimal advantage. A further issue '
                                      'is that teachers tend to have',
                                      'of students in streamed groups.')],
                   'questions': {31: 'Answer for question 31',
                                 32: 'Answer for question 32',
                                 33: 'Answer for question 33',
                                 34: 'Answer for question 34',
                                 35: 'Answer for question 35'}},
                  {'label': 'Questions 36-40 - Yes No Not Given',
                   'type': 'radio',
                   'options': ['YES', 'NO', 'NOT GIVEN'],
                   'intro': 'Questions 36-40\n'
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
                   'questions': {36: 'The Vygotsky model of education supports the concept of a '
                                     'mixed-ability class.',
                                 37: 'Some teachers are uncertain about allowing students to take on '
                                     'MKO roles in the classroom.',
                                 38: 'It can be rewarding to teach knowledge which you have only '
                                     'recently acquired.',
                                 39: 'The priority should be to ensure that the highest-achieving '
                                     'students attain their goals.',
                                 40: 'Taking part in collaborative outdoor activities with teachers and '
                                     'classmates can improve student outcomes in the classroom.'}}]}}


class IELTSReadingApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("IELTS Reading - Cambridge IELTS 18 Academic Reading Test 3")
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
        tk.Label(bar, text="Cambridge IELTS 18 Academic Reading Test 3", bg=BAR_BG, fg="#555", font=("Segoe UI", 10)).pack(side="left", padx=4)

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



