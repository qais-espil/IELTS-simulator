import re
import tkinter as tk
from tkinter import ttk, messagebox

# ------------------------------------------------------------
# IELTS Reading Simulation – Mock Test 16 Test 3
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
#   • Website-style choose-two blocks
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

# Answer key added from the answer screenshot you provided.
# Lists are accepted alternatives; grouped questions are marked in either order.
ANSWER_KEY = {1: 'FALSE',
 2: 'NOT GIVEN',
 3: 'FALSE',
 4: 'TRUE',
 5: 'TRUE',
 6: 'lightweight',
 7: 'bronze',
 8: 'levels',
 9: 'hull',
 10: 'triangular',
 11: 'music',
 12: 'grain',
 13: 'towboats',
 14: 'D',
 15: 'C',
 16: 'F',
 17: 'H',
 18: 'G',
 19: 'B',
 20: ['microorganisms', 'micro-organisms'],
 21: 'reindeer',
 22: 'insects',
 23: 'B',
 24: 'C',
 25: 'A',
 26: 'C',
 27: 'NOT GIVEN',
 28: 'TRUE',
 29: 'TRUE',
 30: 'NOT GIVEN',
 31: 'FALSE',
 32: 'FALSE',
 33: 'H',
 34: 'D',
 35: 'G',
 36: 'C',
 37: 'A',
 38: ['warm', 'warm winter'],
 39: 'summer',
 40: ['mustard plant', 'mustard plants', 'mustard']}
ORDERLESS_ANSWER_GROUPS = {(23, 24): ['B', 'C'], (25, 26): ['A', 'C']}

