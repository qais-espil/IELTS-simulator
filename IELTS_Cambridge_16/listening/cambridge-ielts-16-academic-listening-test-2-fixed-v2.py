import ctypes
import os
import tkinter as tk
from tkinter import messagebox, ttk

from PIL import Image, ImageTk


TITLE = "Cambridge IELTS 16 Academic Listening Test 2"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
NOTE_YELLOW = "#fff9c4"
HL_YELLOW = "#fff59d"

from listening_audio import build_audio_files

TEST_NUMBER = 2
AUDIO_FILES = build_audio_files(TEST_NUMBER)

IMAGE_FILES = {}

ANSWER_KEY = {1: 'frame',
 2: '195',
 3: 'payment',
 4: 'grandparents',
 5: ['colour', 'color'],
 6: 'hand',
 7: 'background',
 8: 'focus',
 9: ['ten', '10', 'ten days', '10 days'],
 10: 'plastic',
 11: 'C',
 12: 'B',
 13: 'A',
 14: 'A',
 15: 'C',
 16: 'D',
 17: 'A',
 18: 'B',
 19: 'B',
 20: 'C',
 21: 'B',
 22: 'A',
 23: 'C',
 24: 'C',
 25: 'history',
 26: 'paper',
 27: ['humans', 'people'],
 28: 'stress',
 29: 'graph',
 30: 'evaluate',
 31: 'creativity',
 32: 'therapy',
 33: 'fitness',
 34: 'balance',
 35: 'brain',
 36: 'motivation',
 37: 'isolation',
 38: 'calories',
 39: 'obesity',
 40: 'habit'}

ORDERLESS_GROUPS = [(19, 20)]

PARTS = {1: {'title': 'Part 1',
     'range': 'Questions 1-10',
     'sections': [{'kind': 'entries',
                   'title': 'Questions 1-10',
                   'instruction': 'Complete the notes below. Write ONE WORD AND/OR A NUMBER for each answer.',
                   'body': 'Copying photos to digital format',
                   'questions': [(1, 'Photos must not be in a ____ or an album.'),
                                 (2, 'The cost for 360 photos is ?____, including one disk.'),
                                 (3, 'Before the complete order is sent, ____ is required.'),
                                 (4, 'Photos can be placed in a folder, e.g. with the name ____.'),
                                 (5, 'The ____ and contrast can be improved if necessary.'),
                                 (6, 'Photos which are very fragile will be scanned by ____.'),
                                 (7, 'It may be possible to remove an object from a photo, or change the ____.'),
                                 (8, 'A photo which is not correctly in ____ cannot be fixed.'),
                                 (9, 'Orders are completed within ____.'),
                                 (10, 'Send the photos in a box, not ____.')]}]},
 2: {'title': 'Part 2',
     'range': 'Questions 11-20',
     'sections': [{'kind': 'mcq',
                   'title': 'Questions 11-15',
                   'instruction': 'Choose the correct letter, A, B or C.',
                   'questions': [(11,
                                  'Dartfield House school used to be',
                                  [('A', 'a tourist information centre.'), ('B', 'a private home.'), ('C', 'a local council building.')]),
                                 (12,
                                  'What is planned with regard to the lower school?',
                                  [('A', 'All buildings on the main site will be improved.'),
                                   ('B', 'The lower school site will be used for new homes.'),
                                   ('C', 'Additional school buildings will be constructed on the lower school site.')]),
                                 (13,
                                  'The catering has been changed because of',
                                  [('A', 'long queuing times.'),
                                   ('B', 'changes to the school timetable.'),
                                   ('C', 'dissatisfaction with the menus.')]),
                                 (14,
                                  'Parents are asked to',
                                  [('A', 'help their children to decide in advance which serving point to use.'),
                                   ('B', 'make sure their children have enough money for food.'),
                                   ('C', 'advise their children on healthy food to eat.')]),
                                 (15,
                                  'What does the speaker say about the existing canteen?',
                                  [('A', 'Food will still be served there.'),
                                   ('B', 'Only staff will have access to it.'),
                                   ('C', 'Pupils can take their food into it.')])]},
                  {'kind': 'matching_options',
                   'title': 'Questions 16-18',
                   'instruction': 'What comment does the speaker make about each serving point? Choose THREE answers from A-D.',
                   'choices': ['A', 'B', 'C', 'D'],
                   'options': [('A', 'pupils help to plan menus'),
                               ('B', 'only vegetarian food'),
                               ('C', 'different food every week'),
                               ('D', 'daily change in menu')],
                   'questions': [(16, 'World Adventures'), (17, 'Street Life'), (18, 'Speedy Italian')]},
                  {'kind': 'choose_two',
                   'title': 'Questions 19-20',
                   'instruction': 'Choose TWO letters, A-E.',
                   'body': 'Which TWO optional after-school lessons are new?',
                   'choices': [('A', 'swimming'), ('B', 'piano'), ('C', 'acting'), ('D', 'cycling'), ('E', 'theatre sound and lighting')],
                   'questions': [19, 20]}]},
 3: {'title': 'Part 3',
     'range': 'Questions 21-30',
     'sections': [{'kind': 'mcq',
                   'title': 'Questions 21-24',
                   'instruction': 'Choose the correct letter, A, B or C.',
                   'questions': [(21,
                                  'Luke read that one reason why we often forget dreams is that',
                                  [('A', 'our memories cannot cope with too much information.'),
                                   ('B', 'we might otherwise be confused about what is real.'),
                                   ('C', 'we do not think they are important.')]),
                                 (22,
                                  'What do Luke and Susie agree about dreams predicting the future?',
                                  [('A', 'It may just be due to chance.'),
                                   ('B', 'It only happens with certain types of event.'),
                                   ('C', 'It happens more often than some people think.')]),
                                 (23,
                                  'Susie says that a study on pre-school children having a short nap in the day',
                                  [('A', 'had controversial results.'),
                                   ('B', 'used faulty research methodology.'),
                                   ('C', 'failed to reach any clear conclusions.')]),
                                 (24,
                                  'In their last assignment, both students had problems with',
                                  [('A', 'statistical analysis.'), ('B', 'making an action plan.'), ('C', 'self-assessment.')])]},
                  {'kind': 'entries',
                   'title': 'Questions 25-30',
                   'instruction': 'Complete the flow chart below. Write ONE WORD ONLY for each answer.',
                   'body': 'Assignment plan',
                   'questions': [(25, 'Twelve students from the ____ department.'),
                                 (26, 'Answers on ____.'),
                                 (27, 'Check ethical guidelines for working with ____.'),
                                 (28, 'Ensure that risk is assessed and ____ is kept to a minimum.'),
                                 (29, 'Calculate the correlation and make a ____.'),
                                 (30, '____ the research.')]}]},
 4: {'title': 'Part 4',
     'range': 'Questions 31-40',
     'sections': [{'kind': 'entries',
                   'title': 'Questions 31-40',
                   'instruction': 'Complete the notes below. Write ONE WORD ONLY for each answer.',
                   'body': 'Health benefits of dance',
                   'questions': [(31, 'An experiment on university students suggested that dance increases ____.'),
                                 (32, 'For those with mental illness, dance could be used as a form of ____.'),
                                 (33, 'Dance is accessible for people with low levels of ____.'),
                                 (34, 'Better ____ reduces the risk of accidents.'),
                                 (35, 'Dance improves ____ function by making it work faster.'),
                                 (36, 'Dance gives people more ____ to take exercise.'),
                                 (37, 'Dance can lessen the feeling of ____, very common in older people.'),
                                 (38, 'Doing Zumba for 40 minutes uses up as many ____ as other intense forms of exercise.'),
                                 (39, 'Women suffering from ____ benefited from doing Zumba.'),
                                 (40, 'Zumba became a ____ for the participants.')]}]}}


