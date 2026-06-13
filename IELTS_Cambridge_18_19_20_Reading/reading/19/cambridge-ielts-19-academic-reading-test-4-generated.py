# -*- coding: utf-8 -*-
import re
import tkinter as tk
from tkinter import ttk, messagebox

# ------------------------------------------------------------
# IELTS Reading Simulation - Cambridge IELTS 19 Academic Reading Test 4
# ------------------------------------------------------------
# Generated from scripting source: scripting/19/cambridge-ielts-19-academic-reading-test-4.json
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

TEST_DATA = {1: {'title': 'The impact of climate change on butterflies in Britain',
     'passage': 'According to conservationists, populations of around two thirds of butterfly species '
                'have declined in Britain over the past 40 years. If this trend continues, it might '
                'have unpredictable knock-on effects for other species in the ecosystem. Butterfly eggs '
                'develop into caterpillars and these insects, which are the second stage in a new '
                'butterfly’s lifecycle, consume vast quantities of plant material, and in turn act as '
                'prey for birds as well as bats and other small mammals. Only by arming themselves with '
                'an understanding of why butterfly numbers are down can conservationists hope to halt '
                'or reverse the decline.\n'
                'Butterflies prefer outdoor conditions to be ‘just right’, which means neither too hot '
                'nor too cold. Under the conditions of climate change, the temperature at any given '
                'time in summer is generally getting warmer, leaving butterflies with the challenge of '
                'how to deal with this. One of the main ways in which species are ensuring conditions '
                'suit them is by changing the time of year at which they are active and reproduce. '
                'Scientists refer to the timing of such lifecycle events as ‘phenology’, so when an '
                'animal or plant starts to do something earlier in the year than it usually does, it is '
                'said to be ‘advancing its phenology’.\n'
                'These advances have been observed already in a wide range of butterflies – indeed, '
                'most species are advancing their phenology to some extent. In Britain, as the average '
                'spring temperature has increased by roughly 0.5°C over the past 20 years, species have '
                'advanced by between three days and a week on average, to keep in line with cooler '
                'temperatures. Is this a sign that butterflies are well equipped to cope with climate '
                'change, and readily adjust to new temperatures? Or are these populations under stress, '
                'being dragged along unwillingly by unnaturally fast changes? The answer is still '
                'unknown, but a new study is seeking to answer these questions.\n'
                'First, the researchers pulled together data from millions of records that had been '
                'submitted by butterfly enthusiasts-people who spend their free time observing the '
                'activities of different species. This provided information on 130 species of '
                'butterflies in Great Britain every year for a 20-year period. They then estimated the '
                'abundance and distribution of each species across this time, along with how far north '
                'in the country they had moved. The data also, crucially, allowed researchers to '
                'estimate subtle changes in what time of the year each species was changing into an '
                'adult butterfly.\n'
                'Analyzing the trends in each variable, the researchers discovered that species with '
                'more flexible lifecycles were more likely to be able to benefit from an earlier '
                'emergence driven by climate change. Some species are able to go from caterpillar to '
                'butterfly twice or more per year, so that the individual butterflies you see flying in '
                'the spring are the grandchildren or great-grandchildren of the individuals seen a year '
                'previously.\n'
                'Among these species, researchers observed that those which have been advancing their '
                'phenology the most over the 20-year study period also had the most positive trends in '
                'abundance, distribution and northwards extent. For these species, such as Britain’s '
                'tiniest butterfly, the dainty Small Blue, whose colonies are up to a hundred strong, '
                'some develop into butterflies early in spring, allowing their summer generations to '
                'complete another reproductive cycle by autumn so that more population growth occurs.\n'
                'Other species, however, are less flexible and restricted to a single reproductive '
                'cycle per year. For these species, there was no evidence of any benefit to emerging '
                'earlier. Indeed, worryingly, it was found that the species in this group that '
                'specialize in very specific habitat types, often related to the caterpillar’s '
                'preferred diet, actually tended to be most at harm from advancing phenology. The '
                'beautiful High Brown Fritillary, often described as Britain’s most endangered '
                'butterfly, is in this group. It is found only in coppiced woodland and limestone '
                'pavement habitats. It is also a single-generation butterfly that has advanced its '
                'phenology. This suggests that climate change, while undoubtedly not the sole cause, '
                'might have played a part in the downfall of this species.\n'
                'All is not lost, however. Many of Britain’s single-generation species show the '
                'capacity, in continental Europe, to add a second generation in years that are '
                'sufficiently warm. Therefore, as the climate continues to warm, species like the '
                'Silver-studded Blue might be able to switch to multiple generations in the UK as well, '
                'and so begin to extract benefits from the additional warmth, potentially leading to '
                'population increases.\n'
                'More immediately, conservationists can arm themselves with all this knowledge to spot '
                'the warning signs of species that may be at risk. The White Admiral of southern '
                'England, a much sought-after butterfly, experienced a significant increase in numbers '
                'from the 1920s but has shown a considerable decline in the past 20 years. This may be '
                'because the caterpillar exists solely on a diet of a plant called honeysuckle. But it '
                'is also likely to be due to climate change.',
     'qrange': (1, 13),
     'sections': [{'label': 'Questions 1-6 - True False Not Given',
                   'type': 'radio',
                   'options': ['TRUE', 'FALSE', 'NOT GIVEN'],
                   'intro': 'Questions 1-6\n'
                            'Do the following statements agree with the information given in Reading '
                            'Passage?\n'
                            'In boxes on your answer sheet, write\n'
                            'TRUE\n'
                            'if the statement agrees with the information\n'
                            'FALSE\n'
                            'if the statement contradicts the information\n'
                            'NOT GIVEN\n'
                            'if there is no information on this',
                   'questions': {1: 'Forty years ago, there were fewer butterflies in Britain than at '
                                    'present.',
                                 2: 'Caterpillars are eaten by a number of different predators.',
                                 3: '‘Phenology’ is a term used to describe a creature’s ability to '
                                    'alter the location of a lifecycle event.',
                                 4: 'Some species of butterfly have a reduced lifespan due to spring '
                                    'temperature increases.',
                                 5: 'There is a clear reason for the adaptations that butterflies are '
                                    'making to climate change.',
                                 6: 'The data used in the study was taken from the work of amateur '
                                    'butterfly watchers.'}},
                  {'label': 'Questions 7-13 - Completion',
                   'type': 'entry',
                   'intro': 'Questions 7-13\n'
                            'Complete the notes below.\n'
                            'Choose ONE WORD ONLY from the passage for each answer.\n'
                            'Write your answers in boxes on your answer sheet.\n'
                            'The Small Blue\n'
                            '* lives in large',
                   'questions': {7: 'w. Choose ONE WORD ONLY from the passage for each answer. Write '
                                    'your answers in boxes on your answer sheet. The Small Blue * lives '
                                    'in large ____ * first appears at the start of',
                                 8: '* first appears at the start of ____ * completes more than one '
                                    'reproductive cycle per year The High Brown Fritillary *has one '
                                    'reproductive cycle *is considered to be more',
                                 9: '* completes more than one reproductive cycle per year The High '
                                    'Brown Fritillary *has one reproductive cycle *is considered to be '
                                    'more ____ than other species *its caterpillars occupy a limited '
                                    'range of',
                                 10: 'than other species *its caterpillars occupy a limited range of '
                                     '____ The Silver-studded Blue *is already able to reproduce twice '
                                     'a year in warm areas of',
                                 11: '_ The Silver-studded Blue *is already able to reproduce twice a '
                                     'year in warm areas of ____ The White Admiral *is found in',
                                 12: '_ The White Admiral *is found in ____ areas of England *both '
                                     'climate change and the',
                                 13: '_ areas of England *both climate change and the ____ of the '
                                     'caterpillar are possible reasons for decline'}}]},
 2: {'title': 'Deep-sea Mining',
     'passage': 'Bacteria from the ocean floor can beat superbugs and cancer. But habitats are at risk '
                'from the hunger for marine minerals\n'
                'A\n'
                'When Professor Mat IJpton found that a microbe from a deep-sea sponge was killing '
                'pathogenic bugs in his laboratory, he realised it could be a breakthrough in the fight '
                'against antibiotic-resistant superbugs, which are responsible for thousands of deaths '
                'a year in the UK alone. Further tests confirmed that an antibiotic from the sponge '
                'bacteria, found living more than 700 metres under the sea at the Rockall trough in the '
                'north-east Atlantic, was previously unknown to science, boosting its potential as a '
                'life-saving medicine. But Upton, and other scientists who view the deep ocean and its '
                'wealth of unique and undocumented species as a prospecting ground for new medicines, '
                'fear such potential will be lost in the rush to exploit the deep sea’s equally rich '
                'metal and mineral resources.\n'
                'B\n'
                '‘We’re looking at the bioactive potential of marine resources, to see if there are any '
                'more medicines or drugs down there before we destroy it for ever,’ says Upton, a '
                'medical microbiologist at the University of Plymouth. Ile is among many scientists '
                'urging a halt to deep-sea mining, asking for time to weigh up the pros and cons. ‘In '
                'sustainability terms, this could be a better way of exploiting the economic potential '
                'of the deep sea,’ he argues. Oceanographers using remotely operated vehicles have '
                'spotted many new species. Among them have been sea cucumbers with tails allowing them '
                'to sail along the ocean floor, and a rare ‘Dumbo’octopus, found 3,000 metres under the '
                'Pacific Ocean, off the coast of California. Any one of these could offer lifesaving '
                'potential. Upton estimates it could take up to a decade for a newly discovered '
                'antibiotic to become a medicine but the race towards commercial mining in the ocean '
                'abyss has already begun.\n'
                'C\n'
                'The deep sea contains more nickel, cobalt and rare earth metals than all land reserves '
                'combined, according to the US Geological Survey. Mining corporations argue that '
                'deep-sea exploration could help diversify the supply of metals and point to the fact '
                'that demand for resources such as copper, aluminum, cobalt for electric car batteries '
                'and other metals to power technology and smartphones, is soaring. They say that '
                'deep-sea mining could yield far superior ore to land mining with little, if any, '
                'waste. Different methods of extraction exist, but most involve employing some form of '
                'converted machinery previously used in terrestrial mining to excavate materials from '
                'the sea floor, at depths of up to 6,000 meters, then drawing a seawater slurry, '
                'containing rock and other solid particles, from the sea floor to ships on the surface. '
                'The slurry is then ‘de-watered ’ and transferred to another vessel for shipping. '
                'Extracted seawater is pumped back down and discharged close to the sea floor.\n'
                'D\n'
                'But environmental and legal groups have urged caution, arguing there are potentially '
                'massive and unknown ramifications for the environment and for nearby communities, and '
                'that the global regulatory framework is not yet drafted. ‘Despite arising in the last '
                'half century, the “new global gold rush” of deep-sea mining shares many features with '
                'past resource scrambles -including a general disregard for environmental and social '
                'impacts, and the marginalisation of indigenous peoples and their rights,a paper, '
                'written by Julie Hunter and Julian Aguon, from Blue Ocean Law,and Pradeep Singh, from '
                'the Center for Marine Environmental Sciences, Bremen, argues, ‘flic authors say that '
                'knowledge of the deep seabed remains extremely limited.‘The surface of the Moon, Mars '
                'and even Venus have all been mapped and studied in much greater detail, leading marine '
                'scientists to commonly remark that, with respect to the deep sea, “We don’t yet know '
                'what we need to know”.\n'
                'E\n'
                'Scientific research-including a recent paper in Marine Policy journal has suggested '
                'the deep seabed, and hydrothermal vents, which are created when seawater meets '
                'volcanic magma, have crucial impacts upon biodiversity and the global climate. The '
                'mineral-rich vents and their surrounds are also home to many well-known animals '
                'including crustaceans, tubeworms, clams, slugs, anemones and fish. ‘It is becoming '
                'increasingly clear that deep- sea mining poses a grave threat to these vital seabed '
                'functions,’ the paper says. ‘Extraction methods would produce large sediment plumes '
                'and involve the discharge of waste back into the ocean, significantly disturbing '
                'seafloor environments,’ the paper continues.‘On deep sea vents, scientists are clear,’ '
                'says Dr Jon Copley of the National Oceanography Centre, Southampton: ‘We don’t want '
                'mining on them.’\n'
                'F\n'
                'The oceans occupy around 70% of the planet and arc relatively unexplored, says Mike '
                'Johnston, chief executive of Nautilus, a Canadian underwater exploration company: ‘It '
                'makes sense to explore this untapped potential in an environmentally sustainable way, '
                'instead of continually looking at the fast depleting land resources of the planet to '
                'meet society’s rising needs.’Those leading the global rush to place giant mining '
                'machines thousands of metres below the sea surface say the environmental impacts will '
                'be far lower than on land. But critics say exotic and little-known ecosystems in the '
                'deep oceans could be destroyed and must be protected. ‘Mining will be the greatest '
                'assault on deep-sea ecosystems ever inflicted by humans,’ according to hydrothermal '
                'vent expert Vcrena TunniclifTe, at the University of Victoria in Canada. She argues '
                'that active vents must be off-limits for mining to protect the new knowledge and '
                'biotechnology spin-offs they can deliver, and that strict controls must be in place '
                'elsewhere.',
     'qrange': (14, 26),
     'sections': [{'label': 'Questions 14-17 - Matching',
                   'type': 'combo',
                   'choices': ['A', 'B', 'C', 'D', 'E', 'F'],
                   'intro': 'Questions 14-17\n'
                            'Reading Passage has six paragraphs,\n'
                            'A-F\n'
                            '.\n'
                            'Which paragraph contains the following information?\n'
                            'Write the correct letter,\n'
                            'A-F\n'
                            ', in boxes on your answer sheet.\n'
                            'A\n'
                            'B\n'
                            'C\n'
                            'D\n'
                            'E\n'
                            'F',
                   'questions': {14: 'reference to the rapidly increasing need for one raw material in '
                                     'the transport industry',
                                 15: 'a rough estimate of the area of the Earth covered by the oceans',
                                 16: 'how a particular underwater habitat, where minerals and organisms '
                                     'co-exist, is formed',
                                 17: 'reference to the fact that the countries of the world have yet to '
                                     'agree on rules for the exploration of the seabed'}},
                  {'label': 'Questions 18-23 - Matching',
                   'type': 'combo',
                   'choices': ['A', 'B', 'C', 'D', 'E'],
                   'intro': 'Questions 18-23\n'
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
                            'Professor Mat Upton\n'
                            'Julie Hunter, Julian Aguon and Pradeep Singh\n'
                            'Dr Jon Copley\n'
                            'Mike Johnston\n'
                            'Verena Tunnicliffe\n'
                            'List\n'
                            'A  Professor Mat Upton\n'
                            'B  Julie Hunter, Julian Aguon and Pradeep Singh\n'
                            'C  Dr Jon Copley\n'
                            'D  Mike Johnston\n'
                            'E  Verena Tunnicliffe',
                   'questions': {18: 'A move away from the exploration of heavily mined reserves on '
                                     'land is a good idea.',
                                 19: 'The negative effects of undersea exploration on local areas and '
                                     'their inhabitants are being ignored.',
                                 20: 'There are more worthwhile things to extract from the sea than '
                                     'minerals.',
                                 21: 'No other form of human exploration will have such a destructive '
                                     'impact on marine life as deep-sea mining.',
                                 22: 'More is known about outer space than about what lies beneath the '
                                     'oceans.',
                                 23: 'There is one marine life habitat where experts agree mining '
                                     'should not take place.'}},
                  {'label': 'Questions 24-26 - Completion',
                   'type': 'entry',
                   'intro': 'Questions 24-26\n'
                            'Complete the summary below.\n'
                            'Choose\n'
                            'ONE WORD ONLY\n'
                            'from the passage for each answer.\n'
                            'Write your answers in boxes on your answer sheet.\n'
                            'Mining the sea floor\n'
                            'Mining corporations believe that the mineral resources lying under the sea '
                            'may be superior to those found in the earth. They also say that these can '
                            'be removed without producing much',
                   'questions': {24: 'l resources lying under the sea may be superior to those found in '
                                     'the earth. They also say that these can be removed without '
                                     'producing much ____ . The extraction is often done by adapting '
                                     'the',
                                 25: '_ . The extraction is often done by adapting the ____ that has '
                                     'already been used to work on land. The method of excavation '
                                     'involves removing the seawater from the slurry that is brought up '
                                     'to ships and returning it to the seabed. However, concerned '
                                     'groups strongly believe that',
                                 26: '_ that has already been used to work on land. The method of '
                                     'excavation involves removing the seawater from the slurry that is '
                                     'brought up to ships and returning it to the seabed. However, '
                                     'concerned groups strongly believe that ____ is necessary due to '
                                     'the possible number of unidentified consequences.'}}]},
 3: {'title': 'The Unselfish Gene',
     'passage': 'A psychologist gives his view on how humans became self-centred\n'
                'There has long been a general assumption that human beings are essentially selfish. '
                'We’re apparently ruthless, with strong impulses to compete against each other for '
                'resources and to accumulate power and possessions. If we are kind to one another, it’s '
                'usually because we have ulterior motives. If we are good, it’s only because we have '
                'managed to control and transcend our innate selfishness and brutality.\n'
                'This bleak view of human nature is closely associated with the science writer Richard '
                'Dawkins, whose 1976 book The Selfish Gene became popular because it fitted so well '
                'with-and helped to justify-the competitive and individualistic ethos that was so '
                'prevalent in late 20th-century societies. Like many others, Dawkins justifies his '
                'views with reference to the field of evolutionary psychology. Evolutionary psychology '
                'theorises that present-day human traits developed in prehistoric times, during what is '
                'termed the ‘environment of evolutionary adaptedness’.\n'
                'Prehistory is usually seen as a period of intense competition, when life was such a '
                'brutal battle that only those with traits such as selfishness, aggression and '
                'ruthlessness survived. And because survival depended on access to resources – such as '
                'rivers, forests and animals – there was bound to be conflict between rival groups, '
                'which led to the development of traits such as racism and warfare. This seems logical. '
                'But, in fact, the assumption on which this all rests – that prehistoric life was a '
                'desperate struggle for survival – is false.\n'
                'It’s important to remember that in the prehistoric era, the world was very sparsely '
                'populated. According to some estimates, around 15,000 years ago, the population of '
                'Europe was only 29,000, and the population of the whole world was less than half a '
                'million. Humans at that time were hunter-gatherers: people who lived by hunting wild '
                'animals and collecting wild plants. With such small population densities, it seems '
                'unlikely that prehistoric hunter-gatherer groups had to compete against each other for '
                'resources or had any need to develop ruthlessness and competitiveness, or to go to '
                'war.\n'
                'There is significant evidence to back this notion from contemporary hunter-gatherer '
                'groups, who live in the same way as prehistoric humans did. As the anthropologist '
                'Bruce Knauft has remarked, hunter-gatherers are characterized by ‘extreme political '
                'and sexual egalitarianism’. Knauft has observed that individuals in such groups don’t '
                'accumulate property or possessions and have an ethical obligation to share everything. '
                'They also have methods of preserving egalitarianism by ensuring that disparities of '
                'status don’t arise.\n'
                'The !Kung people of southern Africa, for example, swap arrows before going hunting and '
                'when an animal is killed, the acclaim does not go to the person who fired the arrow, '
                'but to the person the arrow belongs to. And if a person becomes too domineering, the '
                'other members of the group ostracise them, exiling the offender from society. '
                'Typically in such groups, men do not dictate what women do. Women in hunter-gatherer '
                'groups worldwide often benefit from a high level of autonomy, being able to select '
                'their own marriage partners, decide what work they do and work whenever they choose '
                'to. And if a marriage breaks down, they have custody rights over their children.\n'
                'Many anthropologists believe that societies such as the !Kung were normal until a few '
                'thousand years ago, when population growth led to the development of agriculture and a '
                'settled lifestyle. In view of the above, there seems little reason to assume that '
                'traits such as racism, warfare and male domination should have been selected by '
                'evolution-as they would have been of little benefit in the prehistoric era. '
                'Individuals who behaved selfishly and ruthlessly would be less likely to survive, '
                'since they would have been ostracised from their groups.\n'
                'It makes more sense, then, to see traits such as cooperation, egalitarianism, altruism '
                'and peacefulness as innate characteristics of human beings. These were the traits that '
                'were prevalent in human life for tens of thousands of years. So presumably these '
                'traits are still strong in us now.\n'
                'But if prehistoric life wasn’t really as brutal as has often been assumed, why do '
                'modern humans behave so selfishly and ruthlessly? Perhaps these negative traits should '
                'be seen as a later development, the result of environmental and psychological factors. '
                'Research has shown repeatedly that when the natural habitats of primates such as apes '
                'and gorillas are disrupted, they tend to become more violent and hierarchical.\n'
                'So, it could well be that the same thing has happened to us. I believe that the end of '
                'the hunter-gatherer lifestyle and the advent of farming was connected to a '
                'psychological change that occurred in some groups of people. There was a new sense of '
                'individuality and separateness, which led to a new selfishness, and ultimately to '
                'hierarchical societies, patriarchy and warfare. At any rate, these negative traits '
                'appear to have developed so recently that it doesn’t seem feasible to explain them in '
                'adaptive or evolutionary terms.',
     'qrange': (27, 40),
     'sections': [{'label': 'Questions 27-30 - MCQ',
                   'type': 'mcq',
                   'questions': {27: {'prompt': 'What is the writer doing in the first paragraph?',
                                      'options': ['setting out two opposing views about human nature',
                                                  'justifying his opinion about our tendency to be '
                                                  'greedy',
                                                  'describing a commonly held belief about people’s '
                                                  'behaviour',
                                                  'explaining why he thinks that humans act in a '
                                                  'selfish manner']},
                                 28: {'prompt': 'What point is made about Richard Dawkins’ book The '
                                                'Selfish Gene?',
                                      'options': ['Its appeal lay in the radical nature of its ideas.',
                                                  'Its success was due to the scientific support it '
                                                  'offered.',
                                                  'It presented a view that was in line with the '
                                                  'attitudes of its time.',
                                                  'It took an innovative approach to the analysis of '
                                                  'human psychology.']},
                                 29: {'prompt': 'What does the writer suggest about the prehistoric era '
                                                'in the fourth paragraph?',
                                      'options': ['Societies were more complex than many people '
                                                  'believe.',
                                                  'Supplies of natural resources were probably '
                                                  'relatively plentiful.',
                                                  'Most estimates about population sizes are likely to '
                                                  'be inaccurate.',
                                                  'Humans moved across continents more than was '
                                                  'previously thought.']},
                                 30: {'prompt': 'The writer refers to Bruce Knauft’s work as support '
                                                'for the idea that',
                                      'options': ['selfishness is a relatively recent development in '
                                                  'human societies.',
                                                  'only people in isolated communities can live in an '
                                                  'unselfish manner.',
                                                  'very few lifestyles have survived unchanged since '
                                                  'prehistoric times.',
                                                  'hunter-gatherer cultures worldwide are declining in '
                                                  'number.']}}},
                  {'label': 'Questions 31-35 - Completion',
                   'type': 'entry',
                   'intro': 'Questions 31-35\n'
                            'Complete the summary below.\n'
                            'Choose ONE WORD ONLY from the passage for each answer.\n'
                            'Write your answers in boxes on your answer sheet.\n'
                            'Contemporary hunter-gatherer societies\n'
                            'Bruce Knauft’s research shows that contemporary hunter-gatherer societies '
                            'tend to exhibit a high level of',
                   'questions': {31: 'mporary hunter-gatherer societies Bruce Knauft’s research shows '
                                     'that contemporary hunter-gatherer societies tend to exhibit a '
                                     'high level of ____ in all areas of life. In these cultures, '
                                     'distributing resources fairly among all members is a moral '
                                     'obligation. These societies also employ strategies to prevent '
                                     'differences in',
                                 32: '_ in all areas of life. In these cultures, distributing resources '
                                     'fairly among all members is a moral obligation. These societies '
                                     'also employ strategies to prevent differences in ____ occurring: '
                                     'for example, the !Kung follow a custom whereby the credit for one '
                                     'person’s success at',
                                 33: '_ occurring: for example, the !Kung follow a custom whereby the '
                                     'credit for one person’s success at ____ is given to another '
                                     'member of the group. Individuals who behave in a',
                                 34: '_ is given to another member of the group. Individuals who behave '
                                     'in a ____ manner are punished by being excluded from the group, '
                                     'and women have a considerable amount of',
                                 35: '_ manner are punished by being excluded from the group, and women '
                                     'have a considerable amount of ____ in choices regarding work and '
                                     'marriage.'}},
                  {'label': 'Questions 36-40 - Yes No Not Given',
                   'type': 'radio',
                   'options': ['YES', 'NO', 'NOT GIVEN'],
                   'intro': 'Questions 36-40\n'
                            'Do the following statements agree with the views of the writer in Reading '
                            'Passage?\n'
                            'In boxes on your answer sheet, write\n'
                            'YES\n'
                            'if the statement agrees with the views of the writer\n'
                            'NO\n'
                            'if the statement contradicts the views of the writer\n'
                            'NOT GIVEN\n'
                            'if it is impossible to say what the writer thinks about this',
                   'questions': {36: 'Some anthropologists are mistaken about the point when the number '
                                     'of societies such as the !Kung began to decline.',
                                 37: 'Humans who developed warlike traits in prehistory would have had '
                                     'an advantage over those who did not.',
                                 38: 'Being peaceful and cooperative is a natural way for people to '
                                     'behave.',
                                 39: 'Negative traits are more apparent in some modern cultures than in '
                                     'others.',
                                 40: 'Animal research has failed to reveal a link between changes in '
                                     'the environment and the emergence of aggressive tendencies.'}}]}}


class IELTSReadingApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("IELTS Reading - Cambridge IELTS 19 Academic Reading Test 4")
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
        tk.Label(bar, text="Cambridge IELTS 19 Academic Reading Test 4", bg=BAR_BG, fg="#555", font=("Segoe UI", 10)).pack(side="left", padx=4)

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



