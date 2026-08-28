import re
import tkinter as tk
from tkinter import ttk, messagebox

# ------------------------------------------------------------
# IELTS Reading Simulation – Mock Test 16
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
#   • Matching-headings drag/drop blocks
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

# Answer key added from the user's Cambridge IELTS 16 Reading Test 1 answer-key screenshot.
# Values are compared case-insensitively.
ANSWER_KEY = {
    1: "FALSE",
    2: "FALSE",
    3: "NOT GIVEN",
    4: "TRUE",
    5: "TRUE",
    6: "FALSE",
    7: "TRUE",
    8: "violent",
    9: "tool",
    10: "meat",
    11: "photographer",
    12: "game",
    13: "frustration",
    14: "iv",
    15: "vii",
    16: "ii",
    17: "v",
    18: "i",
    19: "viii",
    20: "vi",
    21: "city",
    22: "priests",
    23: "trench",
    24: "location",
    25: "B",
    26: "D",
    27: "B",
    28: "D",
    29: "C",
    30: "D",
    31: "G",
    32: "E",
    33: "C",
    34: "F",
    35: "B",
    36: "A",
    37: "C",
    38: "A",
    39: "B",
    40: "C",
}

# Choose-TWO answer groups where the two answers may be entered in either order.
ANSWER_GROUPS = {
    (25, 26): {"B", "D"},
}