TEST_DATA = {1: {'title': 'Roman shipbuilding and navigation',
     'passage': 'Roman shipbuilding and navigation\n'
                'Shipbuilding today is based on science and ships are built using computers and sophisticated tools. '
                'Shipbuilding in ancient Rome, however, was more of an art relying on estimation, inherited techniques '
                'and personal experience. The Romans were not traditionally sailors but mostly land- based people, who '
                'learned to build ships from the people that they conquered, namely the Greeks and the Egyptians.\n'
                'There are a few surviving written documents that give descriptions and representations of ancient '
                'Roman ships, including the sails and rigging. Excavated vessels also provide some clues about ancient '
                'shipbuilding techniques. Studies of these have taught us that ancient Roman shipbuilders built the '
                'outer hull first, then proceeded with the frame and the rest of the ship. Planks used to build the '
                'outer hull were initially sewn together. Starting from the 6th century BCE, they were fixed using a '
                'method called mortise and tenon, whereby one plank locked into another without the need for '
                'stitching. Then in the first centuries of the current era, Mediterranean shipbuilders shifted to '
                'another shipbuilding method, still in use today, which consisted of building the frame first and then '
                'proceeding with the hull and the other components of the ship. This method was more systematic and '
                'dramatically shortened ship construction times. The ancient Romans built large merchant ships and '
                'warships whose size and technology were unequalled until the 16th century CE.\n'
                'Warships were built to be lightweight and very speedy. They had to be able to sail near the coast, '
                'which is why they had no ballast or excess load and were built with a long, narrow hull. They did not '
                'sink when damaged and often would lie crippled on the sea’s surface following naval battles. They had '
                'a bronze battering ram, which was used to pierce the timber hulls or break the oars of enemy vessels. '
                'Warships used both wind (sails) and human power (oarsmen) and were therefore very fast. Eventually, '
                'Rome’s navy became the largest and most powerful in the Mediterranean, and the Romans had control '
                'over what they therefore called\n'
                'Mare Nostrum\n'
                'meaning ‘our sea’.\n'
                "There were many kinds of warship. The ‘trireme' was the dominant warship from the 7th to 4th century "
                'BCE. It had rowers in the top, middle and lower levels, and approximately 50 rowers in each bank. The '
                'rowers at the bottom had the most uncomfortable position as they were under the other rowers and were '
                'exposed to the water entering through the oar-holes. It is worth noting that contrary to popular '
                'perception, rowers were not slaves but mostly Roman citizens enrolled in the military. The trireme '
                'was superseded by larger ships with even more rowers.\n'
                'Merchant ships were built to transport lots of cargo over long distances and at a reasonable cost. '
                'They had a wider hull, double planting and a solid interior for added stability. Unlike warships, '
                'their V-shaped hull was deep underwater, meaning that they could not sail too close to the coast. '
                'They usually had two huge side rudders located off the stern and controlled by a small tiller bar '
                'connected to a system of cables. They had from one to three masts with large square sails and a small '
                'triangular sail at the bow. Just like warships, merchant ships used oarsmen, but coordinating the '
                'hundreds of rowers in both types of ship was not an easy task. In order to assist them, music would '
                'be played on an instrument, and oars would then keep time with this.\n'
                'The cargo on merchant ships included raw materials (e.g. iron bars, copper, marble and granite), and '
                'agricultural products (e.g. grain from Egypt’s Nile valley). During the Empire, Rome was a huge city '
                'by ancient standards of about one million inhabitants. Goods from all over the world would come to '
                'the city through the port of Pozzuoli situated west of the bay of Naples in Italy and through the '
                'gigantic port of Ostia situated at the mouth of the Tiber River. Large merchant ships would approach '
                'the destination port and, just like today, be intercepted by a number of towboats that would drag '
                'them to the quay.\n'
                'The time of travel along the many sailing routes could vary widely. Navigation in ancient Rome did '
                'not rely on sophisticated instruments such as compasses but on experience, local knowledge and '
                'observation of natural phenomena. In conditions of good visibility, seamen in the Mediterranean often '
                'had the mainland or islands in sight, which greatly facilitated navigation. They sailed by noting '
                'their position relative to a succession of recognisable landmarks. When weather conditions were not '
                'good or where land was no longer visible, Roman mariners estimated directions from the pole star or, '
                'with less accuracy, from the Sun at noon. They also estimated directions relative to the wind and '
                'swell. Overall, shipping in ancient Roman times resembled shipping today with large vessels regularly '
                'crossing the seas and bringing supplies from their Empire.',
     'qrange': (1, 13),
     'sections': [{'label': 'Questions 1–5 • TRUE / FALSE / NOT GIVEN',
                   'type': 'radio',
                   'options': ['TRUE', 'FALSE', 'NOT GIVEN'],
                   'intro': 'Do the following statements agree with the information given in the Reading Passage?\n'
                            'Write TRUE if the statement agrees with the information, FALSE if the statement '
                            'contradicts the information, or NOT GIVEN if there is no information on this.',
                   'questions': {1: 'The Romans’ shipbuilding skills were passed on to the Greeks and the Egyptians.',
                                 2: 'Skilled craftsmen were needed for the mortise and tenon method of fixing planks.',
                                 3: 'The later practice used by Mediterranean shipbuilders involved building the hull '
                                    'before the frame.',
                                 4: 'The Romans called the Mediterranean Sea Mare Nostrum because they dominated its '
                                    'use.',
                                 5: 'Most rowers on ships were people from the Roman army.'}},
                  {'label': 'Questions 6–13 • Summary Completion (ONE WORD ONLY)',
                   'type': 'entry',
                   'intro': 'Complete the summary below. Choose ONE WORD ONLY from the passage for each answer.\n'
                            'Warships and merchant ships',
                   'questions': {6: 'Warships were designed so that they were ____ and moved quickly.',
                                 7: 'A battering ram made of ____ was included in the design for attacking enemy '
                                    'ships.',
                                 8: 'Warships, such as the “trireme”, had rowers on three different ____.',
                                 9: 'Unlike warships, merchant ships had a broad ____ that lay far below the surface '
                                    'of the sea.',
                                 10: 'Merchant ships had both square and ____ sails.',
                                 11: 'On merchant ships and warships, ____ was used to keep rowers in time.',
                                 12: 'Quantities of agricultural goods such as ____ were transported by merchant ships '
                                     'to two main ports in Italy.',
                                 13: 'The ships were pulled to the shore by ____.'}}]},
 2: {'title': 'Climate change reveals ancient artefacts in Norway’s glaciers',
     'passage': 'Climate change reveals ancient artefacts in Norway’s glaciers\n'
                'A.\n'
                'Well above the treeline in Norway’s highest mountains, ancient fields of ice are shrinking as Earth’s '
                'climate warms. As the ice has vanished, it has been giving up the treasures it has preserved in cold '
                'storage for the last 6,000 years — items such as ancient arrows and skis from Viking Age* traders. '
                'And those artefacts have provided archaeologists with some surprising insights into how ancient '
                'Norwegians made their livings.\n'
                'B.\n'
                'Organic materials like textiles and hides are relatively rare finds at archaeological sites. This is '
                'because unless they’re protected from the microorganisms that cause decay, they tend not to last '
                'long. Extreme cold is one reliable way to keep artefacts relatively fresh for a few thousand years, '
                'but once thawed out, these materials experience degradation relatively swiftly.\n'
                'With climate change shrinking ice cover around the world, glacial archaeologists need to race the '
                'clock to find newly revealed artefacts, preserve them, and study them. If something fragile dries and '
                'is windblown it might very soon be lost to science, or an arrow might be exposed and then covered '
                'again by the next snow and remain well-preserved. The unpredictability means that glacial '
                'archaeologists have to be systematic in their approach to fieldwork.\n'
                'C.\n'
                'Over a nine-year period, a team of archaeologists, which included Lars Pilo of Oppland County '
                'Council, Norway, and James Barrett of the McDonald Institute for Archaeological Research, surveyed '
                'patches of ice in Oppland, an area of south-central Norway that is home to some of the country’s '
                'highest mountains. Reindeer once congregated on these icy patches in the later summer months to '
                'escape biting insects, and from the late Stone Age**, hunters followed. In addition, trade routes '
                'threaded through the mountain passes of Oppland, linking settlements in Norway to the rest of '
                'Europe.\n'
                'The slow but steady movement of glaciers tends to destroy anything at their bases, so the team '
                'focused on stationary patches of ice, mostly above 1,400 metres. That ice is found amid fields of '
                'frost-weathered boulders, fallen rocks, and exposed bedrock that for nine months of the year is '
                'buried beneath snow.\n'
                '‘Fieldwork is hard work — hiking with all our equipment, often camping on permafrost — but very '
                'rewarding. You’re rescuing the archaeology, bringing the melting ice to wider attention, discovering '
                'a unique environmental history and really connecting with the natural environment,’ says Barrett.\n'
                'D.\n'
                'At the edges of the contracting ice patches, archaeologists found more than 2,000 artefacts, which '
                'formed a material record that ran from 4,000 BCE to the beginnings of the Renaissance in the 14th '
                'century. Many of the artefacts are associated with hunting. Hunters would have easily misplaced '
                'arrows and they often discarded broken bows rather than take them all the way home. Other items could '
                'have been used by hunters traversing the high mountain passes of Oppland: all-purpose items like '
                'tools, skis, and horse tack.\n'
                'E.\n'
                'Barrett’s team radiocarbon-dated 153 of the artefacts and compared those dates to the timing of major '
                'environmental changes in the region — such as periods of cooling or warming — and major social and '
                'economic shifts — such as the growth of farming settlements and the spread of international trade '
                'networks leading up to the Viking Age. They found that some periods had produced lots of artefacts, '
                'which indicates that people had been pretty active in the mountains during those times. But there '
                'were few or no signs of activity during other periods.\n'
                'F.\n'
                'What was surprising, according to Barrett, was the timing of these periods. Oppland’s mountains '
                'present daunting terrain and in periods of extreme cold, glaciers could block the higher mountain '
                'passes and make travel in the upper reaches of the mountains extremely difficult. Archaeologists '
                'assumed people would stick to lower elevations during a time like the Late Antique Little Ice Age, a '
                'short period of deeper-than-usual cold from about 536-600 CE. But it turned out that hunters kept '
                'regularly venturing into the mountains even when the climate turned cold, based on the amount of '
                'stuff they had apparently dropped there.\n'
                '‘Remarkably, though, the finds from the ice may have continued through this period, perhaps '
                'suggesting that the importance of mountain hunting increased to supplement failing agricultural '
                'harvests in times of low temperatures,’ says Barrett. A colder turn in the Scandinavian climate would '
                'likely have meant widespread crop failures, so more people would have depended on hunting to make up '
                'for those losses.\n'
                'G.\n'
                'Many of the artefacts Barrett’s team recovered date from the beginning of the Viking Age, the 700s '
                'through to the 900s CE. Trade networks connecting Scandinavia with Europe and the Middle East were '
                'expanding around this time. Although we usually think of ships when we think of Scandinavian '
                'expansion, these recent discoveries show that plenty of goods travelled on overland routes, like the '
                'mountain passes of Oppland. And growing Norwegian towns, along with export markets, would have '
                'created a booming demand for hides to fight off the cold, as well as antlers to make useful things '
                'like combs. Business must have been good for hunters.\n'
                'H.\n'
                'Norway’s mountains are probably still hiding a lot of history — and prehistory — in remote ice '
                'patches. When Barrett’s team looked at the dates for their sample of 153 artefacts, they noticed a '
                'gap with almost no artefacts from about 3,800 to 2,200 BCE. In fact, archaeological finds from that '
                'period are rare all over Norway. The researchers say that could be because many of those artefacts '
                'have already disintegrated or are still frozen in the ice. That means archaeologists could be '
                'extracting some of those artefacts from retreating ice in years to come.',
     'qrange': (14, 26),
     'sections': [{'label': 'Questions 14–19 • Matching Paragraphs',
                   'type': 'combo',
                   'choices': ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H'],
                   'intro': 'The Reading Passage has eight sections, A–H. Which section contains the following '
                            'information? Write the correct letter, A–H.',
                   'questions': {14: 'an explanation for weapons being left behind in the mountains',
                                 15: 'a reference to the physical difficulties involved in an archaeological '
                                     'expedition',
                                 16: 'an explanation of why less food may have been available',
                                 17: 'a reference to the possibility of future archaeological discoveries',
                                 18: 'examples of items that would have been traded',
                                 19: 'a reference to the pressure archaeologists are under to work quickly'}},
                  {'label': 'Questions 20–22 • Summary Completion (ONE WORD ONLY)',
                   'type': 'entry',
                   'intro': 'Complete the summary below. Choose ONE WORD ONLY from the passage for each answer.\n'
                            'Interesting finds at an archaeological site',
                   'questions': {20: 'Organic materials have little protection against ____, which means that they '
                                     'decay relatively quickly.',
                                 21: 'In the past, there were trade routes through these mountains and ____ gathered '
                                     'there in the summer months.',
                                 22: 'They gathered there to avoid being attacked by ____ on lower ground.'}},
                  {'label': 'Questions 23–24 • Choose TWO letters A–E',
                   'type': 'choose_two',
                   'choices': ['A', 'B', 'C', 'D', 'E'],
                   'intro': 'Which TWO of the following statements does the writer make about the discoveries of '
                            'Barrett’s team?\n'
                            'A Artefacts found in the higher mountain passes were limited to skiing equipment.\n'
                            'B Hunters went into the mountains even during periods of extreme cold.\n'
                            'C The number of artefacts from certain time periods was relatively low.\n'
                            'D Radiocarbon dating of artefacts produced some unreliable results.\n'
                            'E More artefacts were found in Oppland than at any other mountain site.',
                   'questions': {23: 'First letter', 24: 'Second letter'}},
                  {'label': 'Questions 25–26 • Choose TWO letters A–E',
                   'type': 'choose_two',
                   'choices': ['A', 'B', 'C', 'D', 'E'],
                   'intro': 'Which TWO of the following statements does the writer make about the Viking Age?\n'
                            'A Hunters at this time benefited from an increased demand for goods.\n'
                            'B The beginning of the period saw the greatest growth in the wealth of Vikings.\n'
                            'C Vikings did not rely on ships alone to transport goods.\n'
                            'D Norwegian towns at this time attracted traders from around the world.\n'
                            'E Vikings were primarily interested in their trading links with the Middle East.',
                   'questions': {25: 'First letter', 26: 'Second letter'}}]},
 3: {'title': 'Plant “thermometer” triggers springtime growth by measuring night-time heat',
     'passage': 'Plant ‘thermometer’ triggers springtime growth by measuring night-time heat\n'
                'A photoreceptor molecule in plant cells has been found to have a second job as a thermometer after '
                'dark – allowing plants\n'
                'to\n'
                'read seasonal temperature changes. Scientists say the discovery could help breed crops that are more '
                'resilient to the temperatures expected\n'
                'to\n'
                'result from climate change\n'
                '.\n'
                'A.\n'
                'An international team of scientists led by the University of Cambridge has discovered that the '
                '‘thermometer’ molecule in plants enables them to develop according to seasonal temperature changes. '
                'Researchers have revealed that molecules called\n'
                'phytochromes\n'
                '— used by plants to detect light during the day actually change their function in darkness to become '
                'cellular temperature gauges that measure the heat of the night.\n'
                'The new findings, published in the journal\n'
                'Science,\n'
                'show that phytochromes control genetic switches in response to temperature as well as light to '
                'dictate plant development.\n'
                'B.\n'
                'At night, these molecules change states, and the pace at which they change is ‘directly proportional '
                'to temperature’, say scientists, who compare phytochromes to mercury in a thermometer. The warmer it '
                'is, the faster the molecular change — stimulating plant growth.\n'
                'C.\n'
                'Farmers and gardeners have known for hundreds of years how responsive plants are to temperature: warm '
                'winters cause many trees and flowers to bud early, something humans have long used to predict weather '
                'and harvest times for the coming year. The latest research pinpoints for the first time a molecular '
                'mechanism in plants that reacts to temperature — often triggering the buds of spring we long to see '
                'at the end of winter.\n'
                'D.\n'
                'With weather and temperatures set to become ever more unpredictable due to climate change, '
                'researchers say the discovery that this light-sensing molecule also functions as the internal '
                'thermometer in plant cells could help us breed tougher crops. ‘It is estimated that agricultural '
                'yields will need to double by 2050, but climate change is a major threat to achieving this. Key crops '
                'such as wheat and rice are sensitive to high temperatures. Thermal stress reduces crop yields by '
                'around 10% for every one degree increase in temperature,’ says lead researcher Dr Philip Wigge from '
                'Cambridge’s Sainsbury Laboratory. ‘Discovering the molecules that allow plants to sense temperature '
                'has the potential to accelerate the breeding of crops resilient to thermal stress and climate '
                'change.’\n'
                'E.\n'
                'In their active state, phytochrome molecules bind themselves to DNA to restrict plant growth. During '
                'the day, sunlight activates the molecules, slowing down growth. If a plant finds itself in shade, '
                'phytochromes are quickly inactivated — enabling it to grow faster to find sunlight again. This is how '
                'plants compete to escape each other’s shade. ‘Light-driven changes to phytochrome activity occur very '
                'fast, in less than a second,’ says Wigge.\n'
                'At night, however, it’s a different story. Instead of a rapid deactivation following sundown, the '
                'molecules gradually change from their active to inactive state. This is called ‘dark reversion’. '
                '‘Just as mercury rises in a thermometer, the rate at which phytochromes revert to their inactive '
                'state during the night is a direct measure of temperature,’ says Wigge.\n'
                'F.\n'
                '‘The lower the temperature, the slower the rate at which phytochromes revert to inactivity, so the '
                'molecules spend more time in their active, growth-suppressing state. This is why plants are slower to '
                'grow in winter. Warm temperatures accelerate dark reversion, so that phytochromes rapidly reach an '
                'inactive state and detach themselves from the plant’s DNA — allowing genes to be expressed and plant '
                'growth to resume.’ Wigge believes phytochrome thermo-sensing evolved at a later stage, and co-opted '
                'the biological network already used for light-based growth during the downtime of night.\n'
                'G.\n'
                'Some plants mainly use day length as an indicator of the season. Other species, such as daffodils, '
                'have considerable temperature sensitivity, and can flower months in advance during a warm winter. In '
                'fact, the discovery of the dual role of phytochromes provides the science behind a well-known rhyme '
                'long used to predict the coming season: oak before ash we’ll have a splash, ash before oak we’re in '
                'for a soak.\n'
                'Wigge explains: ‘Oak trees rely much more on temperature, likely using phytochromes as thermometers '
                'to dictate development, whereas ash trees rely on measuring day length to determine their seasonal '
                'timing. A warmer spring, and consequently a higher likeliness of a hot summer, will result in oak '
                'leafing before ash. A cold spring will see the opposite. As the British know only too well, a colder '
                'summer is likely to be a rain-soaked one.’\n'
                'H.\n'
                'The new findings are the culmination of twelve years of research involving scientists from Germany, '
                'Argentina and the US, as well as the Cambridge team. The work was done in a model system, using a '
                'mustard plant called\n'
                'Arabidopsis,\n'
                'but Wigge says the phytochrome genes necessary for temperature sensing are found in crop plants as '
                'well. ‘Recent advances in plant genetics now mean that scientists are able to rapidly identify the '
                'genes controlling these processes in crop plants, and even alter their activity using precise '
                'molecular “scalpels”,’ adds Wigge. ‘Cambridge is uniquely well-positioned to do this kind of research '
                'as we have outstanding collaborators nearby who work on more applied aspects of plant biology, and '
                'can help us transfer this new knowledge into the field.’',
     'qrange': (27, 40),
     'sections': [{'label': 'Questions 27–32 • TRUE / FALSE / NOT GIVEN',
                   'type': 'radio',
                   'options': ['TRUE', 'FALSE', 'NOT GIVEN'],
                   'intro': 'Do the following statements agree with the information given in the Reading Passage?\n'
                            'Write TRUE if the statement agrees with the information, FALSE if the statement '
                            'contradicts the information, or NOT GIVEN if there is no information on this.',
                   'questions': {27: 'The Cambridge scientists’ discovery of the “thermometer molecule” caused '
                                     'surprise among other scientists.',
                                 28: 'The target for agricultural production by 2050 could be missed.',
                                 29: 'Wheat and rice suffer from a rise in temperatures.',
                                 30: 'It may be possible to develop crops that require less water.',
                                 31: 'Plants grow faster in sunlight than in shade.',
                                 32: 'Phytochromes change their state at the same speed day and night.'}},
                  {'label': 'Questions 33–37 • Matching Paragraphs',
                   'type': 'combo',
                   'choices': ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H'],
                   'intro': 'The Reading Passage has eight sections, A–H. Which section contains the following '
                            'information? Write the correct letter, A–H.',
                   'questions': {33: 'mention of specialists who can make use of the research findings',
                                 34: 'a reference to a potential benefit of the research findings',
                                 35: 'scientific support for a traditional saying',
                                 36: 'a reference to people traditionally making plans based on plant behaviour',
                                 37: 'a reference to where the research has been reported'}},
                  {'label': 'Questions 38–40 • Sentence Completion (NO MORE THAN TWO WORDS)',
                   'type': 'entry',
                   'intro': 'Complete the sentences below. Choose NO MORE THAN TWO WORDS from the passage for each '
                            'answer.',
                   'questions': {38: 'Daffodils are likely to flower early in response to ____ weather.',
                                 39: 'If ash trees come into leaf before oak trees, the weather in ____ will probably '
                                     'be wet.',
                                 40: 'The research was carried out using a particular species of ____.'}}]}}

class IELTSReadingApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("IELTS Reading – Mock Test 16 Test 3")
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
        tk.Label(bar, text="Mock Test 16 Test 3", bg=BAR_BG, fg="#555", font=("Segoe UI", 10)).pack(side="left", padx=4)

        self.timer_lbl = tk.Label(bar, text="60:00", bg=BAR_BG, font=("Segoe UI", 12, "bold"))
        self.timer_lbl.pack(side="right", padx=14)


    def _main_area(self):
        pw = tk.PanedWindow(self, orient="horizontal", bg=PRIMARY_BG, sashwidth=6)
        pw.pack(fill="both", expand=True)

        self.left = tk.Frame(pw, bg=PRIMARY_BG)
        pw.add(self.left, minsize=540)

        self.passage_title = tk.Label(
            self.left,
            text="",
            bg=PRIMARY_BG,
            font=("Segoe UI", 14, "bold"),
            wraplength=760,
            justify="left",
            anchor="w",
        )
        self.passage_title.pack(anchor="w", fill="x", padx=16, pady=(8, 4))
        self.left.bind("<Configure>", lambda e: self.passage_title.config(wraplength=max(300, e.width - 32)))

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
                qnums = sorted(section["questions"].keys())
                if qnums and qnums[0] == 6:
                    self._q_block_warships_summary(section)
                elif qnums and qnums[0] == 20:
                    self._q_block_archaeology_summary(section)
                elif qnums and qnums[0] == 38:
                    self._q_block_plant_sentence_completion(section)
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
                if qnums and qnums[0] in (14, 33):
                    self._q_block_matching_paragraphs_table(section)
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

    def _q_block_warships_summary(self, section):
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
            text="Warships and merchant ships",
            bg=PANEL_BG,
            font=("Segoe UI", 11, "bold"),
            wraplength=560,
            justify="left",
        ).pack(anchor="w", padx=32, pady=(2, 8))

        self._inline_gap_text([
            "Warships were designed so that they were ", 6, " and moved quickly. A battering ram made of ",
            7, " was included in the design for attacking enemy ships. Warships, such as the “trireme”, had rowers on three different ",
            8, "."
        ], padx=32, height=6)

        self._inline_gap_text([
            "Unlike warships, merchant ships had a broad ", 9, " that lay far below the surface of the sea. Merchant ships had both square and ",
            10, " sails. On merchant ships and warships, ", 11, " was used to keep rowers in time."
        ], padx=32, height=6)

        self._inline_gap_text([
            "Quantities of agricultural goods such as ", 12, " were transported by merchant ships to two main ports in Italy. The ships were pulled to the shore by ",
            13, "."
        ], padx=32, height=4)

    def _q_block_archaeology_summary(self, section):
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
            text="Interesting finds at an archaeological site",
            bg=PANEL_BG,
            font=("Segoe UI", 11, "bold"),
            wraplength=560,
            justify="left",
        ).pack(anchor="w", padx=32, pady=(2, 8))

        self._inline_gap_text([
            "Organic materials have little protection against ", 20, ", which means that they decay relatively quickly."
        ], padx=32, height=3)

        self._inline_gap_text([
            "In the past, there were trade routes through these mountains and ", 21,
            " gathered there in the summer months. They gathered there to avoid being attacked by ",
            22, " on lower ground."
        ], padx=32, height=5)

    def _q_block_plant_sentence_completion(self, section):
        tk.Label(
            self.inner,
            text="Complete the sentences below. Choose NO MORE THAN TWO WORDS from the passage for each answer.",
            bg=PANEL_BG,
            wraplength=560,
            justify="left",
            font=("Segoe UI", 10),
        ).pack(anchor="w", padx=32, pady=(0, 8))

        for q, prompt in section["questions"].items():
            self._q_block_entry(q, prompt)

    def _q_block_matching_paragraphs_table(self, section):
        """Table layout like the listening map questions."""
        tk.Label(
            self.inner,
            text="The Reading Passage has eight sections, A–H. Which section contains the following information?",
            bg=PANEL_BG,
            wraplength=560,
            justify="left",
            font=("Segoe UI", 10),
        ).pack(anchor="w", padx=32, pady=(0, 2))

        tk.Label(
            self.inner,
            text="Write the correct letter, A–H.",
            bg=PANEL_BG,
            wraplength=560,
            justify="left",
            font=("Segoe UI", 10, "italic"),
        ).pack(anchor="w", padx=32, pady=(0, 10))

        table = tk.Frame(self.inner, bg="#c7c7c7")
        table.pack(fill="x", padx=32, pady=(0, 12))

        cell_bg = "#ffffff"
        header_bg = "#eeeeee"
        choices = section.get("choices", [])

        tk.Label(
            table,
            text="Information",
            bg=header_bg,
            fg="#000000",
            width=44,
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
        text = text.replace("’", "'")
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
        grouped_questions = set()

        for qnums, correct_letters in ORDERLESS_ANSWER_GROUPS.items():
            grouped_questions.update(qnums)
            user_items = [(q, str(flat.get(q, "")).strip()) for q in qnums]
            user_letters = [value.upper() for _q, value in user_items if value]
            checked += len(user_letters)
            correct_set = set(str(letter).strip().upper() for letter in correct_letters)
            group_ok = len(user_letters) == len(qnums) and set(user_letters) == correct_set
            if group_ok:
                correct += len(qnums)
            else:
                correct_group = " / ".join(str(letter) for letter in correct_letters)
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
