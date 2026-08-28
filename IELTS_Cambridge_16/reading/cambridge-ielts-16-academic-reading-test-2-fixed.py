import re
import tkinter as tk
from tkinter import ttk, messagebox

# ------------------------------------------------------------
# IELTS Reading Simulation – Mock Test 16 Test 2
# ------------------------------------------------------------
# This file is fully self-contained.
# The passages and questions are embedded below, so the program
# does NOT ask the user to open or upload a JSON file when it runs.
#
# Features:
#   • 3 passages, 40 questions
#   • Timer, highlight, notes, flags
#   • Scrollable passages & questions
#   • Part-switcher buttons and question navigation
#   • Data-driven question rendering from embedded TEST_DATA
#   • Drag/drop summary blocks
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

# Answer key added from the answer-key image supplied by the user.
# The checker is case-insensitive, so entries like "ridgeway" and "Ridgeway" both work.
ANSWER_KEY = {
    1: "TRUE",
    2: "NOT GIVEN",
    3: "TRUE",
    4: "FALSE",
    5: "FALSE",
    6: "TRUE",
    7: "TRUE",
    8: "NOT GIVEN",
    9: "Ridgeway",
    10: "documents",
    11: "soil",
    12: "fertility",
    13: "Rhiannon",
    14: "D",
    15: "C",
    16: "A",
    17: "G",
    18: "B",
    19: "H",
    20: "E",
    21: "YES",
    22: "NO",
    23: "NOT GIVEN",
    24: "YES",
    25: "NOT GIVEN",
    26: "NO",
    27: "B",
    28: "C",
    29: "B",
    30: "D",
    31: "D",
    32: "A",
    33: "C",
    34: "F",
    35: "G",
    36: "FALSE",
    37: "NOT GIVEN",
    38: "NOT GIVEN",
    39: "TRUE",
    40: "TRUE",
}

