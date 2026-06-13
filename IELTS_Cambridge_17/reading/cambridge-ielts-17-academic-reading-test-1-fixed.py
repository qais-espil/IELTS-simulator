import re
import tkinter as tk
from tkinter import ttk, messagebox

# ------------------------------------------------------------
# IELTS Reading Simulation - Cambridge IELTS 17 Academic Reading Test 1
# ------------------------------------------------------------
# Fully self-contained: passages, questions, and answer key are
# embedded in this Python file. It does not ask you to upload JSON
# when the app runs.
#
# Features:
#   - 3 passages, 40 questions
#   - Timer, highlight, notes, flags
#   - Scrollable passages & questions
#   - Part-switcher buttons and question navigation
#   - Website-style Choose TWO checkbox questions
#   - Drag/drop summary completion for Questions 27-31
#   - Submit shows answered count and score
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

ANSWER_KEY = {1: 'population',
 2: 'suburbs',
 3: 'businessmen',
 4: 'funding',
 5: 'press',
 6: 'soil',
 7: 'FALSE',
 8: 'NOT GIVEN',
 9: 'TRUE',
 10: 'TRUE',
 11: 'FALSE',
 12: 'FALSE',
 13: 'NOT GIVEN',
 14: 'A',
 15: 'F',
 16: 'E',
 17: 'D',
 18: 'fortress',
 19: 'bullfights',
 20: 'opera',
 21: 'salt',
 22: 'shops',
 23: 'C',
 24: 'D',
 25: 'B',
 26: 'E',
 27: 'H',
 28: 'J',
 29: 'F',
 30: 'B',
 31: 'D',
 32: 'NOT GIVEN',
 33: 'NO',
 34: 'NO',
 35: 'YES',
 36: 'B',
 37: 'C',
 38: 'A',
 39: 'B',
 40: 'D'}
ORDERLESS_GROUPS = [((23, 24), {'C', 'D'}), ((25, 26), {'B', 'E'})]

