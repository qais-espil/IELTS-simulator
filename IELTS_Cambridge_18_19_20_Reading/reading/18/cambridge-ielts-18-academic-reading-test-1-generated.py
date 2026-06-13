# -*- coding: utf-8 -*-
import re
import tkinter as tk
from tkinter import ttk, messagebox

# ------------------------------------------------------------
# IELTS Reading Simulation - Cambridge IELTS 18 Academic Reading Test 1
# ------------------------------------------------------------
# Generated from scripting source: scripting/18/cambridge-ielts-18-academic-reading-test-1.json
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

TEST_DATA = {1: {'title': 'Urban farming',
     'passage': 'In Paris, urban farmers are trying a soil-free approach to agriculture that uses less '
                'space and fewer resources. Could it help cities face the threats to our food '
                'supplies?\n'
                'On top of a striking new exhibition hall in southern Paris, the world’s largest urban '
                'rooftop farm has started to bear fruit. Strawberries that are small, intensely '
                'flavoured and resplendently red sprout abundantly from large plastic tubes. Peer '
                'inside and you see the tubes are completely hollow, the roots of dozens of strawberry '
                'plants dangling down inside them. From identical vertical tubes nearby burst row upon '
                'row of lettuces; near those are aromatic herbs, such as basil, sage and peppermint. '
                'Opposite, in narrow, horizontal trays packed not with soil but with coconut fibre, '
                'grow cherry tomatoes, shiny aubergines and brightly coloured chards.\n'
                'Pascal Hardy, an engineer and sustainable development consultant, began experimenting '
                'with vertical farming and aeroponic growing towers- as the soil-free plastic tubes are '
                'known – on his Paris apartment block roof five years ago. The urban rooftop space '
                'above the exhibition hall is somewhat bigger: 14,000 square metres and almost exactly '
                'the size of a couple of football pitches. Already, the team of young urban farmers who '
                'tend it have picked, in one day, 3,000 lettuces and 150 punnets of strawberries. When '
                'the remaining two thirds of the vast open area are in production, 20 staff will '
                'harvest up to 1,000 kg of perhaps 35 different varieties of fruit and vegetables, '
                'every day. ‘We’re not ever, obviously, going to feed the whole city this way,’ '
                'cautions Hardy. ‘In the urban environment you’re working with very significant '
                'practical constraints, clearly, on what you can do and where. But if enough unused '
                'space can be developed like this, there’s no reason why you shouldn’t eventually '
                'target maybe between 5% and 10% of consumption.’\n'
                'Perhaps most significantly, however, this is a real-life showcase for the work of '
                'Hardy’s flourishing urban agriculture consultancy, Agripolis, which is currently '
                'fielding enquiries from around the world to design, build and equip a new breed of '
                'soil-free inner-city farm. ‘The method’s advantages are many,’ he says. ‘First, I '
                'don’t much like the fact that most of the fruit and vegetables we eat have been '
                'treated with something like 17 different pesticides, or that the intensive farming '
                'techniques that produced them are such huge generators of greenhouse gases. I don’t '
                'much like the fact, either, that they’ve travelled an average of 2,000 refrigerated '
                'kilometres to my plate, that their quality is so poor, because the varieties are '
                'selected for their capacity to withstand such substantial journeys, or that 80% of the '
                'price I pay goes to wholesalers and transport companies, not the producers.’\n'
                'Produce grown using this soil-free method, on the other hand- which relies solely on a '
                'small quantity of water, enriched with organic nutrients, pumped around a closed '
                'circuit of pipes, towers and trays- is ‘produced up here, and sold locally, just down '
                'there. It barely travels at all,’ Hardy says. ‘You can select crop varieties for their '
                'flavour, not their resistance to the transport and storage chain, and you can pick '
                'them when they’re really at their best, and not before.’ No soil is exhausted, and the '
                'water that gently showers the plants’ roots every 12 minutes is recycled, so the '
                'method uses 90% less water than a classic intensive farm for the same yield.\n'
                'Urban farming is not, of course, a new phenomenon. Inner-city agriculture is booming '
                'from Shanghai to Detroit and Tokyo to Bangkok. Strawberries are being grown in disused '
                'shipping containers, mushrooms in underground carparks. Aeroponic farming, he says, is '
                '‘virtuous’. The equipment weighs little, can be installed on almost any flat surface '
                'and is cheap to buy: roughly €100 to €150 per square metre. It is cheap to run, too, '
                'consuming a tiny fraction of the electricity used by some techniques.\n'
                'Produce grown this way typically sells at prices that, while generally higher than '
                'those of classic intensive agriculture, are lower than soil-based organic growers. '
                'There are limits to what farmers can grow this way, of course, and much of the produce '
                'is suited to the summer months. ‘Root vegetables we cannot do, at least not yet,’ he '
                'says. ‘Radishes are OK, but carrots, potatoes, that kind of thing- the roots are '
                'simply too long. Fruit trees are obviously not an option. And beans tend to take up a '
                'lot of space for not much return.’ Nevertheless, urban farming of the kind being '
                'practised in Paris is one part of a bigger and fast-changing picture that is bringing '
                'food production closer to our lives.',
     'qrange': (1, 13),
     'sections': [{'label': 'Questions 1-3 - Completion',
                   'type': 'entry',
                   'intro': 'Questions 1-3\n'
                            'Complete the sentences below.\n'
                            'Choose\n'
                            'NO MORE THAN TWO WORDS ANDIOR A NUMBER\n'
                            'from the passage for each answer.\n'
                            'Write your answers in boxes on your answer sheet.\n'
                            'Urban farming in Paris\n'
                            'Vertical tubes are used to grow strawberries,',
                   'questions': {1: 'age for each answer. Write your answers in boxes on your answer '
                                    'sheet. Urban farming in Paris Vertical tubes are used to grow '
                                    'strawberries, ____ and herbs. There will eventually be a daily '
                                    'harvest of as much as',
                                 2: 'and herbs. There will eventually be a daily harvest of as much as '
                                    '____ in weight of fruit and vegetables. It may be possible that '
                                    'the farm’s produce will account for as much as 10% of the city’s',
                                 3: 'in weight of fruit and vegetables. It may be possible that the '
                                    'farm’s produce will account for as much as 10% of the city’s ____ '
                                    'overall.'}},
                  {'label': 'Questions 4-7 - Completion',
                   'type': 'entry',
                   'intro': 'Questions 4-7\n'
                            'Complete the table below.\n'
                            'Choose\n'
                            'ONE WORD ONLY\n'
                            'from the passage for each answer.\n'
                            'Write your answers in boxes on your answer sheet.\n'
                            'Intensive farming versus aeroponic urban farming\n'
                            'Growth\n'
                            'Selection\n'
                            'Sale\n'
                            'Intensive farming\n'
                            'wide range of',
                   'questions': {4: 'swers in boxes on your answer sheet. Intensive farming versus '
                                    'aeroponic urban farming Growth Selection Sale Intensive farming '
                                    'wide range of ____ used techniques pollute air quality not good '
                                    'varieties of fruit and vegetables chosen that can survive long',
                                 5: 'used techniques pollute air quality not good varieties of fruit '
                                    'and vegetables chosen that can survive long ____',
                                 6: '____ receive very little of overall income Aeroponic urban farming '
                                    'no soil used nutrients added to water, which is recycled produce '
                                    'chosen because of its',
                                 7: 'receive very little of overall income Aeroponic urban farming no '
                                    'soil used nutrients added to water, which is recycled produce '
                                    'chosen because of its ____'}},
                  {'label': 'Questions 8-13 - True False Not Given',
                   'type': 'radio',
                   'options': ['TRUE', 'FALSE', 'NOT GIVEN'],
                   'intro': 'Questions 8-13\n'
                            'Do the following statements agree with the information given in the '
                            'Reading Passage?\n'
                            'In boxes on your answer sheet, write\n'
                            'TRUE\n'
                            'if the statement agrees with the information\n'
                            'FALSE\n'
                            'if the statement contradicts the information\n'
                            'NOT\n'
                            'GIVEN\n'
                            'if there is no information on this',
                   'questions': {8: 'Urban farming can take place above or below ground.',
                                 9: 'Some of the equipment used in aeroponic farming can be made by '
                                    'hand.',
                                 10: 'Urban farming relies more on electricity than some other types of '
                                     'farming.',
                                 11: 'Fruit and vegetables grown on an aeroponic urban farm are cheaper '
                                     'than traditionally grown organic produce.',
                                 12: 'Most produce can be grown on an aeroponic urban farm at any time '
                                     'of the year.',
                                 13: 'Beans take longer to grow on an urban farm than other '
                                     'vegetables.'}}]},
 2: {'title': 'Forest management in Pennsylvania, USA',
     'passage': 'How managing low-quality wood (also known as low-use wood) for bioenergy can encourage '
                'sustainable forest management\n'
                'A\n'
                'A tree’s ‘value’ depends on several factors including its species, size, form, '
                'condition, quality, function, and accessibility, and depends on the management goals '
                'for a given forest. The same tree can be valued very differently by each person who '
                'looks at it. A large, straight black cherry tree has high value as timber to be cut '
                'into logs or made into furniture, but for a landowner more interested in wildlife '
                'habitat, the real value of that stem (or trunk) may be the food it provides to '
                'animals. Likewise, if the tree suffers from black knot disease, its value for timber '
                'decreases, but to a woodworker interested in making bowls, it brings an opportunity '
                'for a unique and beautiful piece of art.\n'
                'B\n'
                'In the past, Pennsylvania landowners were solely interested in the value of their '
                'trees as high-quality timber. The norm was to remove the stems of highest quality and '
                'leave behind poorly formed trees that were not as well suited to the site where they '
                'grew. This practice, called ‘high-grading’, has left a legacy of ‘low-use wood’ in the '
                'forests. Some people even call these ‘junk trees’, and they are abundant in '
                'Pennsylvania. These trees have lower economic value for traditional timber markets, '
                'compete for growth with higher-value trees, shade out desirable regeneration and '
                'decrease the health of a stand leaving it more vulnerable to poor weather and disease. '
                'Management that specifically targets low-use wood can help landowners manage these '
                'forest health issues, and wood energy markets help promote this.\n'
                'C\n'
                'Wood energy markets can accept less expensive wood material of lower quality than '
                'would be suitable for traditional timber markets. Most wood used for energy in '
                'Pennsylvania is used to produce heat or electricity through combustion. Many schools '
                'and hospitals use wood boiler systems to heat and power their facilities, many homes '
                'are primarily heated with wood, and some coal plants incorporate wood into their coal '
                'streams to produce electricity. Wood can also be gasified for electrical generation '
                'and can even be made into liquid fuels like ethanol and gasoline for lorries and cars. '
                'All these products are made primarily from low-use wood. Several tree- and '
                'plant-cutting approaches, which could greatly improve the long-term quality of a '
                'forest, focus strongly or solely on the use of wood for those markets.\n'
                'D\n'
                'One such approach is called a Timber Stand Improvement (TSI) Cut. In a TSI Cut, really '
                'poor-quality tree and plant material is cut down to allow more space, light, and other '
                'resources to the highest-valued stems that remain. Removing invasive plants might be '
                'another primary goal of a TSI Cut. The stems that are left behind might then grow in '
                'size and develop more foliage and larger crowns or tops that produce more coverage for '
                'wildlife; they have a better chance to regenerate in a less crowded environment. TSI '
                'Cuts can be tailored to one farmer’s specific management goals for his or her land.\n'
                'E\n'
                'Another approach that might yield a high amount of low-use wood is a Salvage Cut. With '
                'the many pests and pathogens visiting forests including hemlock wooly adelgid, Asian '
                'longhomed beetle, emerald ash borer, and gypsy moth, to name just a few, it is '
                'important to remember that those working in the forests can help ease these issues '
                'through cutting procedures. These types of cut reduce the number of sick trees and '
                'seek to manage the future spread of a pest problem. They leave vigorous trees that '
                'have stayed healthy enough to survive the outbreak.\n'
                'F\n'
                'A Shelterwood Cut, which only takes place in a mature forest that has already been '
                'thinned several times, involves removing all the mature trees when other seedlings '
                'have become established. This then allows the forester to decide which tree species '
                'are regenerated. It leaves a young forest where all trees are at a similar point in '
                'their growth. It can also be used to develop a two-tier forest so that there are two '
                'harvests and the money that comes in is spread out over a decade or more.\n'
                'G\n'
                'Thinnings and dense and dead wood removal for fire prevention also center on the '
                'production of low-use wood. However, it is important to remember that some retention '
                'of what many would classify as low-use wood is very important. The tops of trees that '
                'have been cut down should be left on the site so that their nutrients cycle back into '
                'the soil. In addition, trees with many cavities are extremely important habitats for '
                'insect predators like woodpeckers, bats and small mammals. They help control problem '
                'insects and increase the health and resilience of the forest. It is also important to '
                'remember that not all small trees are low-use. For example, many species like hawthorn '
                'provide food for wildlife. Finally, rare species of trees in a forest should also stay '
                'behind as they add to its structural diversity.\n'
                '—————\n'
                '*Stand – An area covered with trees that have common features (e.g. size)',
     'qrange': (14, 26),
     'sections': [{'label': 'Questions 14-18 - Matching',
                   'type': 'combo',
                   'choices': ['A', 'B', 'C', 'D', 'E', 'F', 'G'],
                   'intro': 'Questions 14-18\n'
                            'The Reading Passage has seven paragraphs,\n'
                            'A-G\n'
                            '.\n'
                            'Which paragraph contains the following information?\n'
                            'Write the correct letter,\n'
                            'A-G\n'
                            ', in boxes on your answer sheet.\n'
                            'NB\n'
                            'You may use any letter more than once.\n'
                            'A\n'
                            'B\n'
                            'C\n'
                            'D\n'
                            'E\n'
                            'F\n'
                            'G',
                   'questions': {14: 'bad outcomes for a forest when people focus only on its financial '
                                     'reward',
                                 15: 'reference to the aspects of any tree that contribute to its worth',
                                 16: 'mention of the potential use of wood to help run vehicles',
                                 17: 'examples of insects that attack trees',
                                 18: 'aan alternative name for trees that produce low-use wood'}},
                  {'label': 'Questions 19-21 - Matching',
                   'type': 'combo',
                   'choices': ['A', 'B', 'C', 'D'],
                   'intro': 'Questions 19-21\n'
                            'Look at the following purposes and the list of timber cuts below.\n'
                            'Match each purpose with the correct timber cut,\n'
                            ',\n'
                            'or\n'
                            '.\n'
                            'Write the correct letter,\n'
                            ',\n'
                            'or\n'
                            ', in boxes on your answer sheet.\n'
                            'NB\n'
                            'You may use any letter more than once.\n'
                            'List of Timber Cuts\n'
                            'a TSI Cut\n'
                            'a Salvage Cut\n'
                            'a Shelterwood Cut\n'
                            'List\n'
                            'A  ,\n'
                            'B  or\n'
                            'C  .',
                   'questions': {19: 'to remove trees that are diseased',
                                 20: 'to generate income across a number of years',
                                 21: 'to create a forest whose trees are close in age'}},
                  {'label': 'Questions 22-26 - Completion',
                   'type': 'entry',
                   'intro': 'Questions 22-26\n'
                            'Complete the sentences below.\n'
                            'Choose\n'
                            'ONE WORD ONLY\n'
                            'from the passage for each answer.\n'
                            'Write your answers in boxes on your answer sheet.\n'
                            'Some dead wood is removed to avoid the possibility of',
                   'questions': {22: 'Y from the passage for each answer. Write your answers in boxes '
                                     'on your answer sheet. Some dead wood is removed to avoid the '
                                     'possibility of ____ . The',
                                 23: '_ . The ____ from the tops of cut trees can help improve soil '
                                     'quality. Some damaged trees should be left, as their',
                                 24: '_ from the tops of cut trees can help improve soil quality. Some '
                                     'damaged trees should be left, as their ____ provide habitats for '
                                     'a range of creatures. Some trees that are small, such as',
                                 25: '_ provide habitats for a range of creatures. Some trees that are '
                                     'small, such as ____ , are a source of food for animals and '
                                     'insects. Any trees that are',
                                 26: '_ , are a source of food for animals and insects. Any trees that '
                                     'are ____ should be left to grow, as they add to the variety of '
                                     'species in the forest.'}}]},
 3: {'title': 'Conquering Earth’s space junk problem',
     'passage': 'Satellites, rocket shards and collision debris are creating major traffic risks in '
                'orbit around the planet. Researchers are working to reduce these threats\n'
                'A\n'
                'Last year, commercial companies, military and civil departments and amateurs sent more '
                'than 400 satellites into orbit, over four times the yearly average in the previous '
                'decade. Numbers could rise even more sharply if leading space companies follow through '
                'on plans to deploy hundreds to thousands of large constellations of satellites to '
                'space in the next few years.\n'
                'All that traffic can lead to disaster. Ten years ago, a US commercial Iridium '
                'satellite smashed into an inactive Russian communications satellite called '
                'Cosmos-2251, creating thousands of new pieces of space shrapnel that now threaten '
                'other satellites in low Earth orbit – the zone stretching up to 2,000 kilometres in '
                'altitude. Altogether, there are roughly 20,000 human-made objects in orbit, from '
                'working satellites to small rocket pieces. And satellite operators can’t steer away '
                'from every potential crash, because each move consumes time and fuel that could '
                'otherwise be used for the spacecraft’s main job.\n'
                'B\n'
                'Concern about space junk goes back to the beginning of the satellite era, but the '
                'number of objects in orbit is rising so rapidly that researchers are investigating new '
                'ways of attacking the problem. Several teams are trying to improve methods for '
                'assessing what is in orbit, so that satellite operators can work more efficiently in '
                'ever-more-crowded space. Some researchers are now starting to compile a massive data '
                'set that includes the best possible information on where everything is in orbit. '
                'Others are developing taxonomies of space – working on measuring properties such as '
                'the shape and size of an object, so that satellite operators know how much to worry '
                'about what’s coming their way.\n'
                'The alternative, many say, is unthinkable. Just a few uncontrolled space crashes could '
                'generate enough debris to set off a runaway cascade of fragments, rendering near-Earth '
                'space unusable. ‘If we go on like this, we will reach a point of no return,’ says '
                'Carolin Frueh, an astrodynamical researcher at Purdue University in West Lafayette, '
                'Indiana.\n'
                'C\n'
                'Even as our ability to monitor space objects increases, so too does the total number '
                'of items in orbit. That means companies, governments and other players in space are '
                'collaborating in new ways to avoid a shared threat. International groups such as the '
                'Inter-Agency Space Debris Coordination Committee have developed guidelines on space '
                'sustainability. Those include inactivating satellites at the end of their useful life '
                'by venting pressurised materials or leftover fuel that might lead to explosions. The '
                'intergovernmental groups also advise lowering satellites deep enough into the '
                'atmosphere that they will burn up or disintegrate within 25 years. But so far, only '
                'about half of all missions have abided by this 25-year goal, says Holger Krag, head of '
                'the European Space Agency’s space-debris office in Darmstadt, Germany. Operators of '
                'the planned large constellations of satellites say they will be responsible stewards '
                'in their enterprises in space, but Krag worries that problems could increase, despite '
                'their best intentions. ‘What happens to those that fail or go bankrupt?’ he asks. They '
                'are probably not going to spend money to remove their satellites from space.’\n'
                'D\n'
                'In theory, given the vastness of space, satellite operators should have plenty of room '
                'for all these missions to fly safely without ever nearing another object. So some '
                'scientists are tackling the problem of space junk by trying to find out where all the '
                'debris is to a high degree of precision. That would alleviate the need for many of the '
                'unnecessary manoeuvres that are carried out to avoid potential collisions. ‘If you '
                'knew precisely where everything was, you would almost never have a problem,’ says '
                'Marlon Sorge, a space-debris specialist at the Aerospace Corporation in El Segundo, '
                'California.\n'
                'E\n'
                'The field is called space traffic management, because it’s similar to managing traffic '
                'on the roads or in the air. Think about a busy day at an airport, says Moriba Jah, an '
                'astrodynamicist at the University of Texas at Austin: planes line up in the sky, '
                'landing and taking off close to one another in a carefully choreographed routine. '
                'Air-traffic controllers know the location of the planes down to one metre in accuracy. '
                'The same can’t be said for space debris. Not all objects in orbit are known, and even '
                'those included in databases are not tracked consistently.\n'
                'F\n'
                'An additional problem is that there is no authoritative catalogue that accurately '
                'lists the orbits of all known space debris. Jah illustrates this with a web-based '
                'database that he has developed. It draws on several sources, such as catalogues '
                'maintained by the US and Russian governments, to visualise where objects are in space. '
                'When he types in an identifier for a particular space object, the database draws a '
                'purple line to designate its orbit. Only this doesn’t quite work for a number of '
                'objects, such as a Russian rocket body designated in the database as object number '
                '32280. When Jah enters that number, the database draws two purple lines: the US and '
                'Russian sources contain two completely different orbits for the same object. Jah says '
                'that it is almost impossible to tell which is correct, unless a third source of '
                'information made it possible to cross-correlate.\n'
                'Jah describes himself as a space environmentalist: ‘I want to make space a place that '
                'is safe to operate, that is free and useful for generations to come.’ Until that '
                'happens, he argues, the space community will continue devolving into a tragedy in '
                'which all spaceflight operators are polluting a common resource.',
     'qrange': (27, 40),
     'sections': [{'label': 'Questions 27-31 - Matching',
                   'type': 'combo',
                   'choices': ['A', 'B', 'C', 'D', 'E', 'F'],
                   'intro': 'Questions 27-31\n'
                            'The Reading Passage has six sections,\n'
                            'A-F\n'
                            '.\n'
                            'Which section contains the following information?\n'
                            'Write the correct letter,\n'
                            'A-F\n'
                            ', in boxes on your answer sheet.\n'
                            'A\n'
                            'B\n'
                            'C\n'
                            'D\n'
                            'E\n'
                            'F',
                   'questions': {27: 'a reference to the cooperation that takes place to try and '
                                     'minimise risk',
                                 28: 'an explanation of a person’s aims',
                                 29: 'a description of a major collision that occurred in space',
                                 30: 'a comparison between tracking objects in space and the efficiency '
                                     'of a transportation system',
                                 31: 'a reference to efforts to classify space junk'}},
                  {'label': 'Questions 32-35 - Completion',
                   'type': 'entry',
                   'intro': 'Questions 32-35\n'
                            'Complete the summary below.\n'
                            'Choose\n'
                            'ONE WORD ONLY\n'
                            'from the passage for each answer.\n'
                            'Write your answers in boxes on your answer sheet.\n'
                            'The Inter-Agency Space Debris Coordination Committee\n'
                            'The committee gives advice on how the',
                   'questions': {32: 'rite your answers in boxes on your answer sheet. The Inter-Agency '
                                     'Space Debris Coordination Committee The committee gives advice on '
                                     'how the ____ of space can be achieved. The committee advises that '
                                     'when satellites are no longer active, any unused',
                                 33: '_ of space can be achieved. The committee advises that when '
                                     'satellites are no longer active, any unused ____ or pressurised '
                                     'material that could cause',
                                 34: '_ or pressurised material that could cause ____ should be '
                                     'removed. Although operators of large satellite constellations '
                                     'accept that they have obligations as stewards of space, Holger '
                                     'Krag points out that the operators that become',
                                 35: '_ should be removed. Although operators of large satellite '
                                     'constellations accept that they have obligations as stewards of '
                                     'space, Holger Krag points out that the operators that become ____ '
                                     'are unlikely to prioritise removing their satellites from '
                                     'space.'}},
                  {'label': 'Questions 36-40 - Matching',
                   'type': 'combo',
                   'choices': ['A', 'B', 'C', 'D'],
                   'intro': 'Questions 36-40\n'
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
                            'Carolin Frueh\n'
                            'Holger Krag\n'
                            'Marlon Sorge\n'
                            'Moriba Jah\n'
                            'List\n'
                            'A  ,\n'
                            'B  ,\n'
                            'C  or\n'
                            'D  .',
                   'questions': {36: 'Knowing the exact location of space junk would help prevent any '
                                     'possible danger.',
                                 37: 'Space should be available to everyone and should be preserved for '
                                     'the future.',
                                 38: 'A recommendation regarding satellites is widely ignored.',
                                 39: 'There is conflicting information about where some satellites are '
                                     'in space.',
                                 40: 'There is a risk we will not be able to undo the damage that '
                                     'occurs in space.'}}]}}


class IELTSReadingApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("IELTS Reading - Cambridge IELTS 18 Academic Reading Test 1")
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
        tk.Label(bar, text="Cambridge IELTS 18 Academic Reading Test 1", bg=BAR_BG, fg="#555", font=("Segoe UI", 10)).pack(side="left", padx=4)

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