class MciAudioPlayer:
    def __init__(self):
        self.alias = "ielts_listening_audio"
        self.current_path = None
        self.is_open = False

    def _send(self, command):
        buffer = ctypes.create_unicode_buffer(512)
        result = ctypes.windll.winmm.mciSendStringW(command, buffer, 511, 0)
        if result:
            error = ctypes.create_unicode_buffer(512)
            ctypes.windll.winmm.mciGetErrorStringW(result, error, 511)
            raise RuntimeError(error.value or f"MCI error {result}")
        return buffer.value

    def open(self, path):
        self.close()
        path = os.path.abspath(path)
        self._send(f'open "{path}" type mpegvideo alias {self.alias}')
        self.current_path = path
        self.is_open = True

    def play(self, path=None):
        if path and path != self.current_path:
            self.open(path)
        if not self.is_open:
            raise RuntimeError("No audio file is open.")
        self._send(f"play {self.alias}")

    def status(self):
        if not self.is_open:
            return "closed"
        return self._send(f"status {self.alias} mode").strip().lower()

    def pause(self):
        if self.is_open:
            self._send(f"pause {self.alias}")

    def stop(self):
        if self.is_open:
            self._send(f"stop {self.alias}")
            self._send(f"seek {self.alias} to start")

    def close(self):
        if self.is_open:
            try:
                self._send(f"close {self.alias}")
            except RuntimeError:
                pass
        self.current_path = None
        self.is_open = False


def clean_answer(value):
    return " ".join(str(value).strip().lower().split())


class ListeningApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(TITLE)
        self.geometry("1120x760")
        self.minsize(920, 620)
        self.configure(bg="#f3f4f6")

        self.current_part = 1
        self.answers = {q: tk.StringVar(master=self, value="") for q in range(1, 41)}
        self.flags = {q: tk.BooleanVar(master=self, value=False) for q in range(1, 41)}
        for q in range(1, 41):
            self.answers[q].trace_add("write", lambda *_args: self._refresh_nav())
            self.flags[q].trace_add("write", lambda *_args: self._refresh_nav())
        self.audio = MciAudioPlayer()
        self.image_refs = []
        self.selected_matching_value = None
        self.matching_drop_widgets = {}
        self.matching_option_widgets = {}
        self.nav_btns = {}
        self.started_audio_parts = set()
        self.audio_part = None
        self.audio_monitor_job = None
        self.startup_audio_job = None
        self.timer_job = None
        self.note_counter = 0
        self.notes_by_part = {part: {} for part in PARTS}
        self.current_note_tag = None
        self.current_note_widget = None
        self.note_panel_visible = False
        self.active_text_widget = None
        self.remaining_seconds = 30 * 60

        self._style()
        self._build_topbar()
        self._build_body()
        self._build_bottombar()
        self._show_part(1, play_audio=False)
        self.startup_audio_job = self.after(500, self._start_initial_audio)
        self._tick()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _style(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TButton", padding=(12, 7), font=("Segoe UI", 10))
        style.configure("Part.TButton", padding=(14, 8), font=("Segoe UI", 10, "bold"))
        style.configure("TCombobox", padding=4)

    def _build_topbar(self):
        bar = tk.Frame(self, bg="#111827", height=60)
        bar.pack(fill="x")
        tk.Label(bar, text=TITLE, bg="#111827", fg="white", font=("Segoe UI", 15, "bold")).pack(side="left", padx=18)
        self.timer_label = tk.Label(bar, text="30:00", bg="#111827", fg="white", font=("Segoe UI", 15, "bold"))
        self.timer_label.pack(side="right", padx=18)
        ttk.Button(bar, text="Notes", command=self._toggle_notes).pack(side="right", padx=4)

    def _build_body(self):
        holder = tk.Frame(self, bg="#f3f4f6")
        holder.pack(fill="both", expand=True)

        self.side = tk.Frame(holder, bg="#e5e7eb", width=150)
        self.side.pack(side="left", fill="y")
        self.side.pack_propagate(False)
        tk.Label(self.side, text="Listening", bg="#e5e7eb", fg="#111827", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(16, 8))
        self.part_buttons = {}
        for part in range(1, 5):
            btn = ttk.Button(self.side, text=f"Part {part}", style="Part.TButton", command=lambda p=part: self._show_part(p))
            btn.pack(fill="x", padx=12, pady=5)
            self.part_buttons[part] = btn

        self.canvas = tk.Canvas(holder, bg="#ffffff", highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(holder, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.content = tk.Frame(self.canvas, bg="#ffffff")
        self.canvas_window = self.canvas.create_window((0, 0), window=self.content, anchor="nw")
        self.content.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(self.canvas_window, width=e.width))
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        self._build_notes_panel(holder)
        self._build_selection_toolbar()

    def _build_bottombar(self):
        bottom = tk.Frame(self, bg="#f9fafb", height=76, bd=1, relief="solid")
        bottom.pack(fill="x")
        self.nav = tk.Frame(bottom, bg="#f9fafb")
        self.nav.pack(side="left", padx=12, pady=10)
        for q in range(1, 41):
            btn = tk.Button(self.nav, text=str(q), width=3, command=lambda n=q: self._jump_to_question(n), bg="#111827", fg="white", relief="flat")
            btn.grid(row=(q - 1) // 20, column=(q - 1) % 20, padx=2, pady=2)
            self.nav_btns[q] = btn
        ttk.Button(bottom, text="Submit", command=self._submit).pack(side="right", padx=16, pady=14)
        self._refresh_nav()

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()
        self.image_refs.clear()
        self.current_note_tag = None

    def _show_part(self, part, play_audio=True):
        self._save_current_note_text()
        self.current_part = part
        self._clear_content()
        data = PARTS[part]
        header = tk.Frame(self.content, bg="#ffffff")
        header.pack(fill="x", padx=24, pady=(22, 10))
        tk.Label(header, text=data["title"], bg="#ffffff", fg="#111827", font=("Segoe UI", 22, "bold")).pack(anchor="w")
        tk.Label(header, text=data["range"], bg="#ffffff", fg="#4b5563", font=("Segoe UI", 11)).pack(anchor="w")

        for section in data["sections"]:
            self._section(section)

        self.canvas.yview_moveto(0)

    def _section(self, section):
        kind = section["kind"]
        box = tk.Frame(self.content, bg="#ffffff", bd=1, relief="solid")
        box.pack(fill="x", padx=24, pady=12)
        inner = tk.Frame(box, bg="#ffffff")
        inner.pack(fill="both", expand=True, padx=18, pady=16)
        tk.Label(inner, text=section["title"], bg="#ffffff", fg="#111827", font=("Segoe UI", 14, "bold")).pack(anchor="w")
        self._selectable_text(inner, section["instruction"], font=("Segoe UI", 10), fg="#374151", width=110).pack(anchor="w", fill="x", pady=(3, 10))

        if kind == "entries" and section["questions"]:
            first_question = section["questions"][0][0]
            if first_question == 1:
                self._part1_notes_question(inner)
                return
            if first_question == 25:
                self._part3_flowchart_question(inner)
                return
            if first_question == 31:
                self._part4_notes_question(inner)
                return

        if section.get("body") and kind not in ("choose_two", "map_letters", "matching_options"):
            self._selectable_text(inner, section["body"], font=("Segoe UI", 11, "bold"), width=110).pack(anchor="w", fill="x", pady=(0, 8))
        if kind == "entries":
            for q, text in section["questions"]:
                self._entry_question(inner, q, text)
        elif kind == "mcq":
            for q, text, options in section["questions"]:
                self._mcq_question(inner, q, text, options)
        elif kind == "letters":
            for q, text in section["questions"]:
                self._letter_question(inner, q, text, section["choices"])
        elif kind == "map_letters":
            self._map_letters_question(inner, section)
        elif kind == "matching_options":
            self._matching_options_question(inner, section)
        elif kind == "choose_two":
            self._choose_two_question(inner, section)

    def _question_row(self, parent, q, text):
        row = tk.Frame(parent, bg="#ffffff")
        row.pack(fill="x", pady=5)
        row.question_number = q
        tk.Label(row, text=str(q), width=4, bg="#111827", fg="white", font=("Segoe UI", 10, "bold")).pack(side="left", padx=(0, 8), ipady=4)
        self._selectable_text(row, text, font=("Segoe UI", 10), width=86, max_height=3).pack(side="left", fill="x", expand=True)
        self._flag_button(row, q).pack(side="right", padx=(8, 0))
        return row

    def _selectable_text(self, parent, text, font=("Segoe UI", 10), fg="#111827", width=80, max_height=4):
        height = min(max_height, max(1, (len(text) // max(1, width)) + text.count("\n") + 1))
        widget = tk.Text(
            parent,
            height=height,
            width=width,
            wrap="word",
            bg="#ffffff",
            fg=fg,
            bd=0,
            highlightthickness=0,
            font=font,
            padx=0,
            pady=0,
        )
        widget.insert("1.0", text)
        widget.tag_configure("hl", background=HL_YELLOW)
        widget.tag_configure("hl_note", background=HL_YELLOW, underline=True)
        widget.config(state="disabled")
        widget.bind("<Button-1>", lambda e, w=widget: self._set_active_text_widget(w))
        widget.bind("<ButtonRelease-1>", self._maybe_show_selection_toolbar)
        widget.bind("<KeyRelease>", self._maybe_show_selection_toolbar)
        return widget

    def _set_active_text_widget(self, widget):
        self.active_text_widget = widget

    def _build_selection_toolbar(self):
        self.selection_toolbar = tk.Frame(self, bg="#ffffff", bd=1, relief="solid")
        tk.Button(
            self.selection_toolbar,
            text="Highlight",
            bd=0,
            bg="#ffffff",
            activebackground="#e0f2fe",
            command=lambda: self._toolbar_action(lambda: self._highlight_selection("add")),
        ).pack(side="left", padx=4, pady=3)
        tk.Button(
            self.selection_toolbar,
            text="Add note",
            bd=0,
            bg="#ffffff",
            activebackground="#e0f2fe",
            command=lambda: self._toolbar_action(self._add_note_to_selection),
        ).pack(side="left", padx=4, pady=3)
        tk.Button(
            self.selection_toolbar,
            text="Remove",
            bd=0,
            bg="#ffffff",
            activebackground="#e0f2fe",
            command=lambda: self._toolbar_action(lambda: self._highlight_selection("remove")),
        ).pack(side="left", padx=4, pady=3)
        self.selection_toolbar.place_forget()

    def _maybe_show_selection_toolbar(self, event=None):
        if event and isinstance(event.widget, tk.Text):
            self.active_text_widget = event.widget
        widget, start, end = self._selection_widget_and_range()
        if not widget or not start or not end:
            self._hide_selection_toolbar()
            return
        try:
            x, y, _width, height = widget.bbox(start)
            root_x = widget.winfo_rootx() + x
            root_y = widget.winfo_rooty() + y + height + 6
            app_x = root_x - self.winfo_rootx()
            app_y = root_y - self.winfo_rooty()
            self.selection_toolbar.place(x=max(8, app_x), y=max(8, app_y))
            self.selection_toolbar.lift()
        except Exception:
            self._hide_selection_toolbar()

    def _hide_selection_toolbar(self):
        if hasattr(self, "selection_toolbar"):
            self.selection_toolbar.place_forget()

    def _toolbar_action(self, action):
        action()
        self._hide_selection_toolbar()

    def _flag_button(self, parent, q):
        btn = tk.Button(parent, text="Flag", width=8, relief="flat", bg="#f3f4f6", fg="#111827", activebackground="#fee2e2")

        def toggle():
            self.flags[q].set(not self.flags[q].get())
            btn.config(text="🚩 Unflag" if self.flags[q].get() else "🚩 Flag", bg="#fee2e2" if self.flags[q].get() else "#f3f4f6")

        btn.config(command=toggle)
        btn.config(text="🚩 Unflag" if self.flags[q].get() else "🚩 Flag", bg="#fee2e2" if self.flags[q].get() else "#f3f4f6")
        return btn

    def _entry_question(self, parent, q, text):
        row = self._question_row(parent, q, text)
        tk.Entry(row, textvariable=self.answers[q], width=22, font=("Segoe UI", 10)).pack(side="right", padx=(8, 0))

    def _part1_notes_question(self, parent):
        self._selectable_text(parent, "Copying photos to digital format", font=("Segoe UI", 13, "bold"), width=110).pack(anchor="w", fill="x", pady=(0, 16))

        self._selectable_text(parent, "Name of company: Picturerep", font=("Segoe UI", 11), width=110).pack(anchor="w", fill="x", pady=(0, 14))

        self._selectable_text(parent, "Requirements", font=("Segoe UI", 12, "bold"), width=110).pack(anchor="w", fill="x", pady=(12, 8))
        self._plain_note_line(parent, "Maximum size of photos is 30 cm, minimum size 4 cm.", bullet=False)
        self._inline_entry_question(parent, 1, ["Photos must not be in a ", " or an album."], bullet=False)

        self._selectable_text(parent, "Cost", font=("Segoe UI", 12, "bold"), width=110).pack(anchor="w", fill="x", pady=(20, 8))
        self._inline_entry_question(parent, 2, ["The cost for 360 photos is £", " (including one disk)."], bullet=False)
        self._inline_entry_question(parent, 3, ["Before the complete order is sent, ", " is required."], bullet=False)

        self._selectable_text(parent, "Services included in the price", font=("Segoe UI", 12, "bold"), width=110).pack(anchor="w", fill="x", pady=(20, 8))
        self._inline_entry_question(parent, 4, ["Photos can be placed in a folder, e.g. with the name ", "."], bullet=False)
        self._inline_entry_question(parent, 5, ["The ", " and contrast can be improved if necessary."], bullet=False)
        self._inline_entry_question(parent, 6, ["Photos which are very fragile will be scanned by ", "."], bullet=False)

        self._selectable_text(parent, "Special restore service (costs extra)", font=("Segoe UI", 12, "bold"), width=110).pack(anchor="w", fill="x", pady=(20, 8))
        self._inline_entry_question(parent, 7, ["It may be possible to remove an object from a photo, or change the ", "."], bullet=False)
        self._inline_entry_question(parent, 8, ["A photo which is not correctly in ", " cannot be fixed."], bullet=False)

        self._selectable_text(parent, "Other information", font=("Segoe UI", 12, "bold"), width=110).pack(anchor="w", fill="x", pady=(20, 8))
        self._inline_entry_question(parent, 9, ["Orders are completed within ", "."], bullet=False)
        self._inline_entry_question(parent, 10, ["Send the photos in a box (not ", ")."], bullet=False)

    def _part3_flowchart_question(self, parent):
        self._selectable_text(parent, "Assignment plan", font=("Segoe UI", 13, "bold"), width=110).pack(anchor="w", fill="x", pady=(0, 16))

        self._selectable_text(parent, "Decide on research question:", font=("Segoe UI", 11, "bold"), width=110).pack(anchor="w", fill="x", pady=(0, 6))
        self._plain_note_line(parent, "Is there a relationship between hours of sleep and number of dreams?", bullet=False)
        self._flow_arrow(parent)

        self._selectable_text(parent, "Decide on sample:", font=("Segoe UI", 11, "bold"), width=110).pack(anchor="w", fill="x", pady=(0, 6))
        self._inline_entry_question(parent, 25, ["Twelve students from the ", " department"], bullet=False)
        self._flow_arrow(parent)

        self._selectable_text(parent, "Decide on methodology:", font=("Segoe UI", 11, "bold"), width=110).pack(anchor="w", fill="x", pady=(0, 6))
        self._plain_note_line(parent, "Self-reporting", bullet=False)
        self._flow_arrow(parent)

        self._selectable_text(parent, "Decide on procedure:", font=("Segoe UI", 11, "bold"), width=110).pack(anchor="w", fill="x", pady=(0, 6))
        self._inline_entry_question(parent, 26, ["Answers on ", ""], bullet=False)
        self._flow_arrow(parent)

        self._inline_entry_question(parent, 27, ["Check ethical guidelines for working with ", ""], bullet=False)
        self._inline_entry_question(parent, 28, ["Ensure that risk is assessed and ", " is kept to a minimum"], bullet=False)
        self._flow_arrow(parent)

        self._selectable_text(parent, "Analyse the results", font=("Segoe UI", 11, "bold"), width=110).pack(anchor="w", fill="x", pady=(0, 6))
        self._inline_entry_question(parent, 29, ["Calculate the correlation and make a ", ""], bullet=False)
        self._flow_arrow(parent)

        self._inline_entry_question(parent, 30, ["", " the research"], bullet=False)

    def _flow_arrow(self, parent):
        tk.Label(parent, text="↓", bg="#ffffff", fg="#111827", font=("Segoe UI", 18)).pack(anchor="w", padx=24, pady=(4, 8))

    def _part4_notes_question(self, parent):
        self._selectable_text(parent, "Health benefits of dance", font=("Segoe UI", 13, "bold"), width=110).pack(anchor="w", fill="x", pady=(0, 16))

        self._selectable_text(parent, "Recent findings:", font=("Segoe UI", 12, "bold"), width=110).pack(anchor="w", fill="x", pady=(8, 8))
        self._plain_note_line(parent, "All forms of dance produce various hormones associated with feelings of happiness.", bullet=True)
        self._plain_note_line(parent, "Dancing with others has a more positive impact than dancing alone.", bullet=True)
        self._inline_entry_question(parent, 31, ["An experiment on university students suggested that dance increases ", "."], bullet=True)
        self._inline_entry_question(parent, 32, ["For those with mental illness, dance could be used as a form of ", "."], bullet=True)

        self._selectable_text(parent, "Benefits of dance for older people:", font=("Segoe UI", 12, "bold"), width=110).pack(anchor="w", fill="x", pady=(20, 8))
        self._inline_entry_question(parent, 33, ["accessible for people with low levels of ", ""], bullet=True)
        self._plain_note_line(parent, "reduces the risk of heart disease", bullet=True)
        self._inline_entry_question(parent, 34, ["better ", " reduces the risk of accidents"], bullet=True)
        self._inline_entry_question(parent, 35, ["improves ", " function by making it work faster"], bullet=True)
        self._plain_note_line(parent, "improves participants’ general well-being", bullet=True)
        self._inline_entry_question(parent, 36, ["gives people more ", " to take exercise"], bullet=True)
        self._inline_entry_question(parent, 37, ["can lessen the feeling of ", ", very common in older people"], bullet=True)

        self._selectable_text(parent, "Benefits of Zumba:", font=("Segoe UI", 12, "bold"), width=110).pack(anchor="w", fill="x", pady=(20, 8))
        self._inline_entry_question(parent, 38, ["A study at The University of Wisconsin showed that doing Zumba for 40 minutes uses up as many ", " as other quite intense forms of exercise."], bullet=True)
        self._plain_note_line(parent, "The American Journal of Health Behavior study showed that:", bullet=True)
        self._inline_entry_question(parent, 39, ["– women suffering from ", " benefited from doing Zumba."], bullet=False, indent=36)
        self._inline_entry_question(parent, 40, ["– Zumba became a ", " for the participants."], bullet=False, indent=36)

    def _plain_note_line(self, parent, text, bullet=False, indent=0):
        row = tk.Frame(parent, bg="#ffffff")
        row.pack(fill="x", pady=5, padx=(28 if bullet else indent, 0))

        if bullet:
            tk.Label(row, text="•", bg="#ffffff", fg="#000000", font=("Segoe UI", 12)).pack(side="left", padx=(0, 10))

        tk.Label(row, text=text, bg="#ffffff", fg="#111827", font=("Segoe UI", 11), justify="left", wraplength=950).pack(side="left", anchor="w")

    def _inline_entry_question(self, parent, q, parts, bullet=False, indent=0):
        row = tk.Frame(parent, bg="#ffffff")
        row.pack(fill="x", pady=6, padx=(28 if bullet else indent, 0))
        row.question_number = q

        if bullet:
            tk.Label(row, text="•", bg="#ffffff", fg="#000000", font=("Segoe UI", 12)).pack(side="left", padx=(0, 10))

        tk.Label(row, text=parts[0], bg="#ffffff", fg="#111827", font=("Segoe UI", 11)).pack(side="left")

        qbox = tk.Frame(row, bg="#ffffff")
        qbox.pack(side="left", padx=(2, 4))
        tk.Label(qbox, text=str(q), width=3, bg="#ffffff", fg="#000000", bd=1, relief="solid", font=("Segoe UI", 10, "bold")).pack(side="left")
        tk.Entry(qbox, textvariable=self.answers[q], width=18, font=("Segoe UI", 11), bd=1, relief="solid").pack(side="left", ipady=3)

        if len(parts) > 1 and parts[1]:
            tk.Label(row, text=parts[1], bg="#ffffff", fg="#111827", font=("Segoe UI", 11)).pack(side="left")
        self._flag_button(row, q).pack(side="right", padx=(8, 0))

    def _letter_question(self, parent, q, text, choices):
        row = self._question_row(parent, q, text)
        combo = ttk.Combobox(row, textvariable=self.answers[q], values=choices, width=6, state="readonly")
        combo.pack(side="right", padx=(8, 0))

    def _map_letters_question(self, parent, section):
        wrap = tk.Frame(parent, bg="#ffffff")
        wrap.pack(fill="x", pady=(8, 4))

        left = tk.Frame(wrap, bg="#ffffff")
        left.pack(side="left", anchor="n", padx=(0, 24))
        tk.Label(left, text=section["body"], bg="#ffffff", fg="#111827", font=("Segoe UI", 15, "bold")).pack(anchor="w", pady=(0, 10))
        image_path = section.get("image")
        if image_path and os.path.exists(image_path):
            image = Image.open(image_path)
            image.thumbnail((430, 500), Image.LANCZOS)
            photo = ImageTk.PhotoImage(image, master=self)
            self.image_refs.append(photo)
            tk.Label(left, image=photo, bg="#ffffff").pack(anchor="w")
        else:
            tk.Label(
                left,
                text="Map image not found.",
                bg="#f3f4f6",
                fg="#991b1b",
                font=("Segoe UI", 11, "bold"),
                width=38,
                height=12,
            ).pack(anchor="w")

        table = tk.Frame(wrap, bg="#c7c7c7")
        table.pack(side="left", anchor="n")
        choices = section["choices"]
        cell_bg = "#ffffff"
        header_bg = "#eeeeee"

        tk.Label(table, text="", bg=header_bg, width=21, height=2, bd=1, relief="solid").grid(row=0, column=0, sticky="nsew")
        for col, letter in enumerate(choices, start=1):
            tk.Label(table, text=letter, bg=header_bg, fg="#000000", width=4, height=2, font=("Segoe UI", 11, "bold"), bd=1, relief="solid").grid(row=0, column=col, sticky="nsew")

        for row_idx, (q, text) in enumerate(section["questions"], start=1):
            label_cell = tk.Frame(table, bg=cell_bg, bd=1, relief="solid")
            label_cell.grid(row=row_idx, column=0, sticky="nsew")
            label_cell.question_number = q
            tk.Label(label_cell, text=str(q), bg="#ffffff", fg="#000000", font=("Segoe UI", 12, "bold"), bd=1, relief="solid", padx=4, pady=3).pack(side="left", padx=(10, 8), pady=10)
            tk.Label(label_cell, text=text, bg=cell_bg, fg="#000000", font=("Segoe UI", 12), wraplength=150, justify="left").pack(side="left", padx=(0, 8), pady=10)
            self._flag_button(label_cell, q).pack(side="right", padx=(0, 8))
            for col, letter in enumerate(choices, start=1):
                cell = tk.Frame(table, bg=cell_bg, bd=1, relief="solid")
                cell.grid(row=row_idx, column=col, sticky="nsew")
                cell.question_number = q
                tk.Radiobutton(
                    cell,
                    variable=self.answers[q],
                    value=letter,
                    tristatevalue="__none__",
                    bg=cell_bg,
                    activebackground=cell_bg,
                    width=2,
                    indicatoron=True,
                ).pack(expand=True, pady=12)

    def _mcq_question(self, parent, q, text, options):
        wrap = tk.Frame(parent, bg="#ffffff")
        wrap.pack(fill="x", pady=8)
        wrap.question_number = q
        top = tk.Frame(wrap, bg="#ffffff")
        top.pack(fill="x")
        tk.Label(top, text=str(q), width=4, bg="#111827", fg="white", font=("Segoe UI", 10, "bold")).pack(side="left", padx=(0, 8), ipady=4)
        self._selectable_text(top, text, font=("Segoe UI", 10, "bold"), width=92, max_height=3).pack(side="left", fill="x", expand=True)
        self._flag_button(top, q).pack(side="right")
        for letter, option in options:
            tk.Radiobutton(
                wrap,
                text=f"{letter}. {option}",
                variable=self.answers[q],
                value=letter,
                tristatevalue="__none__",
                bg="#ffffff",
                activebackground="#ffffff",
                font=("Segoe UI", 10),
            ).pack(anchor="w", padx=45)

    def _choose_two_question(self, parent, section):
        qnums = section["questions"]
        saved_letters = []
        for q in qnums:
            value = self.answers[q].get().strip()
            if value and value not in saved_letters:
                saved_letters.append(value)

        outer = tk.Frame(parent, bg="#ffffff")
        outer.pack(fill="x", pady=(4, 10))

        title_row = tk.Frame(outer, bg="#ffffff")
        title_row.pack(fill="x", pady=(0, 4))
        for q in qnums:
            tk.Label(
                title_row,
                text=str(q),
                bg="#ffffff",
                fg="#000000",
                bd=1,
                relief="solid",
                width=3,
                font=("Segoe UI", 10, "bold"),
            ).pack(side="left", padx=(0, 6))
            self._flag_button(title_row, q).pack(side="left", padx=(0, 8))

        self._selectable_text(
            title_row,
            section["body"],
            font=("Segoe UI", 11, "bold"),
            width=82,
            max_height=3,
        ).pack(side="left", anchor="w")

        options_box = tk.Frame(outer, bg="#ffffff")
        options_box.pack(anchor="w", padx=(24, 0), pady=(6, 0), fill="x")

        vars_by_letter = {}

        def save_selected():
            chosen = [letter for letter, var in vars_by_letter.items() if var.get()]
            for idx, q in enumerate(qnums):
                self.answers[q].set(chosen[idx] if idx < len(chosen) else "")

        def on_toggle(letter):
            chosen = [ltr for ltr, var in vars_by_letter.items() if var.get()]
            if len(chosen) > 2:
                vars_by_letter[letter].set(False)
                return
            save_selected()

        for letter, opt_text in section["choices"]:
            row = tk.Frame(options_box, bg="#ffffff")
            row.pack(fill="x", anchor="w", pady=2)
            row.question_number = qnums[0]
            tk.Label(
                row,
                text=letter,
                bg="#d9d9d9",
                fg="#000000",
                width=2,
                font=("Segoe UI", 10, "bold"),
                relief="flat",
            ).pack(side="left", padx=(0, 10))
            var = tk.BooleanVar(master=self, value=letter in saved_letters)
            vars_by_letter[letter] = var
            ttk.Checkbutton(row, text=opt_text, variable=var, command=lambda l=letter: on_toggle(l)).pack(side="left", anchor="w")

        save_selected()

    def _matching_options_question(self, parent, section):
        self.selected_matching_value = None
        self.matching_drop_widgets = {}
        self.matching_option_widgets = {}

        outer = tk.Frame(parent, bg="#ffffff")
        outer.pack(fill="x", pady=(4, 12))

        question_box = tk.Frame(outer, bg="#ffffff", bd=1, relief="solid")
        question_box.pack(fill="x", pady=(0, 10))

        for q, text in section["questions"]:
            row = tk.Frame(question_box, bg="#ffffff")
            row.pack(fill="x", padx=10, pady=6)
            row.question_number = q
            tk.Label(row, text=text, bg="#ffffff", fg="#111827", font=("Segoe UI", 10), width=34, anchor="w").pack(side="left", padx=(0, 10))
            self._flag_button(row, q).pack(side="left", padx=(0, 10))
            zone = tk.Frame(row, bg="#ffffff", bd=1, relief="solid", highlightthickness=1, highlightbackground="#d1d5db")
            zone.pack(side="left", fill="x", expand=True)
            zone.question_number = q
            q_lbl = tk.Label(zone, text=str(q), bg="#eff6ff", fg="#111827", width=4, font=("Segoe UI", 10, "bold"))
            q_lbl.pack(side="left", padx=(0, 6), pady=5)
            answer_lbl = tk.Label(zone, text="Drop answer here", bg="#ffffff", fg="#666666", font=("Segoe UI", 10, "italic"), anchor="w")
            answer_lbl.pack(side="left", fill="x", expand=True, padx=(0, 8))
            clear_btn = ttk.Button(zone, text="x", width=3, command=lambda qq=q: self._clear_matching_answer(qq))
            clear_btn.pack(side="right", padx=(0, 6), pady=4)
            for widget in (zone, q_lbl, answer_lbl):
                widget.bind("<Button-1>", lambda e, qq=q: self._drop_matching_value(qq))
            self.matching_drop_widgets[q] = {"frame": zone, "answer_lbl": answer_lbl, "clear_btn": clear_btn}

        tk.Label(
            outer,
            text="Drag/click style: click an option, then click a blank.",
            bg="#ffffff",
            fg="#555555",
            font=("Segoe UI", 10, "italic"),
        ).pack(anchor="w", pady=(0, 6))

        options_box = tk.Frame(outer, bg="#ffffff", bd=1, relief="solid")
        options_box.pack(fill="x")
        for value, text in section["options"]:
            row = tk.Frame(options_box, bg="#ffffff", cursor="hand2")
            row.pack(fill="x", padx=8, pady=4)
            letter_lbl = tk.Label(row, text=value, bg="#d9d9d9", fg="#111827", width=3, font=("Segoe UI", 10, "bold"))
            letter_lbl.pack(side="left", padx=(0, 10))
            text_lbl = tk.Label(row, text=text, bg="#ffffff", fg="#111827", font=("Segoe UI", 10), anchor="w")
            text_lbl.pack(side="left", fill="x", expand=True)
            used_lbl = tk.Label(row, text="", bg="#ffffff", fg="#6b7280", font=("Segoe UI", 9, "italic"))
            used_lbl.pack(side="right", padx=(8, 0))
            for widget in (row, letter_lbl, text_lbl):
                widget.bind("<Button-1>", lambda e, v=value: self._select_matching_value(v))
                widget.bind("<Double-Button-1>", lambda e, v=value: self._assign_matching_to_first_empty(v))
            self.matching_option_widgets[value] = {"row": row, "letter_lbl": letter_lbl, "text_lbl": text_lbl, "used_lbl": used_lbl}

        self._refresh_matching_ui()

    def _select_matching_value(self, value):
        self.selected_matching_value = value
        self._refresh_matching_ui()

    def _drop_matching_value(self, q):
        if self.selected_matching_value:
            self.answers[q].set(self.selected_matching_value)
            self.selected_matching_value = None
            self._refresh_matching_ui()

    def _assign_matching_to_first_empty(self, value):
        for q in sorted(self.matching_drop_widgets):
            if not self.answers[q].get().strip():
                self.answers[q].set(value)
                self.selected_matching_value = None
                self._refresh_matching_ui()
                return
        self.selected_matching_value = value
        self._refresh_matching_ui()

    def _clear_matching_answer(self, q):
        self.answers[q].set("")
        self._refresh_matching_ui()

    def _refresh_matching_ui(self):
        used = {}
        for q in self.matching_drop_widgets:
            value = self.answers[q].get().strip()
            if value:
                used[value] = q
                self.matching_drop_widgets[q]["answer_lbl"].config(text=value, fg="#111827", font=("Segoe UI", 10, "bold"))
            else:
                self.matching_drop_widgets[q]["answer_lbl"].config(text="Drop answer here", fg="#666666", font=("Segoe UI", 10, "italic"))

        for value, widgets in self.matching_option_widgets.items():
            selected = value == self.selected_matching_value
            in_use = value in used
            bg = "#eff6ff" if selected else "#f3f4f6" if in_use else "#ffffff"
            widgets["row"].config(bg=bg)
            widgets["text_lbl"].config(bg=bg)
            widgets["used_lbl"].config(bg=bg, text=f"used in {used[value]}" if in_use else "")
            widgets["letter_lbl"].config(bg="#93c5fd" if selected else "#d9d9d9")

    def _jump_to_question(self, q):
        part = 1 if q <= 10 else 2 if q <= 20 else 3 if q <= 30 else 4
        if part != self.current_part:
            self._show_part(part)
        self.update_idletasks()
        for child in self._all_widgets(self.content):
            if getattr(child, "question_number", None) == q:
                y = child.winfo_y() / max(1, self.content.winfo_height())
                self.canvas.yview_moveto(max(0, y - 0.05))
                break

    def _refresh_nav(self):
        if not hasattr(self, "nav_btns"):
            return
        for q, btn in self.nav_btns.items():
            answered = bool(self.answers[q].get().strip())
            flagged = self.flags[q].get()
            label = f"{q}{'🚩' if flagged else ''}"
            bg = "#ffffff" if answered else "#111827"
            fg = "#111827" if answered else "#ffffff"
            if flagged:
                bg = "#fee2e2" if answered else "#7f1d1d"
                fg = "#111827" if answered else "#ffffff"
            btn.config(text=label, bg=bg, fg=fg)

    def _all_widgets(self, widget):
        children = list(widget.winfo_children())
        for child in list(children):
            children.extend(self._all_widgets(child))
        return children

    def _build_notes_panel(self, parent):
        self.notes_frame = tk.Frame(parent, bg=NOTE_YELLOW, bd=1, relief="solid")
        top = tk.Frame(self.notes_frame, bg=NOTE_YELLOW)
        top.pack(fill="x")
        self.note_title_lbl = tk.Label(top, text="Notes", bg=NOTE_YELLOW, font=("Segoe UI", 10, "bold"))
        self.note_title_lbl.pack(side="left", padx=8, pady=4)
        tk.Button(top, text="x", bd=0, bg=NOTE_YELLOW, command=self._hide_note_panel).pack(side="right", padx=6, pady=4)
        self.notes_txt = tk.Text(self.notes_frame, height=8, width=38, wrap="word", font=("Segoe UI", 10))
        self.notes_txt.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        row = tk.Frame(self.notes_frame, bg=NOTE_YELLOW)
        row.pack(fill="x", padx=8, pady=(0, 8))
        ttk.Button(row, text="Save", command=self._save_current_note_text).pack(side="right")

    def _place_note_panel(self):
        self.notes_frame.place(relx=1.0, rely=1.0, x=-12, y=-12, anchor="se")
        self.note_panel_visible = True

    def _hide_note_panel(self):
        self._save_current_note_text()
        self.notes_frame.place_forget()
        self.note_panel_visible = False

    def _toggle_notes(self):
        if self.note_panel_visible:
            self._hide_note_panel()
        else:
            self.note_title_lbl.config(text="Notes")
            self._place_note_panel()

    def _selection_widget_and_range(self):
        widget = self.active_text_widget or self.focus_get()
        if not isinstance(widget, tk.Text):
            return None, None, None
        try:
            start = widget.index("sel.first")
            end = widget.index("sel.last")
        except Exception:
            return widget, None, None
        return widget, start, end

    def _highlight_selection(self, mode):
        widget, start, end = self._selection_widget_and_range()
        if not widget or not start or not end:
            return
        widget.config(state="normal")
        if mode == "add":
            widget.tag_add("hl", start, end)
        else:
            widget.tag_remove("hl", start, end)
            widget.tag_remove("hl_note", start, end)
        widget.config(state="disabled")
        try:
            widget.tag_remove("sel", "1.0", "end")
        except Exception:
            pass

    def _add_note_to_selection(self):
        widget, start, end = self._selection_widget_and_range()
        if not widget or not start or not end:
            return
        self.note_counter += 1
        tag = f"note_hl_{self.note_counter}"
        widget.config(state="normal")
        widget.tag_configure(tag, background=HL_YELLOW, underline=True)
        widget.tag_add(tag, start, end)
        widget.tag_add("hl_note", start, end)
        widget.tag_bind(tag, "<Button-1>", lambda _e, t=tag, w=widget: self._open_note_for_tag(w, t))
        widget.config(state="disabled")
        self.notes_by_part[self.current_part][tag] = {"widget": widget, "range": (start, end), "text": ""}
        self._open_note_for_tag(widget, tag)
        try:
            widget.tag_remove("sel", "1.0", "end")
        except Exception:
            pass

    def _open_note_for_tag(self, widget, tag):
        data = self.notes_by_part.get(self.current_part, {}).get(tag)
        if not data:
            return
        self.current_note_tag = tag
        self.current_note_widget = widget
        start, end = data["range"]
        preview = widget.get(start, end).strip()[:36]
        self.note_title_lbl.config(text=f"Notes - {preview}")
        self.notes_txt.delete("1.0", "end")
        self.notes_txt.insert("1.0", data.get("text", ""))
        self._place_note_panel()

    def _save_current_note_text(self):
        if not self.current_note_tag:
            return
        data = self.notes_by_part.get(self.current_part, {}).get(self.current_note_tag)
        if not data:
            return
        data["text"] = self.notes_txt.get("1.0", "end").rstrip("\n")

    def _start_initial_audio(self):
        self.startup_audio_job = None
        self._play_part_audio(1)

    def _tick(self):
        self.timer_job = None
        minutes, seconds = divmod(self.remaining_seconds, 60)
        self.timer_label.config(text=f"{minutes:02d}:{seconds:02d}")
        if self.remaining_seconds > 0:
            self.remaining_seconds -= 1
            self.timer_job = self.after(1000, self._tick)
        else:
            self._submit()

    def _play_part_audio(self, part):
        if part in self.started_audio_parts:
            return
        path = AUDIO_FILES.get(part)
        if not path or not os.path.exists(path):
            messagebox.showerror("Audio error", f"Audio for Part {part} was not found.")
            return
        try:
            self.audio.play(path)
            self.audio_part = part
            self.started_audio_parts.add(part)
            if self.current_part != part:
                self._show_part(part, play_audio=False)
            self._schedule_audio_monitor()
        except Exception as exc:
            messagebox.showerror("Audio error", f"Could not open:\n{path}\n\n{exc}")

    def _schedule_audio_monitor(self):
        if self.audio_monitor_job:
            self.after_cancel(self.audio_monitor_job)
        self.audio_monitor_job = self.after(1000, self._monitor_audio_progress)

    def _monitor_audio_progress(self):
        self.audio_monitor_job = None
        if self.audio_part is None:
            return
        try:
            status = self.audio.status()
        except Exception:
            return
        if status == "stopped":
            next_part = self.audio_part + 1
            if next_part <= 4:
                self._play_part_audio(next_part)
            return
        self._schedule_audio_monitor()

    def _pause_audio(self):
        try:
            self.audio.pause()
        except Exception as exc:
            messagebox.showerror("Audio error", str(exc))

    def _stop_audio(self):
        try:
            self.audio.stop()
        except Exception as exc:
            messagebox.showerror("Audio error", str(exc))

    def _submit(self):
        score = 0
        details = []
        group_questions = {q for group in ORDERLESS_GROUPS for q in group}

        for q in range(1, 41):
            user = self.answers[q].get().strip()
            correct = ANSWER_KEY[q]
            ok = self._is_correct(q, user, correct)
            if ok:
                score += 1
            if not ok:
                if q in group_questions:
                    details.append(f"{q}. Your answer: {user or '-'} | Correct group answer: {self._correct_text(correct)}")
                else:
                    details.append(f"{q}. Your answer: {user or '-'} | Correct: {self._correct_text(correct)}")

        band = self._band(score)
        message = f"Score: {score}/40\nEstimated band: {band}\n\n"
        if details:
            message += "Review:\n" + "\n".join(details[:18])
            if len(details) > 18:
                message += f"\n...and {len(details) - 18} more."
        else:
            message += "Perfect score."
        return None

    def _is_correct(self, q, user, correct):
        for group in ORDERLESS_GROUPS:
            if q in group:
                expected = sorted(clean_answer(ANSWER_KEY[n]).upper() for n in group)
                actual = sorted(clean_answer(self.answers[n].get()).upper() for n in group)
                return actual == expected and all(actual)
        normalized = clean_answer(user)
        if isinstance(correct, list):
            return normalized in [clean_answer(item) for item in correct]
        return normalized == clean_answer(correct)

    def _correct_text(self, correct):
        if isinstance(correct, list):
            return " / ".join(str(item) for item in correct)
        return str(correct)

    def _band(self, score):
        if score >= 39:
            return "9.0"
        if score >= 37:
            return "8.5"
        if score >= 35:
            return "8.0"
        if score >= 32:
            return "7.5"
        if score >= 30:
            return "7.0"
        if score >= 26:
            return "6.5"
        if score >= 23:
            return "6.0"
        if score >= 18:
            return "5.5"
        if score >= 16:
            return "5.0"
        return "Below 5.0"

    def _on_close(self):
        for job_name in ("startup_audio_job", "timer_job", "audio_monitor_job"):
            job = getattr(self, job_name, None)
            if job:
                try:
                    self.after_cancel(job)
                except tk.TclError:
                    pass
                setattr(self, job_name, None)
        self.audio.close()
        self.destroy()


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
    app = ListeningApp()
    app.mainloop()