TEST_DATA = {1: {'title': 'Why we need to protect polar bears',
     'passage': 'Polar bears are being increasingly threatened by the effects of climate change, but their '
                'disappearance could have far-reaching consequences. They are uniquely adapted to the '
                'extreme conditions of the Arctic Circle, where temperatures can reach —40°C. One reason for '
                'this is that they have up to 11 centimetres of fat underneath their skin. Humans with '
                'comparative levels of adipose tissue would be considered obese and would be likely to '
                'suffer from diabetes and heart disease. Yet the polar bear experiences no such '
                'consequences.\n'
                'A 2014 study by Shi Ping Liu and colleagues sheds light on this mystery. They compared the '
                'genetic structure of polar bears with that of their closest relatives from a warmer '
                'climate, the brown bears. This allowed them to determine the genes that have allowed polar '
                'bears to survive in one of the toughest environments on Earth. Liu and his colleagues found '
                'the polar bears had a gene known as APoB, which reduces levels of low-density lipoproteins '
                "(LDLs) - a form of 'bad' cholesterol. In humans, mutations of this gene are associated with "
                'increased risk of heart disease. Polar bears may therefore be an important study model to '
                'understand heart disease in humans.\n'
                'The genome of the polar bear may also provide the solution for another condition, one that '
                'particularly affects our older generation: osteoporosis. This is a disease where bones show '
                'reduced density, usually caused by insufficient exercise, reduced calcium intake or food '
                'starvation. Bone tissue is constantly being remodelled, meaning that bone is added or '
                'removed, depending on nutrient availability and the stress that the bone is under. Female '
                'polar bears, however, undergo extreme conditions during every pregnancy. Once autumn comes '
                'around, these females will dig maternity dens in the snow and will remain there throughout '
                'the winter, both before and after the birth of their cubs. This process results in about '
                'six months of fasting, where the female bears have to keep themselves and their cubs alive, '
                'depleting their own calcium and calorie reserves. Despite this, their bones remain strong '
                'and dense.\n'
                'Physiologists Alanda Lennox and Allen Goodship found an explanation for this paradox in '
                '2008. They discovered that pregnant bears were able to increase the density of their bones '
                'before they started to build their dens. In addition, six months later, when they finally '
                'emerged from the den with their cubs, there was no evidence of significant loss of bone '
                'density. Hibernating brown bears do not have this capacity and must therefore resort to '
                'major bone reformation in the following spring. If the mechanism of bone remodelling in '
                'polar bears can be understood, many bedridden humans, and even astronauts, could '
                'potentially benefit.\n'
                'The medical benefits of the polar bear for humanity certainly have their importance in our '
                'conservation efforts, but these should not be the only factors taken into consideration. We '
                'tend to want to protect animals we think are intelligent and possess emotions, such as '
                'elephants and primates. Bears, on the other hand, seem to be perceived as stupid and in '
                'many cases violent. And yet anecdotal evidence from the field challenges those assumptions, '
                'suggesting for example that polar bears have good problem-solving abilities. A male bear '
                'called GoGo in Tennoji Zoo, Osaka, has even been observed making use of a tool to '
                'manipulate his environment. The bear used a tree branch on multiple occasions to dislodge a '
                'piece of meat hung out of his reach. Problem-solving ability has also been witnessed in '
                'wild polar bears, although not as obviously as with GoGo. A calculated move by a male bear '
                'involved running and jumping onto barrels in an attempt to get to a photographer standing '
                'on a platform four metres high.\n'
                'In other studies, such as one by Alison Annes in 2008, polar bears showed deliberate and '
                'focussed manipulation. For example, Annes observed bears putting objects in piles and then '
                'knocking them over in what appeared to be a game. The study demonstrates that bears are '
                'capable of agile and thought-out behaviours. These examples suggest bears have greater '
                'creativity and problem-solving abilities than previously thought.\n'
                'As for emotions while the evidence is once again anecdotal, many bears have been seen to '
                'hit out at ice and snow — seemingly out of frustration — when they have just missed out on '
                'a kill. Moreover, polar bears can form unusual relationships with other species, including '
                'playing with the dogs used to pull sleds in the Arctic. Remarkably, one hand-raised polar '
                'bear called Agee has formed a close relationship with her owner Mark Dumas to the point '
                'where they even swim together. This is even more astonishing since polar bears are known to '
                'actively hunt humans in the wild.\n'
                'If climate change were to lead to their extinction, this would mean not only the loss of '
                'potential breakthroughs in human medicine, but more importantly, the disappearance of an '
                'intelligent, majestic animal.',
     'qrange': (1, 13),
     'sections': [{'label': 'Questions 1–7 • TRUE / FALSE / NOT GIVEN',
                   'type': 'radio',
                   'options': ['TRUE', 'FALSE', 'NOT GIVEN'],
                   'intro': 'Do the following statements agree with the information given in the Reading '
                            'Passage?',
                   'questions': {1: 'Polar bears suffer from various health problems due to the build-up of '
                                    'fat under their skin.',
                                 2: 'The study done by Liu and his colleagues compared different groups of '
                                    'polar bears.',
                                 3: 'Liu and colleagues were the first researchers to compare polar bears '
                                    'and brown bears genetically.',
                                 4: 'Polar bears are able to control their levels of bad cholesterol by '
                                    'genetic means.',
                                 5: 'Female polar bears are able to survive for about six months without '
                                    'food.',
                                 6: 'It was found that the bones of female polar bears were very weak when '
                                    'they came out of their dens in spring.',
                                 7: 'The polar bear’s mechanism for increasing bone density could also be '
                                    'used by people one day.'}},
                  {'label': 'Questions 8–13 • Table Completion (ONE WORD ONLY)',
                   'type': 'entry',
                   'intro': 'Reasons why polar bears should be protected',
                   'questions': {8: 'People think of bears as unintelligent and ____.',
                                 9: 'In Tennoji Zoo, a bear has been seen using a branch as a ____.',
                                 10: 'This allowed him to knock down some ____.',
                                 11: 'A wild polar bear worked out a method of reaching a platform where a '
                                     '____ was located.',
                                 12: 'Polar bears have displayed behaviour such as conscious manipulation of '
                                     'objects and activity similar to a ____.',
                                 13: 'They may make movements suggesting ____ if disappointed when '
                                     'hunting.'}}]},
 2: {'title': 'The Step Pyramid of Djoser',
     'passage': 'A\n'
                'The pyramids are the most famous monuments of ancient Egypt and still hold enormous '
                'interest for people in the present day. These grand, impressive tributes to the memory of '
                'the Egyptian kings have become linked with the country even though other cultures, such as '
                'the Chinese and Mayan, also built pyramids. The evolution of the pyramid form has been '
                'written and argued about for centuries. However, there is no question that, as far as Egypt '
                'is concerned, it began with one monument to one king designed by one brilliant architect: '
                'the Step Pyramid of Djoser at Saqqara.\n'
                'B\n'
                'Djoser was the first king of the Third Dynasty of Egypt and the first to build in stone. '
                'Prior to Djoser’s reign, tombs were rectangular monuments made of dried clay brick, which '
                'covered underground passages where the deceased person was buried. For reasons which remain '
                'unclear, Djoser’s main official, whose name was Imhotep, conceived of building a taller, '
                'more impressive tomb for his king by stacking stone slabs on top of one another, '
                'progressively making them smaller, to form the shape now known as the Step Pyramid. Djoser '
                'is thought to have reigned for 19 years, but some historians and scholars attribute a much '
                'longer time for his rule, owing to the number and size of the monuments he built.\n'
                'C\n'
                'The Step Pyramid has been thoroughly examined and investigated over the last century, and '
                'it is now known that the building process went through many different stages. Historian '
                'Marc Van de Mieroop comments on this, writing ‘Much experimentation was involved, which is '
                'especially clear in the construction of the pyramid in the center of the complex. It had '
                'several plans … before it became the first Step Pyramid in history, piling six levels on '
                'top of one another … The weight of the enormous mass was a challenge for the builders, who '
                'placed the stones at an inward incline in order to prevent the monument breaking up.’\n'
                'D\n'
                'When finally completed, the Step Pyramid rose 62 meters high and was the tallest structure '
                'of its time. The complex in which it was built was the size of a city in ancient Egypt and '
                'included a temple, courtyards, shrines, and living quarters for the priests. It covered a '
                'region of 16 hectares and was surrounded by a wall 10.5 meters high. The wall had 13 false '
                'doors cut into it with only one true entrance cut into the south-east corner; the entire '
                'wall was then ringed by a trench 750 meters long and 40 meters wide. The false doors and '
                'the trench were incorporated into the complex to discourage unwanted visitors. If someone '
                'wished to enter, he or she would have needed to know in advance how to find the location of '
                'the true opening in the wall. Djoser was so proud of his accomplishment that he broke the '
                'tradition of having only his own name on the monument and had Imhotep’s name carved on it '
                'as well.\n'
                'E\n'
                'The burial chamber of the tomb, where the king’s body was laid to rest, was dug beneath the '
                'base of the pyramid, surrounded by a vast maze of long tunnels that had rooms off them to '
                'discourage robbers. One of the most mysterious discoveries found inside the pyramid was a '
                'large number of stone vessels. Over 40,000 of these vessels, of various forms and shapes, '
                'were discovered in storerooms of the pyramid’s underground passages. They are inscribed '
                'with the names of rulers from the First and Second Dynasties of Egypt and made from '
                'different kinds of stone. There is no agreement among scholars and archaeologists on why '
                'the vessels were placed in the tomb of Djoser or what they were supposed to represent. The '
                'archaeologist Jean-Philippe Lauer, who excavated most of the pyramid and complex, believes '
                'they were originally stored and then given a ‘proper burial’ by Djoser in his pyramid to '
                'honor his predecessors. There are other historians, however, who claim the vessels were '
                'dumped into the shafts as yet another attempt to prevent grave robbers from getting to the '
                'king’s burial chamber.\n'
                'F\n'
                'Unfortunately, all of the precautions and intricate design of the underground network did '
                'not prevent ancient robbers from finding a way in. Djoser’s grave goods, and even his body, '
                'were stolen at some point in the past and all archaeologists found were a small number of '
                'his valuables overlooked by the thieves. There was enough left throughout the pyramid and '
                'its complex, however, to astonish and amaze the archaeologists who excavated it.\n'
                'G\n'
                'Egyptologist Miroslav Verner writes, ‘Few monuments hold a place in human history as '
                'significant as that of the Step Pyramid in Saqqara … It can be said without exaggeration '
                'that this pyramid complex constitutes a milestone in the evolution of monumental stone '
                'architecture in Egypt and in the world as a whole.’ The Step Pyramid was a revolutionary '
                'advance in architecture and became the archetype which all the other great pyramid builders '
                'of Egypt would follow.',
     'qrange': (14, 26),
     'sections': [{'label': 'Questions 14–20 • Matching Headings',
                   'type': 'heading_drag_drop',
                   'intro': 'The Reading Passage has seven paragraphs, A–G.\n\n'
                            'Choose the correct heading for each paragraph from the list of headings below.\n\n'
                            'Write the correct number, i–ix, in boxes on your answer sheet.',
                   'heading_options': [
                       ('i', 'The areas and artefacts within the pyramid itself'),
                       ('ii', 'A difficult task for those involved'),
                       ('iii', 'A king who saved his people'),
                       ('iv', 'A single certainty among other less definite facts'),
                       ('v', 'An overview of the external buildings and areas'),
                       ('vi', 'A pyramid design that others copied'),
                       ('vii', 'An idea for changing the design of burial structures'),
                       ('viii', 'An incredible experience despite the few remains'),
                       ('ix', 'The answers to some unexpected questions'),
                   ],
                   'questions': {14: 'Paragraph A',
                                 15: 'Paragraph B',
                                 16: 'Paragraph C',
                                 17: 'Paragraph D',
                                 18: 'Paragraph E',
                                 19: 'Paragraph F',
                                 20: 'Paragraph G'}},
                  {'label': 'Questions 21–24 • Notes Completion (ONE WORD ONLY)',
                   'type': 'entry',
                   'intro': 'The Step Pyramid of Djoser',
                   'questions': {21: 'The complex that includes the Step Pyramid and its surroundings is '
                                     'considered to be as big as an Egyptian ____ of the past.',
                                 22: 'The area outside the pyramid included accommodation that was occupied '
                                     'by ____, along with many other buildings and features.',
                                 23: 'In addition, a long ____ encircled the wall.',
                                 24: 'Visitors could not enter unless they knew the ____ of the real '
                                     'entrance.'}},
                  {'label': 'Questions 25–26 • Choose TWO letters A–E',
                   'type': 'choose_two',
                   'choices': ['A', 'B', 'C', 'D', 'E'],
                   'intro': 'Which TWO of the following points does the writer make about King Djoser?\n'
                            'A Initially he had to be persuaded to build in stone rather than clay.\n'
                            'B There is disagreement concerning the length of his reign.\n'
                            'C He failed to appreciate Imhotep’s part in the design of the Step Pyramid.\n'
                            'D A few of his possessions were still in his tomb when archaeologists found '
                            'it.\n'
                            'E He criticised the design and construction of other pyramids in Egypt.',
                   'questions': {25: 'First letter', 26: 'Second letter'}}]},
 3: {'title': 'The future of work',
     'passage': 'According to a leading business consultancy, 3—14% of the global workforce will need to '
                'switch to a different occupation within the next 10—15 years, and all workers will need to '
                'adapt as their occupations evolve alongside increasingly capable machines. Automation — or '
                '‘embodied artificial intelligence (AI) — is one aspect of the disruptive effects of '
                'technology on the labour market. ‘Disembodied AI’, like the algorithms running in our '
                'smartphones, is another.\n'
                'Dr Stella Pachidi from Cambridge Judge Business School believes that some of the most '
                'fundamental changes are happening as a result of the ‘algorithmication’ of jobs that are '
                'dependent on data rather than on production — the so-called knowledge economy. Algorithms '
                'are capable of learning from data to undertake tasks that previously needed human '
                'judgement, such as reading legal contracts, analysing medical scans and gathering market '
                'intelligence.\n'
                '‘In many cases, they can outperform humans,’ says Pachidi. ‘Organisations are attracted to '
                'using algorithms because they want to make choices based on what they consider is “perfect '
                'information”, as well as to reduce costs and enhance productivity.’\n'
                '‘But these enhancements are not without consequences,’ says Pachidi. ‘If routine cognitive '
                'tasks are taken over by AI, how do professions develop their future experts?’ she asks. '
                '‘One way of learning about a job is “legitimate peripheral participation”— a novice stands '
                'next to experts and learns by observation. If this isn’t happening, then you need to find '
                'new ways to learn.’\n'
                'Another issue is the extent to which the technology influences or even controls the '
                'workforce. For over two years, Pachidi monitored a telecommunications company. ‘The way '
                'telecoms salespeople work is through personal and frequent contact with clients, using the '
                'benefit of experience to assess a situation and reach a decision. However, the company had '
                'started using a[n] … algorithm that defined when account managers should contact certain '
                'customers about which kinds of campaigns and what to offer them.’\n'
                'The algorithm — usually built by external designers — often becomes the keeper of '
                'knowledge, she explains. In cases like this, Pachidi believes, a short-sighted view begins '
                'to creep into working practices whereby workers learn through the ‘algorithm’s eyes’ and '
                'become dependent on its instructions. Alternative explorations — where experimentation and '
                'human instinct lead to progress and new ideas — are effectively discouraged.\n'
                'Pachidi and colleagues even observed people developing strategies to make the algorithm '
                'work to their own advantage. ‘We are seeing cases where workers feed the algorithm with '
                'false data to reach their targets,’ she reports.\n'
                'It’s scenarios like these that many researchers are working to avoid. Their objective is to '
                'make AI technologies more trustworthy and transparent, so that organisations and '
                'individuals understand how AI decisions are made. In the meantime, says Pachidi, ‘We need '
                'to make sure we fully understand the dilemmas that this new world raises regarding '
                'expertise, occupational boundaries and control.’\n'
                'Economist Professor Hamish Low believes that the future of work will involve major '
                'transitions across the whole life course for everyone: ‘The traditional trajectory of '
                'full-time education followed by full-time work followed by a pensioned retirement is a '
                'thing of the past,’ says Low. Instead, he envisages a multistage employment life: one where '
                'retraining happens across the life course, and where multiple jobs and no job happen by '
                'choice at different stages.\n'
                'On the subject of job losses, Low believes the predictions are founded on a fallacy: ‘It '
                'assumes that the number of jobs is fixed. If in 30 years, half of 100 jobs are being '
                'carried out by robots, that doesn’t mean we are left with just 50 jobs for humans. The '
                'number of jobs will increase: we would expect there to be 150 jobs.’\n'
                'Dr Ewan McGaughey, at Cambridge’s Centre for Business Research and King’s College London, '
                'agrees that ‘apocalyptic’ views about the future of work are misguided. ‘It’s the laws that '
                'restrict the supply of capital to the job market, not the advent of new technologies that '
                'causes unemployment.’\n'
                'His recently published research answers the question of whether automation, AI and robotics '
                'will mean a ‘jobless future’ by looking at the causes of unemployment. ‘History is clear '
                'that change can mean redundancies. But social policies can tackle this through retraining '
                'and redeployment.’\n'
                'He adds: ‘If there is going to be change to jobs as a result of AI and robotics then I’d '
                'like to see governments seizing the opportunity to improve policy to enforce good job '
                'security. We can “reprogramme” the law to prepare for a fairer future of work and leisure.’ '
                'McGaughey’s findings are a call to arms to leaders of organisations, governments and banks '
                'to pre-empt the coming changes with bold new policies that guarantee full employment, fair '
                'incomes and a thriving economic democracy.\n'
                '‘The promises of these new technologies are astounding. They deliver humankind the capacity '
                "to live in a way that nobody could have once imagined,’ he adds. 'Just as the industrial "
                'revolution brought people past subsistence agriculture, and the corporate revolution '
                'enabled mass production, a third revolution has been pronounced. But it will not only be '
                "one of technology. The next revolution will be social.'",
     'qrange': (27, 40),
     'sections': [{'label': 'Questions 27–30 • Multiple Choice',
                   'type': 'mcq',
                   'questions': {27: {'prompt': 'The first paragraph tells us about',
                                      'options': ['the kinds of jobs that will be most affected by the '
                                                  'growth of AI.',
                                                  'the extent to which AI will alter the nature of the work '
                                                  'that people do.',
                                                  'the proportion of the world’s labour force who will have '
                                                  'jobs in AI in the future.',
                                                  'the difference between ways that embodied and disembodied '
                                                  'AI will impact on workers.']},
                                 28: {'prompt': 'According to the second paragraph, what is Stella Pachidi’s '
                                                'view of the ‘knowledge economy’?',
                                      'options': ['It is having an influence on the number of jobs '
                                                  'available.',
                                                  'It is changing people’s attitudes towards their '
                                                  'occupations.',
                                                  'It is the main reason why the production sector is '
                                                  'declining.',
                                                  'It is a key factor driving current developments in the '
                                                  'workplace.']},
                                 29: {'prompt': 'What did Pachidi observe at the telecommunications company?',
                                      'options': ['staff disagreeing with the recommendations of AI',
                                                  'staff feeling resentful about the intrusion of AI in '
                                                  'their work',
                                                  'staff making sure that AI produces the results that they '
                                                  'want',
                                                  'staff allowing AI to carry out tasks they ought to do '
                                                  'themselves']},
                                 30: {'prompt': 'In his recently published research, Ewan McGaughey',
                                      'options': ['challenges the idea that redundancy is a negative thing.',
                                                  'shows the profound effect of mass unemployment on '
                                                  'society.',
                                                  'highlights some differences between past and future job '
                                                  'losses.',
                                                  'illustrates how changes in the job market can be '
                                                  'successfully handled.']}}},
                  {'label': 'Questions 31–34 • Summary Completion (A–G)',
                   'type': 'summary_drag_drop',
                   'intro': 'Complete the summary using the list of words A–G below.\n'
                            'Write the correct letter, A–G, in boxes on your answer sheet.',
                   'summary_title': 'The ‘algorithmication’ of jobs',
                   'word_options': [
                       ('A', 'pressure'),
                       ('B', 'satisfaction'),
                       ('C', 'intuition'),
                       ('D', 'promotion'),
                       ('E', 'reliance'),
                       ('F', 'confidence'),
                       ('G', 'information'),
                   ],
                   'summary_items': [
                       (31, 'Stella Pachidi of Cambridge Judge Business School has been focusing on the ‘algorithmication’ of jobs which rely not on production but on', '.'),
                       (32, 'While monitoring a telecommunications company, Pachidi observed a growing', 'on the recommendations made by AI, as workers begin to learn through the ‘algorithm’s eyes’.'),
                       (33, 'Meanwhile, staff are deterred from experimenting and using their own', ', and are therefore prevented from achieving innovation.'),
                       (34, 'To avoid the kind of situations which Pachidi observed, researchers are trying to make AI’s decision-making process easier to comprehend, and to increase users’', 'with regard to the technology.'),
                   ],
                   'questions': {31: 'Answer for question 31',
                                 32: 'Answer for question 32',
                                 33: 'Answer for question 33',
                                 34: 'Answer for question 34'}},
                  {'label': 'Questions 35–40 • Matching List',
                   'type': 'combo',
                   'choices': ['A', 'B', 'C'],
                   'intro': 'Look at the following statements and the list of people below. Match each '
                            'statement with the correct person.\n'
                            'NB You may use any letter more than once.\n'
                            '\n'
                            'List of people\n'
                            'A  Stella Pachidi\n'
                            'B  Hamish Low\n'
                            'C  Ewan McGaughey',
                   'questions': {35: 'Greater levels of automation will not result in lower employment.',
                                 36: 'There are several reasons why AI is appealing to businesses.',
                                 37: 'AI’s potential to transform people’s lives has parallels with major '
                                     'cultural shifts which occurred in previous eras.',
                                 38: 'It is important to be aware of the range of problems that AI causes.',
                                 39: 'People are going to follow a less conventional career path than in the '
                                     'past.',
                                 40: 'Authorities should take measures to ensure that there will be '
                                     'adequately paid work for everyone.'}}]}}


class IELTSReadingApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Cambridge IELTS 16 Academic Reading Test 1")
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
        tk.Label(bar, text="Cambridge IELTS 16 Academic Reading Test 1", bg=BAR_BG, fg="#555", font=("Segoe UI", 10)).pack(side="left", padx=4)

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
                if qnums and qnums[0] == 8:
                    self._q_block_polar_bear_table(section)
                elif qnums and qnums[0] == 21:
                    self._q_block_step_pyramid_notes(section)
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
                qnums = sorted(section["questions"].keys())
                if qnums and qnums[0] == 35:
                    self._q_block_people_matching(section)
                else:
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
        """Small website-style numbered blank used inside completion text."""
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

    def _bullet_inline_gap_text(self, pieces, padx=44, pady=(2, 6), height=None):
        row = tk.Frame(self.inner, bg=PANEL_BG)
        row.pack(fill="x", padx=padx, pady=pady)
        tk.Label(row, text="•", bg=PANEL_BG, font=("Segoe UI", 13)).pack(side="left", anchor="n", padx=(0, 8))

        plain_len = sum(len(piece) for piece in pieces if isinstance(piece, str))
        if height is None:
            height = max(2, min(5, (plain_len // 58) + 1))
        widget = tk.Text(
            row,
            height=height,
            wrap="word",
            bg=PANEL_BG,
            bd=0,
            highlightthickness=0,
            padx=0,
            pady=0,
            font=("Segoe UI", 11),
        )
        widget.pack(side="left", fill="x", expand=True)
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

    def _q_block_polar_bear_table(self, section):
        tk.Label(
            self.inner,
            text="Complete the table below. Choose ONE WORD ONLY from the passage for each answer.",
            bg=PANEL_BG,
            wraplength=560,
            justify="left",
            font=("Segoe UI", 10),
        ).pack(anchor="w", padx=32, pady=(0, 8))

        tk.Label(
            self.inner,
            text="Reasons why polar bears should be protected",
            bg=PANEL_BG,
            font=("Segoe UI", 11, "bold"),
            wraplength=560,
            justify="left",
        ).pack(anchor="w", padx=32, pady=(2, 8))

        self._inline_gap_text(["People think of bears as unintelligent and ", 8, "."], padx=32, height=2)
        tk.Label(self.inner, text="However, this may not be correct. For example:", bg=PANEL_BG, font=("Segoe UI", 11)).pack(anchor="w", padx=32, pady=(2, 6))
        self._bullet_inline_gap_text(["In Tennoji Zoo, a bear has been seen using a branch as a ", 9, ". This allowed him to knock down some ", 10, "."], height=3)
        self._bullet_inline_gap_text(["A wild polar bear worked out a method of reaching a platform where a ", 11, " was located."], height=3)
        self._bullet_inline_gap_text(["Polar bears have displayed behaviour such as conscious manipulation of objects and activity similar to a ", 12, "."], height=3)
        tk.Label(self.inner, text="Bears may also display emotions. For example:", bg=PANEL_BG, font=("Segoe UI", 11)).pack(anchor="w", padx=32, pady=(8, 6))
        self._bullet_inline_gap_text(["They may make movements suggesting ", 13, " if disappointed when hunting."], height=2)
        self._bullet_inline_gap_text(["They may form relationships with other species."], height=1)

    def _q_block_step_pyramid_notes(self, section):
        tk.Label(
            self.inner,
            text="Complete the notes below. Choose ONE WORD ONLY from the passage for each answer.",
            bg=PANEL_BG,
            wraplength=560,
            justify="left",
            font=("Segoe UI", 10),
        ).pack(anchor="w", padx=32, pady=(0, 8))

        tk.Label(
            self.inner,
            text="The Step Pyramid of Djoser",
            bg=PANEL_BG,
            font=("Segoe UI", 11, "bold"),
            wraplength=560,
            justify="left",
        ).pack(anchor="w", padx=32, pady=(2, 8))

        self._inline_gap_text([
            "The complex that includes the Step Pyramid and its surroundings is considered to be as big as an Egyptian ",
            21,
            " of the past. The area outside the pyramid included accommodation that was occupied by ",
            22,
            ", along with many other buildings and features.",
        ], padx=32, height=5)
        self._inline_gap_text([
            "A wall ran around the outside of the complex and a number of false entrances were built into this. In addition, a long ",
            23,
            " encircled the wall. As a result, any visitors who had not been invited were cleverly prevented from entering the pyramid grounds unless they knew the ",
            24,
            " of the real entrance.",
        ], padx=32, height=6)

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

    def _make_inline_choice_widget(self, qnum, choices, width=4):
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

        var = tk.StringVar(master=self, value=self.answers[self.part].get(qnum, ""))
        cb = ttk.Combobox(frame, values=choices, textvariable=var, width=width, state="readonly")
        cb.pack(side="left", padx=(4, 0))
        cb.bind("<<ComboboxSelected>>", lambda e, qq=qnum, v=var: self._save_ans(qq, v.get()))
        cb.bind("<FocusIn>", lambda e, qq=qnum: self._go(qq, scroll=False))
        return frame

    def _q_block_people_matching(self, section):
        """Table layout like the listening map questions: statements down the left, A/B/C across the top."""
        tk.Label(
            self.inner,
            text="Look at the following statements and the list of people below. Match each statement with the correct person.",
            bg=PANEL_BG,
            wraplength=560,
            justify="left",
            font=("Segoe UI", 10),
        ).pack(anchor="w", padx=32, pady=(0, 2))

        tk.Label(
            self.inner,
            text="NB You may use any letter more than once.",
            bg=PANEL_BG,
            wraplength=560,
            justify="left",
            font=("Segoe UI", 10, "italic"),
        ).pack(anchor="w", padx=32, pady=(0, 10))

        intro_lines = (section.get("intro") or "").splitlines()
        people_lines = []
        for line in intro_lines:
            line = line.strip()
            if len(line) >= 3 and line[0] in section.get("choices", []) and line[1].isspace():
                people_lines.append((line[0], line[2:].strip()))

        if not people_lines:
            people_lines = [(choice, choice) for choice in section.get("choices", [])]

        tk.Label(
            self.inner,
            text="List of people",
            bg=PANEL_BG,
            font=("Segoe UI", 11, "bold"),
        ).pack(anchor="w", padx=32, pady=(0, 4))

        people_box = tk.Frame(self.inner, bg="#ffffff", bd=1, relief="solid")
        people_box.pack(fill="x", padx=32, pady=(0, 12))

        for letter, name in people_lines:
            row = tk.Frame(people_box, bg="#ffffff")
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
                text=name,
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
        choices = section.get("choices", [])

        tk.Label(
            table,
            text="Statement",
            bg=header_bg,
            fg="#000000",
            width=46,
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
                width=5,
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

            var = tk.StringVar(master=self, value=self.answers[self.part].get(q, ""))

            def clear_choice(qq=q, vv=var):
                vv.set("")
                self.answers[self.part].pop(qq, None)
                self.current_q = qq
                self._refresh_nav()

            ttk.Button(label_cell, text="×", width=3, command=clear_choice).pack(side="right", padx=(0, 8), pady=8)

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

    def _normalize_answer(self, value):
        return " ".join(str(value).strip().split()).lower()

    def _answer_matches(self, user_answer, correct_answer):
        user = self._normalize_answer(user_answer)
        if isinstance(correct_answer, (list, tuple, set)):
            return any(user == self._normalize_answer(option) for option in correct_answer)
        return user == self._normalize_answer(correct_answer)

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
        grouped_questions = set()

        for questions, valid_values in ANSWER_GROUPS.items():
            grouped_questions.update(questions)
            user_items = [(q, str(flat.get(q, "")).strip()) for q in questions]
            user_values = [value.upper() for _q, value in user_items if value]
            if user_values:
                checked += len(user_values)
            # IELTS choose-two answers are correct in either order, but duplicates should not get full credit.
            remaining = set(str(v).strip().upper() for v in valid_values)
            for value in user_values:
                if value in remaining:
                    correct += 1
                    remaining.remove(value)
            expected = set(str(v).strip().upper() for v in valid_values)
            group_ok = len(user_values) == len(questions) and set(user_values) == expected
            if not group_ok:
                correct_group = " / ".join(str(item) for item in sorted(valid_values, key=str))
                for q, value in user_items:
                    details.append(f"{q}. Your answer: {value or '-'} | Correct group answer: {correct_group}")

        for q, correct_answer in ANSWER_KEY.items():
            if q in grouped_questions:
                continue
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