TEST_DATA = {1: {'title': 'The White Horse of Uffington',
     'passage': 'The cutting of huge figures or\n'
                'geoglyphs\n'
                'into the earth of English hillsides has taken place for more than 3,000 years. There are 56 hill '
                'figures scattered around England, with the vast majority on the chalk downlands of the country’s '
                'southern counties. The figures include giants, horses, crosses and regimental badges. Although the '
                'majority of these geoglyphs date within the last 300 years or so, there are one or two that are much '
                'older.\n'
                'The most famous of these figures is perhaps also the most mysterious —\n'
                'the Uffington White Horse\n'
                'in Oxfordshire.\n'
                'The White Horse has recently been re-dated and shown to be even older than its previously assigned '
                'ancient\n'
                'pre-Roman Iron Age\n'
                'date.\n'
                'More controversial is the date of the enigmatic Long Man of Wilmington in Sussex. While many '
                'historians are convinced the figure is prehistoric, others believe that it was the work of an '
                'artistic monk from a nearby priory and was created between the 11th and 15th centuries.\n'
                'The method of cutting these huge figures was simply to remove the overlying grass to reveal the '
                'gleaming white chalk below. However, the grass would soon grow over the geoglyph again unless it was '
                'regularly cleaned or scoured by a fairly large team of people. One reason that the vast majority of '
                'hill figures have disappeared is that when the traditions associated with the figures faded, people '
                'no longer bothered or remembered to clear away the grass to expose the chalk outline. Furthermore, '
                'over hundreds of years the outlines would sometimes change due to people not always cutting in '
                'exactly the same place, thus creating a different shape to the original geoglyph. The fact that any '
                'ancient hill figures survive at all in England today is testament to the strength and continuity of '
                'local customs and beliefs which, in one case at least, must stretch back over millennia.\n'
                'The Uffington White Horse is a unique, stylised representation of a horse consisting of a long, sleek '
                'back, thin disjointed legs, a streaming tail, and a bird-like beaked head. The elegant creature '
                'almost melts into the landscape. The horse is situated 2.5 km from Uffington village on a steep slope '
                'close to the Late Bronze Age (c. 7th century BCE) hillfort of Uffington Castle and below the '
                'Ridgeway, a long-distance Neolithic track.\n'
                'The Uffington Horse is also surrounded by Bronze Age burial mounds. It is not far from the Bronze Age '
                'cemetery of Lambourn Seven Barrows, which consists of more than 30 well-preserved burial mounds. The '
                'carving has been placed in such a way as to make it extremely difficult to see from close quarters, '
                'and like many geoglyphs is best appreciated from the air. Nevertheless, there are certain areas of '
                'the Vale of the White Horse, the valley containing and named after the enigmatic creature, from which '
                'an adequate impression may be gained. Indeed on a clear day the carving can be seen from up to 30 km '
                'away.\n'
                'The earliest evidence of a horse at Uffington is from the 1070s CE when ‘White Horse Hill’ is '
                'mentioned in documents from the nearby Abbey of Abingdon, and the first reference to the horse itself '
                'is soon after, in 1190 CE. However, the carving is believed to date back much further than that. Due '
                'to the similarity of the Uffington White Horse to the stylised depictions of horses on 1st century '
                'BCE coins, it had been thought that the creature must also date to that period.\n'
                'However, in 1995 Optically Stimulated Luminescence (OSL) testing was carried out by the Oxford '
                'Archaeological Unit on soil from two of the lower layers of the horse’s body, and from another cut '
                'near the base. The result was a date for the horse’s construction somewhere between 1400 and 600 BCE '
                '— in other words, it had a Late Bronze Age or Early Iron Age origin.\n'
                'The latter end of this date range would tie the carving of the horse in with occupation of the nearby '
                'Uffington hillfort, indicating that it may represent a tribal emblem marking the land of the '
                'inhabitants of the hillfort. Alternatively, the carving may have been carried out during a Bronze or '
                'Iron Age ritual. Some researchers see the horse as representing the Celtic horse goddess Epona, who '
                'was worshipped as a protector of horses, and for her associations with fertility. However, the cult '
                'of Epona was not imported from Gaul (France) until around the first century CE. This date is at least '
                'six centuries after the Uffington Horse was probably carved. Nevertheless, the horse had great ritual '
                'and economic significance during the Bronze and Iron Ages, as attested by its depictions on jewellery '
                'and other metal objects. It is possible that the carving represents a goddess in native mythology, '
                'such as Rhiannon, described in later Welsh mythology as a beautiful woman dressed in gold and riding '
                'a white horse.\n'
                'The fact that geoglyphs can disappear easily, along with their associated rituals and meaning, '
                'indicates that they were never intended to be anything more than temporary gestures. But this does '
                'not lessen their importance. These giant carvings are a fascinating glimpse into the minds of their '
                'creators and how they viewed the landscape in which they lived.',
     'qrange': (1, 13),
     'sections': [{'label': 'Questions 1–8 • TRUE / FALSE / NOT GIVEN',
                   'type': 'radio',
                   'options': ['TRUE', 'FALSE', 'NOT GIVEN'],
                   'questions': {1: 'Most geoglyphs in England are located in a particular area of the country.',
                                 2: 'There are more geoglyphs in the shape of a horse than any other creature.',
                                 3: 'A recent dating of the Uffington White Horse indicates that people were mistaken '
                                    'about its age.',
                                 4: 'Historians have come to an agreement about the origins of the Long Man of '
                                    'Wilmington.',
                                 5: 'Geoglyphs were created by people placing white chalk on the hillside.',
                                 6: 'Many geoglyphs in England are no longer visible.',
                                 7: 'The shape of some geoglyphs has been altered over time.',
                                 8: 'The fame of the Uffington White Horse is due to its size.'}},
                  {'label': 'Questions 9–13 • Summary Completion (ONE WORD ONLY)',
                   'type': 'entry',
                   'intro': 'Complete the summary below. Choose ONE WORD ONLY from the passage for each answer.',
                   'questions': {9: 'near an ancient road known as the ____',
                                 10: 'first reference to White Horse Hill appears in ____ from the 1070s',
                                 11: 'according to analysis of the surrounding ____, the Horse is Late Bronze Age / '
                                     'Early Iron Age',
                                 12: 'Epona was associated with protection of horses and ____',
                                 13: 'a Welsh goddess called ____'}}]},
 2: {'title': 'I contain multitudes',
     'passage': 'Wendy Moore reviews Ed Yong’s book about microbes\n'
                'Microbes\n'
                ', most of them bacteria, have populated this planet since long before animal life developed and they '
                'will outlive us. Invisible to the naked eye, they are ubiquitous. They inhabit the soil, air, rocks '
                'and water and are present within every form of life, from seaweed and coral to dogs and humans. And, '
                'as Yong explains in his utterly absorbing and hugely important book, we mess with them at our peril.\n'
                'Every species has its own colony of microbes, called a\n'
                '‘microbiome’\n'
                ', and these microbes vary not only between species but also between individuals and within different '
                'parts of each individual. What is amazing is that while the number of human cells in the average '
                'person is about 30 trillion, the number of microbial ones is higher — about 39 trillion. At best, '
                'Yong informs us, we are only 50 per cent human. Indeed, some scientists even suggest we should think '
                'of each species and its microbes as a single unit, dubbed a\n'
                '‘holobiont’\n'
                '.\n'
                'In each human there are microbes that live only in the stomach, the mouth or the armpit and by and '
                'large they do so peacefully. So ‘bad’ microbes are just microbes out of context. Microbes that sit '
                'contentedly in the human gut (where there are more microbes than there are stars in the galaxy) can '
                'become deadly if they find their way into the bloodstream. These communities are constantly changing '
                'too. The right hand shares just one sixth of its microbes with the left hand. And, of course, we are '
                'surrounded by microbes. Every time we eat, we swallow a million microbes in each gram of food; we are '
                'continually swapping microbes with other humans, pets and the world at large.\n'
                'It’s a fascinating topic and Yong, a young British science journalist, is an extraordinarily adept '
                'guide. Writing with lightness and panache, he has a knack of explaining complex science in terms that '
                'are both easy to understand and totally enthralling. Yong is on a mission. Leading us gently by the '
                'hand, he takes us into the world of microbes — a bizarre, alien planet — in a bid to persuade us to '
                'love them as much as he does. By the end, we do.\n'
                'For most of human history we had no idea that microbes existed. The first man to see these '
                'extraordinarily potent creatures was a Dutch lens-maker called Antony van Leeuwenhoek in the 1670s. '
                'Using microscopes of his own design that could magnify up to 270 times, he examined a drop of water '
                'from a nearby lake and found it teeming with tiny creatures he called\n'
                '‘animalcules’\n'
                '. It wasn’t until nearly two hundred years later that the research of French biologist Louis Pasteur '
                'indicated that some microbes caused disease. It was Pasteur’s ‘germ theory’ that gave bacteria the '
                'poor image that endures today.\n'
                'Yong’s book is in many ways a plea for microbial tolerance, pointing out that while fewer than one '
                'hundred species of bacteria bring disease, many thousands more play a vital role in maintaining our '
                'health. The book also acknowledges that our attitude towards bacteria is not a simple one. We tend to '
                'see the dangers posed by bacteria, yet at the same time we are sold yoghurts and drinks that '
                'supposedly nurture ‘friendly’ bacteria. In reality, says Yong, bacteria should not be viewed as '
                'either friends or foes, villains or heroes. Instead we should realise we have a symbiotic '
                'relationship, that can be mutually beneficial or mutually destructive.\n'
                'What then do these millions of organisms do? The answer is pretty much everything. New research is '
                'now unravelling the ways in which bacteria aid digestion, regulate our immune systems, eliminate '
                'toxins, produce vitamins, affect our behaviour and even combat obesity. ‘They actually help us become '
                'who we are,’ says Yong. But we are facing a growing problem. Our obsession with hygiene, our overuse '
                'of antibiotics and our unhealthy, low-fibre diets are disrupting the bacterial balance and may be '
                'responsible for soaring rates of allergies and immune problems, such as inflammatory bowel disease '
                '(IBD).\n'
                'The most recent research actually turns accepted norms upside down. For example, there are studies '
                'indicating that the excessive use of household detergents and antibacterial products actually '
                'destroys the microbes that normally keep the more dangerous germs at bay. Other studies show that '
                'keeping a dog as a pet gives children early exposure to a diverse range of bacteria, which may help '
                'protect them against allergies later.\n'
                'The readers of Yong’s book must be prepared for a decidedly unglamorous world. Among the less '
                'appealing case studies is one about a fungus that is wiping out entire populations of frogs and that '
                'can be halted by a rare microbial bacterium. Another is about squid that carry luminescent bacteria '
                'that protect them against predators. However, if you can overcome your distaste for some of the '
                'investigations, the reasons for Yong’s enthusiasm become clear. The microbial world is a place of '
                'wonder. Already, in an attempt to stop mosquitoes spreading dengue fever — a disease that infects 400 '
                'million people a year — mosquitoes are being loaded with a bacterium to block the disease. In the '
                'future, our ability to manipulate microbes means we could construct buildings with useful microbes '
                'built into their walls to fight off infections. Just imagine a neonatal hospital ward coated in a '
                'specially mixed cocktail of microbes so that babies get the best start in life.',
     'qrange': (14, 26),
     'sections': [{'label': 'Questions 14–16 • Multiple Choice',
                   'type': 'mcq',
                   'questions': {14: {'prompt': 'What point does the writer make about microbes in the first '
                                                'paragraph?',
                                      'options': ['They adapt quickly to their environment.',
                                                  'The risk they pose has been exaggerated.',
                                                  'They are more plentiful in animal life than plant life.',
                                                  'They will continue to exist for longer than the human race.']},
                                 15: {'prompt': 'In the second paragraph, the writer is impressed by the fact that',
                                      'options': ['each species tends to have vastly different microbes.',
                                                  'some parts of the body contain relatively few microbes.',
                                                  'the average individual has more microbial cells than human ones.',
                                                  'scientists have limited understanding of how microbial cells '
                                                  'behave.']},
                                 16: {'prompt': 'What is the writer doing in the fifth paragraph?',
                                      'options': ['explaining how a discovery was made',
                                                  'comparing scientists’ theories about microbes',
                                                  'describing confusion among scientists',
                                                  'giving details of how microbes cause disease']}}},
                  {'label': 'Questions 17–20 • Summary Completion (A–H)',
                   'type': 'summary_drag_drop',
                   'intro': 'Complete the summary using the list of words A–H below. Write the correct letter, A–H, in '
                            'boxes on your answer sheet.',
                   'summary_title': 'We should be more tolerant of microbes',
                   'questions': {17: 'Answer for question 17',
                                 18: 'Answer for question 18',
                                 19: 'Answer for question 19',
                                 20: 'Answer for question 20'},
                   'summary_items': [(17,
                                      'Yong’s book argues that we should be more tolerant of microbes. Many have a '
                                      'beneficial effect, and only a relatively small number lead to',
                                      '.'),
                                     (18,
                                      'And although it is misleading to think of microbes as ‘friendly’, we should '
                                      'also stop thinking of them as the enemy. In fact, we should accept that our '
                                      'relationship with microbes is one based on',
                                      '.'),
                                     (19,
                                      'New research shows that microbes have numerous benefits for humans. Amongst '
                                      'other things, they aid digestion, remove poisons, produce vitamins and may even '
                                      'help reduce obesity. However, there is a growing problem. Our poor',
                                      ', our overuse of antibiotics, and our excessive focus on'),
                                     (20,
                                      '',
                                      'are upsetting the bacterial balance and may be contributing to the huge '
                                      'increase in allergies and immune system problems.')],
                   'word_options': [('A', 'solution'),
                                    ('B', 'partnership'),
                                    ('C', 'destruction'),
                                    ('D', 'exaggeration'),
                                    ('E', 'cleanliness'),
                                    ('F', 'regulations'),
                                    ('G', 'illness'),
                                    ('H', 'nutrition')]},
                  {'label': 'Questions 21–26 • YES / NO / NOT GIVEN',
                   'type': 'radio',
                   'options': ['YES', 'NO', 'NOT GIVEN'],
                   'questions': {21: 'It is possible that using antibacterial products in the home fails to have the '
                                     'desired effect.',
                                 22: 'It is a good idea to ensure that children come into contact with as few bacteria '
                                     'as possible.',
                                 23: 'Yong’s book contains more cause studies than are necessary.',
                                 24: 'The case study about bacteria that prevent squid from being attacked may have '
                                     'limited appeal.',
                                 25: 'Efforts to control dengue fever have been surprisingly successful',
                                 26: 'Microbes that reduce the risk of infection have already been put inside the '
                                     'walls of some hospital wards.'}}]},
 3: {'title': 'How to make wise decisions',
     'passage': 'Across cultures, wisdom has been considered one of the most revered human qualities. Although the '
                'truly wise may seem few and far between, empirical research examining wisdom suggests that it isn’t '
                'an exceptional trait possessed by a small handful of bearded philosophers after all — in fact, the '
                'latest studies suggest that most of us have the ability to make wise decisions, given the right '
                'context.\n'
                '‘It appears that experiential, situational, and cultural factors are even more powerful in shaping '
                'wisdom than previously imagined,’ says Associate Professor Igor Grossmann of the University of '
                'Waterloo in Ontario, Canada. ‘Recent empirical findings from cognitive, developmental, social, and '
                'personality psychology cumulatively suggest that people’s ability to reason wisely varies '
                'dramatically across experiential and situational contexts. Understanding the role of such contextual '
                'factors offers unique insights into understanding wisdom in daily life, as well as how it can be '
                'enhanced and taught.’\n'
                'It seems that it’s not so much that some people simply possess wisdom and others lack it, but that '
                'our ability to reason wisely depends on a variety of external factors. ‘It is impossible to '
                'characterize thought processes attributed to wisdom without considering the role of contextual '
                'factors,’ explains Grossmann. ‘In other words, wisdom is not solely an “inner quality” but rather '
                'unfolds as a function of situations people happen to be in. Some situations are more likely to '
                'promote wisdom than others.’\n'
                'Coming up with a definition of wisdom is challenging, but Grossmann and his colleagues have '
                'identified\n'
                'four key characteristics\n'
                'as part of a framework of wise reasoning. One is intellectual humility or recognition of the limits '
                'of our own knowledge, and another is appreciation of perspectives wider than the issue at hand. '
                'Sensitivity to the possibility of change in social relations is also key, along with compromise or '
                'integration of different attitudes and beliefs.\n'
                'Grossmann and his colleagues have also found that one of the most reliable ways to support wisdom in '
                'our own day-to-day decisions is to look at scenarios from a third-party perspective, as though giving '
                'advice to a friend. Research suggests that when adopting a first-person viewpoint we focus on ‘the '
                'focal features of the environment’ and when we adopt a third-person, ‘observer’ viewpoint we reason '
                'more broadly and focus more on interpersonal and moral ideals such as justice and impartiality. '
                'Looking at problems from this more expansive viewpoint appears to foster cognitive processes related '
                'to wise decisions.\n'
                'What are we to do, then, when confronted with situations like a disagreement with a spouse or '
                'negotiating a contract at work, that require us to take a personal stake? Grossmann argues that even '
                'when we aren’t able to change the situation, we can still evaluate these experiences from different '
                'perspectives.\n'
                'For example, in one experiment that took place during the peak of a recent economic recession, '
                'graduating college seniors were asked to reflect on their job prospects. The students were instructed '
                'to imagine their career either ‘as if you were a distant observer’ or ‘before your own eyes as if you '
                'were right there’. Participants in the group assigned to the ‘distant observer’ role displayed more '
                'wisdom-related reasoning (intellectual humility and recognition of change) than did participants in '
                'the control group.\n'
                'In another study, couples in long-term romantic relationships were instructed to visualize an '
                'unresolved relationship conflict either through the eyes of an outsider or from their own '
                'perspective. Participants then discussed the incident with their partner for 10 minutes, after which '
                'they wrote down their thoughts about it. Couples in the ‘other’s eyes’ condition were significantly '
                'more likely to rely on wise reasoning — recognizing others’ perspectives and searching for a '
                'compromise — compared to the couples in the egocentric condition.\n'
                '‘Ego-decentering\n'
                'promotes greater focus on others and enables a bigger picture, conceptual view of the experience, '
                'affording recognition of intellectual humility and change,’ says Grossmann.\n'
                'We might associate wisdom with intelligence or particular personality traits, but research shows only '
                'a small positive relationship between wise thinking and crystallized intelligence and the personality '
                'traits of openness and agreeableness. ‘It is remarkable how much people can vary in their wisdom from '
                'one situation to the next, and how much stronger such contextual effects are for understanding the '
                'relationship between wise judgment and its social and affective outcomes as compared to the '
                'generalized “traits”,’ Grossmann explains. ‘That is, knowing how wisely a person behaves in a given '
                'situation is more informative for understanding their emotions or likelihood to forgive [or] '
                'retaliate as compared to knowing whether the person may be wise “in general”.',
     'qrange': (27, 40),
     'sections': [{'label': 'Questions 27–30 • Multiple Choice',
                   'type': 'mcq',
                   'questions': {27: {'prompt': 'What point does the writer make in the first paragraph?',
                                      'options': ['Wisdom appears to be unique to the human race.',
                                                  'A basic assumption about wisdom may be wrong.',
                                                  'Concepts of wisdom may depend on the society we belong to.',
                                                  'There is still much to be discovered about the nature of wisdom.']},
                                 28: {'prompt': 'What does Igor Grossmann suggest about the ability to make wise '
                                                'decisions?',
                                      'options': ['It can vary greatly from one person to another.',
                                                  'Earlier research into it was based on unreliable data.',
                                                  'The importance of certain influences on it was underestimated.',
                                                  'Various branches of psychology define it according to their own '
                                                  'criteria.']},
                                 29: {'prompt': 'According to the third paragraph, Grossmann claims that the level of '
                                                'wisdom an individual shows',
                                      'options': ['can be greater than they think it is.',
                                                  'will be different in different circumstances.',
                                                  'may be determined by particular aspects of their personality.',
                                                  'should develop over time as a result of their life experiences.']},
                                 30: {'prompt': 'What is described in the fifth paragraph?',
                                      'options': ['a difficulty encountered when attempting to reason wisely',
                                                  'an example of the type of person who is likely to reason wisely',
                                                  'a controversial view about the benefits of reasoning wisely',
                                                  'a recommended strategy that can help people to reason wisely']}}},
                  {'label': 'Questions 31–35 • Summary Completion (A–J)',
                   'type': 'summary_drag_drop',
                   'intro': 'Complete the summary using the list of words A–J below. Write the correct letter, A–J, in '
                            'boxes on your answer sheet.',
                   'summary_title': 'The characteristics of wise reasoning',
                   'questions': {31: 'Answer for question 31',
                                 32: 'Answer for question 32',
                                 33: 'Answer for question 33',
                                 34: 'Answer for question 34',
                                 35: 'Answer for question 35'},
                   'summary_items': [(31,
                                      'Igor Grossmann and colleagues have established four characteristics which '
                                      'enable us to make wise decisions. It is important to have a certain degree of',
                                      'regarding the extent of our knowledge, and to take into account'),
                                     (32,
                                      '',
                                      'which may not be the same as our own. We should also be able to take a broad'),
                                     (33,
                                      '',
                                      'of any situation. Another key characteristic is being aware of the likelihood '
                                      'of alterations in the way that people relate to each other.'),
                                     (34,
                                      'Grossmann also believes that it is better to regard scenarios with',
                                      '. By avoiding the first-person perspective, we focus more on'),
                                     (35,
                                      '',
                                      'and on other moral ideals, which in turn leads to wiser decision-making.')],
                   'word_options': [('A', 'opinions'),
                                    ('B', 'confidence'),
                                    ('C', 'view'),
                                    ('D', 'modesty'),
                                    ('E', 'problems'),
                                    ('F', 'objectivity'),
                                    ('G', 'fairness'),
                                    ('H', 'experiences'),
                                    ('I', 'range'),
                                    ('J', 'reasons')]},
                  {'label': 'Questions 36–40 • TRUE / FALSE / NOT GIVEN',
                   'type': 'radio',
                   'options': ['TRUE', 'FALSE', 'NOT GIVEN'],
                   'questions': {36: 'Students participating in the job prospects experiment could choose one of two '
                                     'perspectives to take.',
                                 37: 'Participants in the couples experiment were aware that they were taking part in '
                                     'a study about wise reasoning.',
                                 38: 'In the couples experiments, the length of the couples’ relationships had an '
                                     'impact on the results.',
                                 39: 'In both experiments, the participants who looked at the situation from a more '
                                     'detached viewpoint tended to make wiser decisions.',
                                 40: 'Grossmann believes that a person’s wisdom is determined by their intelligence to '
                                     'only a very limited extent.'}}]}}

class IELTSReadingApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("IELTS Reading – Mock Test 16 Test 2")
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
        tk.Label(bar, text="Mock Test 16 Test 2", bg=BAR_BG, fg="#555", font=("Segoe UI", 10)).pack(side="left", padx=4)

        self.timer_lbl = tk.Label(bar, text="60:00", bg=BAR_BG, font=("Segoe UI", 12, "bold"))
        self.timer_lbl.pack(side="right", padx=14)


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
        tk.Button(top_row, text="✕", bd=0, bg=NOTE_YELLOW, command=self._hide_note_panel).pack(side="right", padx=6, pady=4)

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

        tk.Button(
            bar, text="Submit", command=self._submit, bg="#138a36", fg="white",
            activebackground="#0f6f2b", activeforeground="white", relief="flat",
            font=("Segoe UI", 10, "bold"), padx=22, pady=7,
        ).pack(side="right", padx=(10, 12), pady=8)
        ttk.Button(bar, text="▶", width=3, command=self._next).pack(side="right", padx=(0, 4), pady=6)
        ttk.Button(bar, text="◀", width=3, command=self._prev).pack(side="right", padx=(2, 6), pady=6)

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
        self._set_text(self.passage, data["passage"])
        self._prepare_heading_drop_zones_for_part(part)

        nums = self._part_question_numbers(part)
        self.q_header.config(text=f"Questions {nums[0]}–{nums[-1]}")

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
            if section.get("intro") and stype not in ("entry", "choose_two", "heading_drag_drop", "summary_drag_drop"):
                tk.Label(
                    self.inner,
                    text=section["intro"],
                    bg=PANEL_BG,
                    wraplength=560,
                    justify="left",
                    font=("Segoe UI", 10),
                ).pack(anchor="w", padx=32, pady=(0, 6))
            if stype == "entry":
                qnums = sorted(section["questions"].keys())
                if qnums and qnums[0] == 9:
                    self._q_block_uffington_summary(section)
                else:
                    if section.get("intro"):
                        tk.Label(
                            self.inner,
                            text=section["intro"],
                            bg=PANEL_BG,
                            wraplength=560,
                            justify="left",
                            font=("Segoe UI", 10),
                        ).pack(anchor="w", padx=32, pady=(0, 6))
                    for q, prompt in section["questions"].items():
                        self._q_block_entry(q, prompt)
            elif stype == "radio":
                for q, prompt in section["questions"].items():
                    self._q_block_radio(q, prompt, section["options"])
            elif stype == "combo":
                for q, prompt in section["questions"].items():
                    self._q_block_combo(q, prompt, section["choices"])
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
        btn = ttk.Button(row, text="🚩 Unflag" if self.flags[self.part][qnum] else "🚩 Flag")
        btn.pack(side="right", anchor="n")

        def _toggle():
            self.flags[self.part][qnum] = not self.flags[self.part][qnum]
            btn.config(text="🚩 Unflag" if self.flags[self.part][qnum] else "🚩 Flag")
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

    def _inline_gap_text(self, pieces, padx=32, pady=(2, 6), height=None):
        """Render text with embedded answer boxes, like the Engnovate fill-in-gap layout."""
        plain_len = sum(len(piece) for piece in pieces if isinstance(piece, str))
        gap_count = sum(1 for piece in pieces if isinstance(piece, int))
        if height is None:
            height = max(2, min(7, (plain_len // 62) + 1 + gap_count // 2))

        widget = tk.Text(
            self.inner,
            height=height,
            wrap="word",
            bg=PANEL_BG,
            bd=0,
            highlightthickness=0,
            padx=0,
            pady=0,
            font=("Segoe UI", 11),
        )
        widget.pack(fill="x", padx=padx, pady=pady)

        for piece in pieces:
            if isinstance(piece, int):
                widget.window_create("end", window=self._make_inline_gap_widget(piece))
            else:
                widget.insert("end", piece)

        widget.config(state="disabled")
        return widget

    def _q_block_entry(self, q, text):
        # Generic fallback for completion questions: keep the answer box inside the sentence.
        if "____" in text:
            before, after = text.split("____", 1)
            self._inline_gap_text([before, q, after], padx=32, pady=(3, 7))
        else:
            self._inline_gap_text([text + " ", q], padx=32, pady=(3, 7))

    def _q_block_uffington_summary(self, section):
        tk.Label(
            self.inner,
            text="Complete the summary below. Choose ONE WORD ONLY from the passage for each answer.",
            bg=PANEL_BG,
            wraplength=560,
            justify="left",
            font=("Segoe UI", 10),
        ).pack(anchor="w", padx=32, pady=(0, 8))

        tk.Label(
            self.inner,
            text="The Uffington White Horse",
            bg=PANEL_BG,
            font=("Segoe UI", 11, "bold"),
            wraplength=560,
            justify="left",
        ).pack(anchor="w", padx=32, pady=(2, 8))

        self._inline_gap_text([
            "The location of the Uffington White Horse: ",
            "near an ancient road known as the ", 9, "."
        ], padx=32, height=3)

        self._inline_gap_text([
            "Dating the Uffington White Horse: ",
            "first reference to White Horse Hill appears in ", 10,
            " from the 1070s; according to analysis of the surrounding ", 11,
            ", the Horse is Late Bronze Age / Early Iron Age."
        ], padx=32, height=6)

        self._inline_gap_text([
            "Possible meaning of the Uffington White Horse: ",
            "Epona was associated with protection of horses and ", 12,
            "; a Welsh goddess called ", 13, " may be represented."
        ], padx=32, height=5)


    def _q_block_radio(self, q, text, options):
        self._q_header_row(q, text)
        box = tk.Frame(self.inner, bg=PANEL_BG)
        box.pack(fill="x", padx=44, pady=(0, 5))
        var = tk.StringVar(master=self, value=self.answers[self.part].get(q, ""))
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
        var = tk.StringVar(master=self, value=self.answers[self.part].get(q, ""))
        cb = ttk.Combobox(box, values=choices, textvariable=var, width=width, state="readonly")
        cb.pack(anchor="w")
        cb.bind("<<ComboboxSelected>>", lambda e, qq=q, v=var: self._save_ans(qq, v.get()))
        cb.bind("<FocusIn>", lambda e, qq=q: self._go(qq, scroll=False))

    # ---------------- Summary drag/drop ----------------

    def _q_block_summary_drag_drop(self, section):
        self.summary_drop_widgets = {}
        self.summary_option_widgets = {}
        self.summary_options_by_value = {value: text for value, text in section.get("word_options", [])}
        self.summary_drag_value = None

        outer = tk.Frame(self.inner, bg=PANEL_BG)
        outer.pack(fill="x", padx=12, pady=(4, 12))

        tk.Label(
            outer,
            text=section.get("intro", ""),
            bg=PANEL_BG,
            wraplength=560,
            justify="left",
            font=("Segoe UI", 11, "italic"),
        ).pack(anchor="w", pady=(0, 10))

        title = section.get("summary_title", "")
        if title:
            tk.Label(
                outer,
                text=title,
                bg=PANEL_BG,
                font=("Segoe UI", 11, "bold"),
            ).pack(anchor="w", pady=(0, 8))

        summary_box = tk.Frame(outer, bg="#ffffff", bd=1, relief="solid")
        summary_box.pack(fill="x", pady=(0, 10))

        for qnum, before, after in section.get("summary_items", []):
            item = tk.Frame(summary_box, bg="#ffffff")
            item.pack(fill="x", padx=10, pady=6)

            before_lbl = tk.Label(
                item,
                text=before.strip() + " ",
                bg="#ffffff",
                wraplength=430,
                justify="left",
                anchor="w",
                font=("Segoe UI", 10),
            )
            before_lbl.pack(anchor="w", fill="x")

            mid = tk.Frame(item, bg="#ffffff")
            mid.pack(anchor="w", fill="x", pady=(3, 0))

            zone = self._make_summary_drop_zone(qnum, mid)
            zone.pack(side="left", padx=(0, 8))

            after_lbl = tk.Label(
                mid,
                text=after.strip(),
                bg="#ffffff",
                wraplength=390,
                justify="left",
                anchor="w",
                font=("Segoe UI", 10),
            )
            after_lbl.pack(side="left", fill="x", expand=True)

        help_lbl = tk.Label(
            outer,
            text="Drag an option into each blank. You can also click an option, then click a blank.",
            bg=PANEL_BG,
            fg="#555555",
            wraplength=560,
            justify="left",
            font=("Segoe UI", 10, "italic"),
        )
        help_lbl.pack(anchor="w", pady=(0, 6))

        options_box = tk.Frame(outer, bg="#ffffff", bd=1, relief="solid")
        options_box.pack(fill="x")

        for value, label_text in section.get("word_options", []):
            row = tk.Frame(options_box, bg="#ffffff", bd=1, relief="groove", cursor="hand2")
            row.pack(fill="x", padx=8, pady=4)

            letter_lbl = tk.Label(row, text=f"{value}.", bg="#ffffff", width=4, font=("Segoe UI", 10, "bold"))
            letter_lbl.pack(side="left", padx=(8, 6), pady=8)

            text_lbl = tk.Label(
                row,
                text=label_text,
                bg="#ffffff",
                anchor="w",
                justify="left",
                font=("Segoe UI", 10, "bold"),
            )
            text_lbl.pack(side="left", fill="x", expand=True, padx=(0, 8), pady=8)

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
        frame = tk.Frame(
            parent,
            bg="#ffffff",
            bd=1,
            relief="groove",
            highlightbackground="#777777",
            highlightthickness=1,
            cursor="hand2",
        )
        frame.configure(width=210, height=38)
        frame.pack_propagate(False)

        q_lbl = tk.Label(
            frame,
            text=str(qnum),
            bg="#ffffff",
            bd=1,
            relief="solid",
            width=3,
            font=("Segoe UI", 10, "bold"),
        )
        q_lbl.pack(side="left", padx=(8, 6), pady=6)

        answer_lbl = tk.Label(
            frame,
            text="Drop answer here",
            bg="#ffffff",
            fg="#666666",
            font=("Segoe UI", 10, "italic"),
            anchor="w",
        )
        answer_lbl.pack(side="left", fill="x", expand=True, padx=(0, 6))

        clear_btn = ttk.Button(frame, text="×", width=3, command=lambda qq=qnum: self._clear_summary_answer(qq))
        clear_btn.pack(side="right", padx=(0, 6), pady=5)

        for widget in (frame, q_lbl, answer_lbl):
            widget.bind("<Button-1>", lambda e, qq=qnum: self._drop_selected_summary_on_zone(qq))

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
            if self.answers[self.part].get(q) == value and q in self.summary_drop_widgets:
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
        for q, value in self.answers[self.part].items():
            if q in self.summary_drop_widgets and value in self.summary_options_by_value:
                used_by_value[value] = q

        for q, info in self.summary_drop_widgets.items():
            value = self.answers[self.part].get(q, "")
            if value:
                word_text = self.summary_options_by_value.get(value, value)
                info["answer_lbl"].config(
                    text=f"{value}. {word_text}",
                    fg="#111111",
                    font=("Segoe UI", 10, "bold"),
                )
                info["frame"].config(bg="#f8fafc", highlightbackground=ACTIVE_BLUE)
                info["q_lbl"].config(bg="#eff6ff")
                info["answer_lbl"].config(bg="#f8fafc")
                info["clear_btn"].state(["!disabled"])
            else:
                info["answer_lbl"].config(
                    text="Drop answer here",
                    fg="#666666",
                    font=("Segoe UI", 10, "italic"),
                    bg="#ffffff",
                )
                info["frame"].config(bg="#ffffff", highlightbackground="#777777")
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
            var = tk.BooleanVar(master=self, value=letter in saved_letters)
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
        var = tk.StringVar(master=self, value=self.answers[self.part].get(q, ""))
        letters = ["A", "B", "C", "D"]
        for letter, opt in zip(letters, options):
            ttk.Radiobutton(
                box,
                text=f"{letter}. {opt}",
                value=letter,
                variable=var,
                command=lambda v=var, qq=q: self._save_ans(qq, v.get()),
            ).pack(anchor="w", pady=1)

    def _set_text(self, widget, text):
        widget.config(state="normal")
        widget.delete("1.0", "end")
        widget.tag_configure("passage_paragraph", spacing1=5, spacing3=14)
        widget.tag_configure(
            "passage_section",
            font=("Segoe UI", 11, "bold"),
            spacing1=10,
            spacing3=5,
        )
        for raw_paragraph in str(text).splitlines():
            paragraph = raw_paragraph.strip()
            if not paragraph:
                continue
            tag = "passage_section" if len(paragraph) <= 3 and paragraph.isalpha() else "passage_paragraph"
            widget.insert("end", paragraph + "\n", tag)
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
        self.note_title_lbl.config(text=f"Notes – “{preview}”")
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
        self.note_title_lbl.config(text=f"Notes – “{preview}”")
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
            flag_mark = "🚩" if flagged else ""
            if q == self.current_q:
                b.config(bg=ACTIVE_BLUE, fg="white", text=f"{q}{flag_mark}")
            elif ans:
                b.config(bg=ANSWERED_WHITE, fg="black", text=f"{q}{flag_mark}")
            else:
                b.config(bg=EMPTY_BLACK, fg="white", text=f"{q}{flag_mark}")

    def _scroll_to_question(self, q):
        try:
            self.inner.update_idletasks()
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
        text = str(value).strip().lower()
        text = text.replace("â€™", "'")
        text = re.sub(r"\s+", " ", text)
        return text

    def _answer_matches(self, user_answer, correct_answer):
        user = self._normalise_answer(user_answer)
        if isinstance(correct_answer, (list, tuple, set)):
            return any(user == self._normalise_answer(option) for option in correct_answer)
        return user == self._normalise_answer(correct_answer)

    def _correct_text(self, correct_answer):
        if isinstance(correct_answer, (list, tuple, set)):
            return " / ".join(str(item) for item in correct_answer)
        return str(correct_answer)

    def _all_answers_flat(self):
        flat = {}
        for part_answers in self.answers.values():
            flat.update(part_answers)
        return flat

    def _score_answers(self):
        flat = self._all_answers_flat()
        correct = 0
        checked = 0
        details = []

        for q, correct_answer in ANSWER_KEY.items():
            user_ans = flat.get(q, "")
            if str(user_ans).strip():
                checked += 1
                if self._answer_matches(user_ans, correct_answer):
                    correct += 1
                else:
                    details.append(f"{q}. Your answer: {user_ans} | Correct: {self._correct_text(correct_answer)}")
            else:
                details.append(f"{q}. Your answer: - | Correct: {self._correct_text(correct_answer)}")

        details.sort(key=lambda item: int(item.split(".", 1)[0]))
        return correct, checked, details

    def _submit(self):
        self._store_open_notes_if_any()
        total_ans = sum(1 for part_answers in self.answers.values() for v in part_answers.values() if str(v).strip())
        flagged = []
        for part in sorted(self.flags):
            flagged.extend([f"P{part}-{q}" for q, f in self.flags[part].items() if f])

        msg = f"Submission received.\n\nAnswered: {total_ans}/40"
        if ANSWER_KEY:
            correct, checked, details = self._score_answers()
            msg += f"\nCorrect: {correct}/{len(ANSWER_KEY)}"
            if checked < len(ANSWER_KEY):
                msg += f"\nChecked answered questions: {checked}"
            if details:
                msg += "\n\nReview:\n" + "\n".join(details[:18])
                if len(details) > 18:
                    msg += f"\n...and {len(details) - 18} more."
        else:
            msg += "\n\nNo answer key is embedded, so this app only counts answered questions."

        if flagged:
            msg += f"\nFlagged: {', '.join(flagged)}"
        return None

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