TEST_DATA = {1: {'passage': 'The development of the London underground railway\n'
                'In the first half of the 1800s, Londons population grew at an astonishing rate, and the central area '
                'became increasingly congested. In addition, the expansion of the overground railway network resulted '
                'in more and more passengers arriving in the capital. However, in 1846, a Royal Commission decided '
                'that the railways should not be allowed to enter the City, the capitals historic and business '
                'centre. The result was that the overground railway stations formed a ring around the City. The area '
                'within consisted of poorly built, overcrowded slums and the streets were full of horse-drawn traffic. '
                'Crossing the City became a nightmare. It could take an hour and a half to travel 8 km by horse-drawn '
                'carriage or bus. Numerous schemes were proposed to resolve these problems, but few succeeded.\n'
                'Amongst the most vocal advocates for a solution to Londons traffic problems was Charles Pearson, who '
                'worked as a solicitor for the City of London. He saw both social and economic advantages in building '
                'an underground railway that would link the overground railway stations together and clear London '
                'slums at the same time. His idea was to relocate the poor workers who lived in the inner-city slums '
                'to newly constructed suburbs, and to provide cheap rail travel for them to get to work. Pearsons '
                'ideas gained support amongst some businessmen and in 1851 he submitted a plan to Parliament. It was '
                'rejected, but coincided with a proposal from another group for an underground connecting line, which '
                'Parliament passed.\n'
                'The two groups merged and established the Metropolitan Railway Company in August 1854. The companys '
                'plan was to construct an underground railway line from the Great Western Railways (GWR) station at '
                'Paddington to the edge of the City at Farringdon Street - a distance of almost 5 km. The organisation '
                'had difficulty in raising the funding for such a radical and expensive scheme, not least because of '
                'the critical articles printed by the press. Objectors argued that the tunnels would collapse under '
                'the weight of traffic overhead, buildings would be shaken and passengers would be poisoned by the '
                'emissions from the train engines. However, Pearson and his partners persisted.\n'
                'The GWR, aware that the new line would finally enable them to run trains into the heart of the City, '
                'invested almost GBP250,000 in the scheme. Eventually, over a five-year period, GBP1m was raised. The '
                'chosen route ran beneath existing main roads to minimise the expense of demolishing buildings. '
                'Originally scheduled to be completed in 21 months, the construction of the underground line took '
                'three years. It was built just below street level using a technique known as cut and cover. A '
                'trench about ten metres wide and six metres deep was dug, and the sides temporarily held up with '
                'timber beams. Brick walls were then constructed, and finally a brick arch was added to create a '
                'tunnel. A two-metre-deep layer of soil was laid on top of the tunnel and the road above rebuilt.\n'
                'The Metropolitan line, which opened on 10 January 1863, was the worlds first underground railway. On '
                'its first day, almost 40,000 passengers were carried between Paddington and Farringdon, the journey '
                'taking about 18 minutes. By the end of the Metropolitans first year of operation, 9.5 million '
                'journeys had been made.\n'
                'Even as the Metropolitan began operation, the first extensions to the line were being authorised; '
                'these were built over the next five years, reaching Moorgate in the east of London and Hammersmith in '
                'the west. The original plan was to pull the trains with steam locomotives, using firebricks in the '
                'boilers to provide steam, but these engines were never introduced. Instead, the line used specially '
                'designed locomotives that were fitted with water tanks in which steam could be condensed. However, '
                'smoke and fumes remained a problem, even though ventilation shafts were added to the tunnels.\n'
                'Despite the extension of the underground railway, by the 1880s, congestion on Londons streets had '
                'become worse. The problem was partly that the existing underground lines formed a circuit around the '
                'centre of London and extended to the suburbs, but did not cross the capitals centre. The cut and '
                'cover method of construction was not an option in this part of the capital. The only alternative was '
                'to tunnel deep underground.\n'
                'Although the technology to create these tunnels existed, steam locomotives could not be used in such '
                'a confined space. It wasnt until the development of a reliable electric motor, and a means of '
                'transferring power from the generator to a moving train, that the worlds first deep-level electric '
                'railway, the City & South London, became possible. The line opened in 1890, and ran from the City to '
                'Stockwell, south of the River Thames. The trains were made up of three carriages and driven by '
                'electric engines. The carriages were narrow and had tiny windows just below the roof because it was '
                'thought that passengers would not want to look out at the tunnel walls. The line was not without its '
                'problems, mainly caused by an unreliable power supply. Although the City & South London Railway was a '
                'great technical achievement, it did not make a profit. Then, in 1900, the Central London Railway, '
                'known as the Tuppenny Tube, began operation using new electric locomotives. It was very popular and '
                'soon afterwards new railways and extensions were added to the growing tube network. By 1907, the '
                'heart of todays Underground system was in place.',
     'qrange': (1, 13),
     'sections': [{'intro': 'Complete the notes below. Choose ONE WORD ONLY from the passage for each answer.\n'
                            '\n'
                            'The London underground railway',
                   'label': 'Questions 1-6 - Notes Completion (ONE WORD ONLY)',
                   'questions': {1: 'The ___ of London increased rapidly between 1800 and 1850',
                                 2: 'Building the railway would make it possible to move people to better housing in '
                                    'the ___',
                                 3: 'A number of ___ agreed with Pearsons idea',
                                 4: 'The company initially had problems getting the ___ needed for the project',
                                 5: 'Negative articles about the project appeared in the ___',
                                 6: 'With the completion of the brick arch, the tunnel was covered with ___'},
                   'type': 'entry'},
                  {'intro': 'Do the following statements agree with the information given in the passage?',
                   'label': 'Questions 7-13 - TRUE / FALSE / NOT GIVEN',
                   'options': ['TRUE', 'FALSE', 'NOT GIVEN'],
                   'questions': {7: 'Other countries had built underground railways before the Metropolitan line '
                                    'opened.',
                                 8: 'More people than predicted travelled on the Metropolitan line on the first day.',
                                 9: 'The use of ventilation shafts failed to prevent pollution in the tunnels.',
                                 10: 'A different approach from the cut and cover- technique was required in Londons '
                                     'central area.',
                                 11: 'The windows on City & South London trains were at eye level.',
                                 12: 'The City & South London Railway was a financial success.',
                                 13: 'Trains on the Tuppenny Tube- nearly always ran on time.'},
                   'type': 'radio'}],
     'title': 'The development of the London underground railway'},
 2: {'passage': 'Stadiums: past, present and future\n'
                'A\n'
                'Stadiums are among the oldest forms of urban architecture: vast stadiums where the public could watch '
                'sporting events were at the centre of western city life as far back as the ancient Greek and Roman '
                'Empires, well before the construction of the great medieval cathedrals and the grand 19th- and '
                '20th-century railway stations which dominated urban skylines in later eras.\n'
                'Today, however, stadiums are regarded with growing scepticism. Construction costs can soar above GBP1 '
                'billion, and stadiums finished for major events such as the Olympic Games or the FIFA World Cup have '
                'notably fallen into disuse and disrepair.\n'
                'But this need not be the case. History shows that stadiums can drive urban development and adapt to '
                'the culture of every age. Even today, architects and planners are finding new ways to adapt the '
                'mono-functional sports arenas which became emblematic of modernisation during the 20th century.\n'
                'B\n'
                'The amphitheatre* of Arles in southwest France, with a capacity of 25,000 spectators, is perhaps the '
                'best example of just how versatile stadiums can be. Built by the Romans in 90 AD, it became a '
                'fortress with four towers after the fifth century, and was then transformed into a village containing '
                'more than 200 houses. With the growing interest in conservation during the 19th century, it was '
                'converted back into an arena for the staging of bullfights, thereby returning the structure to its '
                'original use as a venue for public spectacles.\n'
                'Another example is the imposing arena of Verona in northern Italy, with space for 30,000 spectators, '
                'which was built 60 years before the Arles amphitheatre and 40 years before Romes famous Colosseum. '
                'It has endured the centuries and is currently considered one of the worlds prime sites for opera, '
                'thanks to its outstanding acoustics.\n'
                'C\n'
                'The area in the centre of the Italian town of Lucca, known as the Piazza dellAnfiteatro, is yet '
                'another impressive example of an amphitheatre becoming absorbed into the fabric of the city. The site '
                'evolved in a similar way to Arles and was progressively filled with buildings from the Middle Ages '
                'until the 19th century, variously used as houses, a salt depot and a prison. But rather than '
                'reverting to an arena, it became a market square, designed by Romanticist architect Lorenzo '
                'Nottolini. Today, the ruins of the amphitheatre remain embedded in the various shops and residences '
                'surrounding the public square.\n'
                'D\n'
                'There are many similarities between modern stadiums and the ancient amphitheatres intended for games. '
                'But some of the flexibility was lost at the beginning of the 20th century, as stadiums were developed '
                'using new products such as steel and reinforced concrete, and made use of bright lights for '
                'night-time matches.\n'
                'Many such stadiums are situated in suburban areas, designed for sporting use only and surrounded by '
                'parking lots. These factors mean that they may not be as accessible to the general public, require '
                'more energy to run and contribute to urban heat.\n'
                'E\n'
                'But many of todays most innovative architects see scope for the stadium to help improve the city. '
                'Among the current strategies, two seem to be having particular success: the stadium as an urban hub, '
                'and as a power plant.\n'
                'Theres a growing trend for stadiums to be equipped with public spaces and services that serve a '
                'function beyond sport, such as hotels, retail outlets, conference centres, restaurants and bars, '
                'childrens playgrounds and green space. Creating mixed-use developments such as this reinforces '
                'compactness and multi-functionality, making more efficient use of land and helping to regenerate '
                'urban spaces.\n'
                'This opens the space up to families and a wider cross-section of society, instead of catering only to '
                'sportspeople and supporters. There have been many examples of this in the UK: the mixed-use '
                'facilities at Wembley and Old Trafford have become a blueprint for many other stadiums in the world.\n'
                'F\n'
                'The phenomenon of stadiums as power stations has arisen from the idea that energy problems can be '
                'overcome by integrating interconnected buildings by means of a smart grid, which is an electricity '
                'supply network that uses digital communications technology to detect and react to local changes in '
                'usage, without significant energy losses. Stadiums are ideal for these purposes, because their '
                'canopies have a large surface area for fitting photovoltaic panels and rise high enough (more than 40 '
                'metres) to make use of micro wind turbines.\n'
                'Freiburg Mage Solar Stadium in Germany is the first of a new wave of stadiums as power plants, which '
                'also includes the Amsterdam Arena and the Kaohsiung Stadium. The latter, inaugurated in 2009, has '
                '8,844 photovoltaic panels producing up to 1.14 GWh of electricity annually. This reduces the annual '
                'output of carbon dioxide by 660 tons and supplies up to 80 percent of the surrounding area when the '
                'stadium is not in use. This is proof that a stadium can serve its city, and have a decidedly positive '
                'impact in terms of reduction of CO2 emissions.\n'
                'G\n'
                'Sporting arenas have always been central to the life and culture of cities. In every era, the stadium '
                'has acquired new value and uses: from military fortress to residential village, public space to '
                'theatre and most recently a field for experimentation in advanced engineering. The stadium of today '
                'now brings together multiple functions, thus helping cities to create a sustainable future.\n'
                '*amphitheatre: (especially in Greek and Roman architecture) an open circular or oval building with a '
                'central space surrounded by tiers of seats for spectators, for the presentation of dramatic or '
                'sporting events',
     'qrange': (14, 26),
     'sections': [{'choices': ['A', 'B', 'C', 'D', 'E', 'F', 'G'],
                   'intro': 'The passage has seven paragraphs, A-G. Which section contains the following information? '
                            'NB You may use any letter more than once.',
                   'label': 'Questions 14-17 - Matching Paragraphs',
                   'questions': {14: 'a mention of negative attitudes towards stadium building projects',
                                 15: 'figures demonstrating the environmental benefits of a certain stadium',
                                 16: 'examples of the wide range of facilities available at some new stadiums',
                                 17: 'reference to the disadvantages of the stadiums built during a certain era'},
                   'type': 'combo'},
                  {'intro': 'Complete the summary below. Choose ONE WORD ONLY from the passage for each answer.\n'
                            '\n'
                            'Roman amphitheatres',
                   'label': 'Questions 18-22 - Summary Completion (ONE WORD ONLY)',
                   'questions': {18: 'The amphitheatre of Arles was converted first into a ___',
                                 19: 'then into a residential area and finally into an arena where spectators could '
                                     'watch ___',
                                 20: 'the arena in Verona is famous today as a venue where ___ is performed',
                                 21: 'Luccas amphitheatre has been used for many purposes, including the storage of '
                                     '___',
                                 22: 'It is now a market square with ___ and homes incorporated into the remains of '
                                     'the Roman amphitheatre'},
                   'type': 'entry'},
                  {'choices': ['A', 'B', 'C', 'D', 'E'],
                   'intro': 'When comparing twentieth-century stadiums to ancient amphitheatres in Section D, which '
                            'TWO negative features does the writer mention?\n'
                            'A They are less imaginatively designed.\n'
                            'B They are less spacious.\n'
                            'C They are in less convenient locations.\n'
                            'D They are less versatile.\n'
                            'E They are made of less durable materials.',
                   'label': 'Questions 23-24 - Choose TWO letters A-E',
                   'questions': {23: 'First letter', 24: 'Second letter'},
                   'type': 'choose_two'},
                  {'choices': ['A', 'B', 'C', 'D', 'E'],
                   'intro': 'Which TWO advantages of modern stadium design does the writer mention?\n'
                            'A offering improved amenities for the enjoyment of sports events\n'
                            'B bringing community life back into the city environment\n'
                            'C facilitating research into solar and wind energy solutions\n'
                            'D enabling local residents to reduce their consumption of electricity\n'
                            'E providing a suitable site for the installation of renewable power generators',
                   'label': 'Questions 25-26 - Choose TWO letters A-E',
                   'questions': {25: 'First letter', 26: 'Second letter'},
                   'type': 'choose_two'}],
     'title': 'Stadiums: past, present and future'},
 3: {'passage': 'To catch a king\n'
                'Anna Keay reviews Charles Spencers hook about the hunt for King Charles II during the English Civil '
                'War of the seventeenth century\n'
                'Charles Spencers latest book, To Catch a King, tells us the story of the hunt for King Charles II in '
                'the six weeks after his resounding defeat at the Battle of Worcester in September 1651. And what a '
                'story it is. After his father was executed by the Parliamentarians in 1649, the young Charles II '
                'sacrificed one of the very principles his father had died for and did a deal with the Scots, thereby '
                'accepting Presbyterianism* as the national religion in return for being crowned King of Scots. His '
                'arrival in Edinburgh prompted the English Parliamentary army to invade Scotland in a pre-emptive '
                'strike. This was followed by a Scottish invasion of England. The two sides finally faced one another '
                'at Worcester in the west of England in 1651. After being comprehensively defeated on the meadows '
                'outside the city by the Parliamentarian army, the 21-year-old king found himself the subject of a '
                'national manhunt, with a huge sum offered for his capture. Over the following six weeks he managed, '
                'through a series of heart-poundingly close escapes, to evade the Parliamentarians before seeking '
                'refuge in France. For the next nine years, the penniless and defeated Charles wandered around Europe '
                'with only a small group of loyal supporters.\n'
                'Years later, after his restoration as king, the 50-year-old Charles II requested a meeting with the '
                'writer and diarist Samuel Pepys. His intention when asking Pepys to commit his story to paper was to '
                'ensure that this most extraordinary episode was never forgotten. Over two three-hour sittings, the '
                'king related to him in great detail his personal recollections of the six weeks he had spent as a '
                'fugitive. As the king and secretary settled down (a scene that is surely a gift for a future '
                'scriptwriter), Charles commenced his story: After the battle was so absolutely lost as to be beyond '
                'hope of recovery, I began to think of the best way of saving myself.\n'
                'One of the joys of Spencers book, a result not least of its use of Charles IIs own narrative as '
                'well as those of his supporters, is just how close the reader gets to the action. The day-by-day '
                'retelling of the fugitives doings provides delicious details: the cutting of the kings long hair '
                'with agricultural shears, the use of walnut leaves to dye his pale skin, and the day Charles spent '
                'lying on a branch of the great oak tree in Boscobel Wood as the Parliamentary soldiers scoured the '
                'forest floor below. Spencer draws out both the humour - such as the preposterous refusal of Charless '
                'friend Henry Wilmot to adopt disguise on the grounds that it was beneath his dignity - and the '
                'emotional tension when the secret of the kings presence was cautiously revealed to his supporters.\n'
                'Charless adventures after losing the Battle of Worcester hide the uncomfortable truth that whilst '
                'almost everyone in England had been appalled by the execution of his father, they had not welcomed '
                'the arrival of his son with the Scots army, but had instead firmly bolted their doors. This was '
                'partly because he rode at the head of what looked like a foreign invasion force and partly because, '
                'after almost a decade of civil war, people were desperate to avoid it beginning again. This makes it '
                'all the more interesting that Charles II himself loved the story so much ever after. As well as '
                'retelling it to anyone who would listen, causing eye-rolling among courtiers, he set in train a '
                'series of initiatives to memorialise it. There was to be a new order of chivalry, the Knights of the '
                'Royal Oak. A series of enormous oil paintings depicting the episode were produced, including a '
                'two-metre-wide canvas of Boscobel Wood and a set of six similarly enormous paintings of the king on '
                'the run. In 1660, Charles II commissioned the artist John Michael Wright to paint a flying squadron '
                'of cherubs* carrying an oak tree to the heavens on the ceiling of his bedchamber. It is hard to '
                'imagine many other kings marking the lowest point in their life so enthusiastically, or indeed '
                'pulling off such an escape in the first place.\n'
                'Charles Spencer is the perfect person to pass the story on to a new generation. His pacey, readable '
                'prose steers deftly clear of modern idioms and elegantly brings to life the details of the great '
                'tale. He has even-handed sympathy for both the fugitive king and the fierce republican regime that '
                'hunted him, and he succeeds in his desire to explore far more of the background of the story than '
                'previous books on the subject have done. Indeed, the opening third of the book is about how Charles '
                'II found himself at Worcester in the first place, which for some will be reason alone to read To '
                'Catch a King.\n'
                'The tantalising question left, in the end, is that of what it all meant. Would Charles II have been a '
                'different king had these six weeks never happened? The days and nights spent in hiding must have '
                'affected him in some way. Did the need to assume disguises, to survive on wit and charm alone, to use '
                'trickery and subterfuge to escape from tight corners help form him? This is the one area where the '
                'book doesnt quite hit the mark. Instead its depiction of Charles II in his final years as an '
                'ineffective, pleasure-loving monarch doesnt do justice to the man (neither is it accurate), or to '
                'the complexity of his character. But this one niggle aside, To Catch a King is an excellent read, and '
                'those who come to it knowing little of the famous tale will find they have a treat in store.\n'
                '*Presbyterianism: part of the reformed Protestant religion\n'
                '*cherub: an image of angelic children used in paintings',
     'qrange': (27, 40),
     'sections': [{'intro': 'Complete the summary using the list of phrases, A-J, below. Drag and drop an option to '
                            'fill in each blank.',
                   'label': 'Questions 27-31 - Summary Completion (A-J)',
                   'questions': {27: 'Answer for question 27',
                                 28: 'Answer for question 28',
                                 29: 'Answer for question 29',
                                 30: 'Answer for question 30',
                                 31: 'Answer for question 31'},
                   'summary_items': [(27,
                                      'Charles IIs father was executed by the Parliamentarian forces in 1649. Charles '
                                      'II then formed a',
                                      'with the Scots, and in order to become King of Scots, he abandoned an '
                                      'important'),
                                     (28,
                                      '',
                                      'that was held by his father and had contributed to his fathers death. The '
                                      'opposing sides then met outside Worcester in 1651. The battle led to a'),
                                     (29, '', 'for the Parliamentarians and Charles had to flee for his life. A'),
                                     (30,
                                      '',
                                      'was offered for Charless capture, but after six weeks spent in hiding, he '
                                      'eventually managed to reach the'),
                                     (31, '', 'of continental Europe.')],
                   'summary_title': 'The story behind the hunt for Charles II',
                   'type': 'summary_drag_drop',
                   'word_options': [('A', 'military innovation'),
                                    ('B', 'large reward'),
                                    ('C', 'widespread conspiracy'),
                                    ('D', 'relative safety'),
                                    ('E', 'new government'),
                                    ('F', 'decisive victory'),
                                    ('G', 'political debate'),
                                    ('H', 'strategic alliance'),
                                    ('I', 'popular solution'),
                                    ('J', 'religious conviction')]},
                  {'intro': 'Do the following statements agree with the claims of the writer in the passage?',
                   'label': 'Questions 32-35 - YES / NO / NOT GIVEN',
                   'options': ['YES', 'NO', 'NOT GIVEN'],
                   'questions': {32: 'Charles chose Pepys for the task because he considered him to be trustworthy.',
                                 33: 'Charless personal recollection of the escape lacked sufficient detail.',
                                 34: 'Charles indicated to Pepys that he had planned his escape before the battle.',
                                 35: 'The inclusion of Charless account is a positive aspect of the book.'},
                   'type': 'radio'},
                  {'intro': 'Choose the correct letter, A, B, C, or D.',
                   'label': 'Questions 36-40 - Multiple Choice',
                   'questions': {36: {'options': ['to describe what happened during the Battle of Worcester',
                                                  'to give an account of the circumstances leading to Charles IIs '
                                                  'escape',
                                                  'to provide details of the Parliamentarians political views',
                                                  'to compare Charles IIs beliefs with those of his father'],
                                      'prompt': 'What is the reviewers main purpose in the first paragraph?'},
                                 37: {'options': ['to explain how close Charles II came to losing his life',
                                                  'to suggest that Charles IIs supporters were badly prepared',
                                                  'to illustrate how the events of the six weeks are brought to life',
                                                  'to argue that certain aspects are not as well known as they should '
                                                  'be'],
                                      'prompt': 'Why does the reviewer include examples of the fugitives behaviour in '
                                                'the third paragraph?'},
                                 38: {'options': ['He chose to celebrate what was essentially a defeat.',
                                                  'He misunderstood the motives of his opponents.',
                                                  'He aimed to restore peoples faith in the monarchy.',
                                                  'He was driven by a desire to be popular.'],
                                      'prompt': 'What point does the reviewer make about Charles II in the fourth '
                                                'paragraph?'},
                                 39: {'options': ['His decision to write the book comes as a surprise.',
                                                  'He takes an unbiased approach to the subject matter.',
                                                  'His descriptions of events would be better if they included more '
                                                  'detail.',
                                                  'He chooses language that is suitable for a twenty-first-century '
                                                  'audience.'],
                                      'prompt': 'What does the reviewer say about Charles Spencer in the fifth '
                                                'paragraph?'},
                                 40: {'options': ['it overlooks the impact of events on ordinary people.',
                                                  'it lacks an analysis of prevalent views on monarchy.',
                                                  'it omits any references to the deceit practised by Charles II '
                                                  'during his time in hiding.',
                                                  'it fails to address whether Charles IIs experiences had a lasting '
                                                  'influence on him.'],
                                      'prompt': 'When the reviewer says the book doesnt quite hit the mark-, she is '
                                                'making the point that'}},
                   'type': 'mcq'}],
     'title': 'To catch a king'}}

class IELTSReadingApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("IELTS Reading - Cambridge IELTS 17 Academic Reading Test 1")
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
        tk.Label(bar, text="Cambridge IELTS 17 Academic Reading Test 1", bg=BAR_BG, fg="#555", font=("Segoe UI", 10)).pack(side="left", padx=4)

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
        tk.Button(top_row, text="-", bd=0, bg=NOTE_YELLOW, command=self._hide_note_panel).pack(side="right", padx=6, pady=4)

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
        self.note_title_lbl.config(text=f"Notes - {preview}-")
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
        self.note_title_lbl.config(text=f"Notes - {preview}-")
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



