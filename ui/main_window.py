import tkinter as tk
from tkinter import messagebox
import sys
from datetime import datetime, timedelta

from config.theme import CozyTheme
from config.fonts import FONTS
from config.constants import SPACING, SOUNDS

from ui.widgets import RoundedButton, EmptyStateLabel
from ui.dialogs import LastWeeksGoalsDialog
from managers.goal_manager import GoalManager
from utils.system import detect_sytem_dark_mode, setup_dpi_awareness
from utils.ambient_audio import AmbientAudio


class ToDoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Cozy Focus")
        self.root.geometry("1200x780")
        self.root.minsize(900, 680)

        setup_dpi_awareness()

        self.theme = CozyTheme()
        self.dark_mode = detect_sytem_dark_mode()

        self.goal_manager = GoalManager()
        self.today = self.goal_manager.today
        self.index_to_text = {}
        self.pomodoro_seconds = 25 * 60
        self.pomodoro_total = 25 * 60
        self.pomodoro_running = False
        self.pomodoro_after_id = None
        self.active_sound = None
        self.selected_sound = "rainy"

        # Initialize ambient audio
        self.ambient_audio = AmbientAudio()

        self.create_main_ui()
        self.apply_current_theme()
        self.root.protocol("WM_DELETE_WINDOW", self.close_app)

        if sys.platform == 'darwin':
            self.root.after(1000, self.check_system_theme)

    def get_current_colours(self):
        return self.theme.dark if self.dark_mode else self.theme.light

    def apply_current_theme(self):
        colours = self.get_current_colours()
        self.root.configure(bg=colours['bg_primary'])
        for widget in (self.main_container, self.header_frame):
            widget.configure(bg=colours['bg_primary'])
        for widget in (self.goals_card, self.timer_card, self.sounds_card):
            widget.configure(bg=colours['card'], highlightbackground=colours['border_light'])

        self.app_title.configure(bg=colours['bg_primary'], fg=colours['text_secondary'])
        self.app_subtitle.configure(bg=colours['bg_primary'], fg=colours['text_muted'])
        self.toggle_button.configure(
            bg=colours['surface'],
            fg=colours['accent'],
            activebackground=colours['hover'],
            activeforeground=colours['accent'],
        )

        for widget in (self.goals_title, self.timer_title, self.sounds_title):
            widget.configure(bg=colours['card'], fg=colours['text_secondary'])
        self.goal_banner.configure(bg=colours['image_placeholder'])
        self.goal_banner_icon.configure(bg=colours['image_placeholder'])
        self.goal_banner_text.configure(bg=colours['image_placeholder'], fg=colours['text_secondary'])
        self.goal_input_row.configure(bg=colours['card'])
        self.entry.configure(
            bg=colours['bg_secondary'],
            fg=colours['text_primary'],
            insertbackground=colours['text_primary'],
            highlightbackground=colours['border_light'],
        )
        self.add_button.configure(
            bg=colours['accent_hover'],
            fg='#FFFFFF',
            activebackground=colours['accent'],
        )
        self.goal_items_frame.configure(bg=colours['card'])
        self.goal_count_label.configure(bg=colours['card'], fg=colours['text_muted'])
        self.goals_separator.configure(bg=colours['border_light'])
        self.history_frame.configure(bg=colours['card'])
        for button in (self.import_week_button, self.view_week_button):
            button.configure(
                bg=colours['bg_secondary'],
                fg=colours['text_secondary'],
                activebackground=colours['hover'],
            )

        self.timer_canvas.configure(bg=colours['card'])
        self.timer_canvas.itemconfigure('ring', outline=colours['border_light'])
        self.timer_canvas.itemconfigure('timer_text', fill=colours['text_primary'])
        self.timer_canvas.itemconfigure('timer_status', fill=colours['text_muted'])
        self.draw_timer_progress()
        for button in self.duration_buttons:
            selected = button.cget('text') == f"{self.pomodoro_total // 60} min"
            button.configure(
                bg=colours['accent'] if selected else colours['bg_secondary'],
                fg='#FFFFFF' if selected else colours['text_secondary'],
                activebackground=colours['accent_hover'] if selected else colours['hover'],
            )
        self.pomodoro_start_button.configure(
            bg=colours['accent_hover'],
            fg='#FFFFFF',
            activebackground=colours['accent'],
        )
        self.pomodoro_reset_button.configure(
            bg=colours['card'],
            fg=colours['text_secondary'],
            activebackground=colours['hover'],
            highlightbackground=colours['border_light'],
        )

        self.sound_player_frame.configure(bg=colours['bg_secondary'], highlightbackground=colours['border'])
        self.sound_player_icon.configure(bg=colours['bg_secondary'])
        self.sound_player_title.configure(bg=colours['bg_secondary'], fg=colours['text_primary'])
        self.sound_player_subtitle.configure(bg=colours['bg_secondary'], fg=colours['text_muted'])
        self.sound_player_button.configure(
            bg=colours['accent_hover'],
            fg='#FFFFFF',
            activebackground=colours['accent'],
        )
        self.sound_grid.configure(bg=colours['card'])
        self.available_sounds_label.configure(bg=colours['card'], fg=colours['text_muted'])
        for name, button in self.sound_buttons.items():
            selected = name == self.selected_sound
            button.configure(
                bg=colours['hover'] if selected else colours['card'],
                highlightbackground=colours['accent_hover'] if selected else colours['border_light'],
            )
            for index, child in enumerate(button.winfo_children()):
                child.configure(bg=colours['hover'] if selected else colours['card'])
                if child.winfo_class() == 'Label':
                    foreground = colours['text_muted'] if index == 2 else colours['text_primary']
                    child.configure(fg=foreground)

        self.load_todays_goals()

    def toggle_theme(self):
        self.dark_mode = not self.dark_mode
        emoji = "☀️" if self.dark_mode else "🌙"
        if hasattr(self, 'toggle_button'):
            self.toggle_button.configure(text=emoji)
        self.apply_current_theme()

    def check_system_theme(self):
        try:
            new_dark = detect_sytem_dark_mode()
            if new_dark != self.dark_mode:
                self.dark_mode = new_dark
                self.apply_current_theme()
        finally:
            # poll again
            self.root.after(2000, self.check_system_theme)

    def create_main_ui(self):
        colours = self.get_current_colours()
        self.main_container = tk.Frame(self.root, bg=colours['bg_primary'])
        self.main_container.pack(fill='both', expand=True, padx=28, pady=20)

        self.header_frame = tk.Frame(self.main_container, bg=colours['bg_primary'])
        self.header_frame.pack(fill='x', pady=(0, 22))
        title_block = tk.Frame(self.header_frame, bg=colours['bg_primary'])
        title_block.pack(side='left')
        self.app_title = tk.Label(
            title_block,
            text="Cozy Focus",
            font=FONTS['hero'],
            fg=colours['text_secondary'],
            bg=colours['bg_primary'],
        )
        self.app_title.pack(anchor='w')
        self.app_subtitle = tk.Label(
            title_block,
            text="Your peaceful productivity companion",
            font=FONTS['body'],
            fg=colours['text_muted'],
            bg=colours['bg_primary'],
        )
        self.app_subtitle.pack(anchor='w', pady=(4, 0))

        mode_emoji = "☀️" if self.dark_mode else "🌙"
        self.toggle_button = tk.Button(
            self.header_frame,
            text=mode_emoji,
            command=self.toggle_theme,
            font=('Arial', 16),
            bg=colours['surface'],
            fg=colours['accent'],
            activebackground=colours['hover'],
            activeforeground=colours['accent'],
            relief="flat",
            bd=0,
            width=3,
            height=1,
            cursor="hand2"
        )
        self.toggle_button.place(relx=1.0, rely=0, anchor="ne")
        columns = tk.Frame(self.main_container, bg=colours['bg_primary'])
        columns.pack(fill='both', expand=True)
        for column in range(3):
            columns.grid_columnconfigure(column, weight=1, uniform='dashboard')
        columns.grid_rowconfigure(0, weight=1)

        self.goals_card = self.create_dashboard_card(columns, 0)
        self.timer_card = self.create_dashboard_card(columns, 1)
        self.sounds_card = self.create_dashboard_card(columns, 2)
        self.create_goals_panel(self.goals_card)
        self.create_timer_panel(self.timer_card)
        self.create_sounds_panel(self.sounds_card)
        self.load_todays_goals()
        self.suggest_yesterdays_goals()

    def create_dashboard_card(self, parent, column):
        colours = self.get_current_colours()
        card = tk.Frame(
            parent,
            bg=colours['card'],
            highlightthickness=1,
            highlightbackground=colours['border_light'],
            padx=22,
            pady=22,
        )
        card.grid(row=0, column=column, sticky='nsew', padx=(0 if column == 0 else 10, 10 if column < 2 else 0))
        return card

    def create_goals_panel(self, card):
        colours = self.get_current_colours()
        self.goals_title = tk.Label(
            card,
            text="Today is full of possibility",
            font=FONTS['title'],
            fg=colours['text_secondary'],
            bg=colours['card'],
            anchor='w',
        )
        self.goals_title.pack(fill='x', pady=(0, 16))

        self.goal_banner = tk.Frame(card, bg=colours['image_placeholder'], height=116)
        self.goal_banner.pack(fill='x', pady=(0, 14))
        self.goal_banner.pack_propagate(False)
        self.goal_banner_icon = tk.Label(
            self.goal_banner,
            text="☕",
            font=FONTS['icon_large'],
            bg=colours['image_placeholder'],
        )
        self.goal_banner_icon.pack(expand=True)
        self.goal_banner_text = tk.Label(
            self.goal_banner,
            text="A little space to focus",
            font=FONTS['small'],
            bg=colours['image_placeholder'],
            fg=colours['text_secondary'],
        )
        self.goal_banner_text.pack(pady=(0, 10))

        self.goal_input_row = tk.Frame(card, bg=colours['card'])
        self.goal_input_row.pack(fill='x', pady=(0, 8))
        self.entry = tk.Entry(
            self.goal_input_row,
            font=FONTS['body'],
            bg=colours['bg_secondary'],
            fg=colours['text_muted'],
            insertbackground=colours['text_primary'],
            relief='flat',
            bd=0,
            highlightthickness=1,
            highlightbackground=colours['border_light'],
        )
        self.entry.insert(0, "Add a new goal...")
        self.entry.pack(side='left', fill='x', expand=True, ipady=10, padx=(0, 8))
        self.entry.bind('<FocusIn>', self.clear_goal_placeholder)
        self.entry.bind('<FocusOut>', self.restore_goal_placeholder)
        self.entry.bind('<Return>', self.add_goal_event)
        self.add_button = tk.Button(
            self.goal_input_row,
            text="+",
            command=self.add_goal,
            font=FONTS['title'],
            bg=colours['accent_hover'],
            fg='#FFFFFF',
            activebackground=colours['accent'],
            activeforeground='#FFFFFF',
            relief='flat',
            bd=0,
            cursor='hand2',
            width=3,
        )
        self.add_button.pack(side='right', fill='y')

        self.goal_items_frame = tk.Frame(card, bg=colours['card'])
        self.goal_items_frame.pack(fill='both', expand=True, pady=(0, 12))
        self.empty_label = tk.Label(
            self.goal_items_frame,
            text="No goals yet. Add one above!",
            font=FONTS['body'],
            fg=colours['text_muted'],
            bg=colours['card'],
        )
        self.goals_separator = tk.Frame(card, bg=colours['border_light'], height=1)
        self.goals_separator.pack(fill='x', pady=(8, 12))
        self.goal_count_label = tk.Label(
            card,
            text="",
            font=FONTS['small'],
            fg=colours['text_muted'],
            bg=colours['card'],
            anchor='w',
        )
        self.goal_count_label.pack(fill='x', pady=(0, 12))

        self.history_frame = tk.Frame(card, bg=colours['card'])
        self.history_frame.pack(fill='x')
        for column in range(2):
            self.history_frame.grid_columnconfigure(column, weight=1, uniform='history')
        self.import_week_button = tk.Button(
            self.history_frame,
            text="Import last week",
            command=self.import_last_week_goals,
            font=FONTS['small'],
            bg=colours['bg_secondary'],
            fg=colours['text_secondary'],
            activebackground=colours['hover'],
            relief='flat',
            bd=0,
            cursor='hand2',
            padx=4,
            pady=8,
        )
        self.import_week_button.grid(row=0, column=0, sticky='ew', padx=(0, 4))
        self.view_week_button = tk.Button(
            self.history_frame,
            text="Goal history",
            command=self.show_last_week_overlay,
            font=FONTS['small'],
            bg=colours['bg_secondary'],
            fg=colours['text_secondary'],
            activebackground=colours['hover'],
            relief='flat',
            bd=0,
            cursor='hand2',
            padx=4,
            pady=8,
        )
        self.view_week_button.grid(row=0, column=1, sticky='ew', padx=(4, 0))

    def create_timer_panel(self, card):
        colours = self.get_current_colours()
        self.timer_title = tk.Label(
            card,
            text="Focus Session",
            font=FONTS['title'],
            fg=colours['text_secondary'],
            bg=colours['card'],
        )
        self.timer_title.pack(pady=(0, 20))

        self.timer_canvas = tk.Canvas(card, width=250, height=250, bg=colours['card'], highlightthickness=0)
        self.timer_canvas.pack(pady=(0, 18))
        self.timer_canvas.create_oval(17, 17, 233, 233, outline=colours['border_light'], width=7, tags='ring')
        self.timer_canvas.create_arc(
            17, 17, 233, 233,
            start=90,
            extent=0,
            style='arc',
            outline=colours['accent'],
            width=7,
            tags='progress',
        )
        self.timer_canvas.create_text(
            125, 112,
            text="25:00",
            font=FONTS['timer_large'],
            fill=colours['text_primary'],
            tags='timer_text',
        )
        self.timer_canvas.create_text(
            125, 153,
            text="Ready to focus",
            font=FONTS['small'],
            fill=colours['text_muted'],
            tags='timer_status',
        )

        controls = tk.Frame(card, bg=colours['card'])
        controls.pack(pady=(0, 16))
        self.pomodoro_start_button = tk.Button(
            controls,
            text="▷  Start",
            command=self.toggle_pomodoro,
            font=FONTS['body_bold'],
            bg=colours['accent_hover'],
            fg='#FFFFFF',
            activebackground=colours['accent'],
            relief='flat',
            bd=0,
            cursor='hand2',
            padx=18,
            pady=10,
        )
        self.pomodoro_start_button.pack(side='left', padx=(0, 8))
        self.pomodoro_reset_button = tk.Button(
            controls,
            text="↶  Reset",
            command=self.reset_pomodoro,
            font=FONTS['body_bold'],
            bg=colours['card'],
            fg=colours['text_secondary'],
            activebackground=colours['hover'],
            relief='flat',
            bd=0,
            highlightthickness=1,
            highlightbackground=colours['border_light'],
            cursor='hand2',
            padx=18,
            pady=9,
        )
        self.pomodoro_reset_button.pack(side='left')

        self.duration_buttons = []
        duration_row = tk.Frame(card, bg=colours['card'])
        duration_row.pack()
        for minutes in (25, 15, 5):
            button = tk.Button(
                duration_row,
                text=f"{minutes} min",
                command=lambda duration=minutes: self.set_pomodoro_duration(duration),
                font=FONTS['button'],
                bg=colours['accent'] if minutes == 25 else colours['bg_secondary'],
                fg='#FFFFFF' if minutes == 25 else colours['text_secondary'],
                activebackground=colours['accent_hover'],
                relief='flat',
                bd=0,
                cursor='hand2',
                padx=10,
                pady=8,
            )
            button.pack(side='left', padx=4)
            self.duration_buttons.append(button)

    def create_sounds_panel(self, card):
        colours = self.get_current_colours()
        self.sounds_title = tk.Label(
            card,
            text="Focus Sounds",
            font=FONTS['title'],
            fg=colours['text_secondary'],
            bg=colours['card'],
            anchor='w',
        )
        self.sounds_title.pack(fill='x', pady=(0, 16))

        self.sound_player_frame = tk.Frame(
            card,
            bg=colours['bg_secondary'],
            highlightthickness=1,
            highlightbackground=colours['border'],
            padx=14,
            pady=12,
        )
        self.sound_player_frame.pack(fill='x', pady=(0, 18))
        self.sound_player_icon = tk.Label(
            self.sound_player_frame,
            text="🌧️",
            font=FONTS['icon_medium'],
            bg=colours['bg_secondary'],
        )
        self.sound_player_icon.pack(pady=(0, 4))
        self.sound_player_title = tk.Label(
            self.sound_player_frame,
            text="Rainy Day",
            font=FONTS['body_bold'],
            fg=colours['text_primary'],
            bg=colours['bg_secondary'],
        )
        self.sound_player_title.pack()
        self.sound_player_subtitle = tk.Label(
            self.sound_player_frame,
            text="Gentle rain sounds",
            font=FONTS['small'],
            fg=colours['text_muted'],
            bg=colours['bg_secondary'],
        )
        self.sound_player_subtitle.pack(pady=(3, 10))
        self.sound_player_button = tk.Button(
            self.sound_player_frame,
            text="▷",
            command=self.toggle_selected_sound,
            font=FONTS['title'],
            bg=colours['accent_hover'],
            fg='#FFFFFF',
            activebackground=colours['accent'],
            relief='flat',
            bd=0,
            cursor='hand2',
            width=3,
            height=1,
        )
        self.sound_player_button.pack()

        self.available_sounds_label = tk.Label(
            card,
            text="Available Sounds",
            font=FONTS['small'],
            fg=colours['text_muted'],
            bg=colours['card'],
            anchor='w',
        )
        self.available_sounds_label.pack(fill='x', pady=(0, 8))
        self.sound_grid = tk.Frame(card, bg=colours['card'])
        self.sound_grid.pack(fill='both', expand=True)
        for column in range(2):
            self.sound_grid.grid_columnconfigure(column, weight=1, uniform='sound')
        self.sound_buttons = {}
        self.sound_definitions = (
            ("rainy", "🌧️", "Rainy Day", "Gentle rain sounds"),
            ("coffee", "☕", "Coffee Shop", "Ambient cafe noise"),
            ("forest", "🌲", "Forest Breeze", "Nature sounds"),
            ("ocean", "🌊", "Ocean Waves", "Calming waves"),
            ("jazz", "🎷", "Night Jazz", "Soft jazz music"),
            ("white", "〰️", "White Noise", "Pure focus"),
        )
        for index, (name, icon, title, subtitle) in enumerate(self.sound_definitions):
            selected = name == self.selected_sound
            button = tk.Frame(
                self.sound_grid,
                bg=colours['hover'] if selected else colours['card'],
                highlightthickness=1,
                highlightbackground=colours['accent_hover'] if selected else colours['border_light'],
                cursor='hand2',
                padx=8,
                pady=7,
            )
            button.grid(
                row=index // 2,
                column=index % 2,
                sticky='nsew',
                padx=(0 if index % 2 == 0 else 4, 4 if index % 2 == 0 else 0),
                pady=4,
            )
            icon_label = tk.Label(button, text=icon, font=FONTS['body'], bg=button.cget('bg'))
            icon_label.pack(anchor='w')
            title_label = tk.Label(
                button,
                text=title,
                font=FONTS['button'],
                fg=colours['text_primary'],
                bg=button.cget('bg'),
                anchor='w',
            )
            title_label.pack(fill='x', pady=(2, 0))
            subtitle_label = tk.Label(
                button,
                text=subtitle,
                font=FONTS['small'],
                fg=colours['text_muted'],
                bg=button.cget('bg'),
                anchor='w',
            )
            subtitle_label.pack(fill='x', pady=(1, 0))
            button.bind('<Button-1>', lambda event, preset=name: self.select_ambient_sound(preset))
            for child in button.winfo_children():
                child.bind('<Button-1>', lambda event, preset=name: self.select_ambient_sound(preset))
            self.sound_buttons[name] = button


    def update_empty_state(self):
        if not self.index_to_text:
            self.empty_label.pack(expand=True)
        else:
            self.empty_label.pack_forget()

    def load_todays_goals(self):
        for widget in self.goal_items_frame.winfo_children():
            if widget is not self.empty_label:
                widget.destroy()
        self.empty_label.pack_forget()

        self.index_to_text = {}
        colours = self.get_current_colours()
        todays_goals = [
            goal for goal in self.goal_manager.goals
            if goal['date'] == self.goal_manager.today
        ]

        for idx, goal in enumerate(todays_goals):
            text = goal['text']
            self.index_to_text[idx] = text
            row = tk.Frame(
                self.goal_items_frame,
                bg=colours['surface'],
                highlightthickness=1,
                highlightbackground=colours['border_light'],
                padx=10,
                pady=9,
                cursor='hand2',
            )
            row.pack(fill='x', pady=3)
            completed = goal.get('completed', False)
            check = tk.Label(
                row,
                text="☑" if completed else "☐",
                font=FONTS['body'],
                fg=colours['success'] if completed else colours['border'],
                bg=colours['surface'],
                cursor='hand2',
            )
            check.pack(side='left', padx=(0, 10))
            label = tk.Label(
                row,
                text=text,
                font=FONTS['body'] if not completed else FONTS['body'] + ('overstrike',),
                fg=colours['text_primary'] if not completed else colours['text_muted'],
                bg=colours['surface'],
                anchor='w',
                cursor='hand2',
            )
            label.pack(side='left', fill='x', expand=True)
            if not completed:
                toggle = lambda event, goal_text=text: self.complete_goal(goal_text)
                for widget in (row, check, label):
                    widget.bind('<Button-1>', toggle)

        remaining = sum(not goal.get('completed', False) for goal in todays_goals)
        self.goal_count_label.configure(
            text=f"{remaining} of {len(todays_goals)} goals remaining"
        )

        self.update_empty_state()

    def clear_goal_placeholder(self, event=None):
        if self.entry.get() == "Add a new goal...":
            self.entry.delete(0, tk.END)
            self.entry.configure(fg=self.get_current_colours()['text_primary'])

    def restore_goal_placeholder(self, event=None):
        if not self.entry.get().strip():
            colours = self.get_current_colours()
            self.entry.insert(0, "Add a new goal...")
            self.entry.configure(fg=colours['text_muted'])

    def add_goal_event(self, event):
        self.add_goal()

    def add_goal(self):
        text = self.entry.get().strip()
        if text and text != "Add a new goal...":
            try:
                self.goal_manager.add_goal(text)
                self.entry.delete(0, tk.END)
                self.load_todays_goals()
                self.entry.configure(fg=self.get_current_colours()['text_primary'])
                self.add_button.configure(text="✓")

                def reset():
                    self.add_button.configure(text="+")

                self.root.after(1000, reset)
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add goal: {str(e)}")

    def complete_goal(self, goal_text):
        self.goal_manager.mark_goals_complete([goal_text])
        self.load_todays_goals()

    def suggest_yesterdays_goals(self):
        try:
            yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
            incomplete_goals = [
                g for g in self.goal_manager.goals
                if g["date"] == yesterday and not g["completed"]
            ]

            if incomplete_goals:
                incomplete_goals = [g["text"] for g in incomplete_goals]
                msg = "You didn't complete these goals yesterday:\n\n"
                msg += "\n".join(f"- {text}" for text in incomplete_goals)
                msg += "\n\nConsider adding them again today?"

                if messagebox.askyesno("Yesterday's Goals", msg):
                    imported = self.goal_manager.get_incomplete_yesterday_goals()
                    self.load_todays_goals()
                
        except Exception as e:
            pass

    def import_last_week_goals(self):
        imported = self.goal_manager.import_last_week_goals()
        if imported:
            messagebox.showinfo("Imported", f"Imported {len(imported)} goals from last week!")
        else:
            messagebox.showinfo("All caught up", "No incomplete goals from last week to import!")
        self.load_todays_goals()
    
    def show_last_week_overlay(self):
        colours = self.get_current_colours()

        overlay = tk.Toplevel(self.root)
        overlay.title("Last Week's Goals")
        overlay.geometry("520x600")
        overlay.configure(bg=colours['bg_primary'])
        overlay.transient(self.root)
        overlay.grab_set()
        

        #Main Container
        main = tk.Frame(overlay, bg=colours['bg_primary'])
        main.pack(fill="both", expand=True, padx=20, pady=20)

        #Header
        header = tk.Frame(main, bg=colours['bg_primary'])
        header.pack(fill="x", pady=(0, SPACING['lg']))

        tk.Label(
            header, 
            text="Last Week's Goals",
            font=FONTS['title'],
            bg=colours['bg_primary'],
            fg=colours['text_primary']
        ).pack()

        #Content Card
        content= tk.Frame(main, bg=colours['card'])
        content.pack(fill="both", expand=True)

        #Listbox
        list_frame = tk.Frame(content, bg=colours['card'])
        list_frame.pack(pady=SPACING['lg'],padx=SPACING['lg'], fill="both", expand=True)

        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.past_listbox = tk.Listbox(
            list_frame,
            yscrollcommand=scrollbar.set,
            font=FONTS['body'],
            selectbackground=colours['select_bg'],
            selectforeground=colours['text_primary'],
            bg=colours['surface'],
            fg=colours['text_primary'],
            relief="flat",
            bd=0,
            highlightthickness=2,
            highlightcolor=colours['accent'],
            highlightbackground=colours['border'],
            selectmode=tk.MULTIPLE
        )

        self.past_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.past_listbox.yview)

        #Load goals
        past_goals = self.goal_manager.get_incomplete_last_week_goals()
        self.past_goal_map = {}

        for i, goal in enumerate(past_goals):
            display = f"• {goal['text']}  ({goal['date']})"
            self.past_listbox.insert(tk.END, display)
            self.past_goal_map[i] = goal
        
        #Buttons
        btn_frame = tk.Frame(content, bg=colours['card'])
        btn_frame.pack(padx=SPACING['lg'], pady=(0, SPACING['lg']), fill= "x" )

        import_container = tk.Frame(btn_frame, bg=colours['card'])
        import_container.pack(pady=(0, SPACING['xs']))

        import_btn = RoundedButton(
            import_container,
            "Import Selected",
            lambda: self.import_selected_goals(overlay),
            colours['accent'],
            '#FFFFFF',
            colours['accent_hover'],
            width=240,
            height=42,
            parent_bg=colours['card']
        )
        import_btn.pack()

        close_container = tk.Frame(btn_frame, bg=colours['card'])
        close_container.pack()

        close_btn = RoundedButton(
            close_container,
            "Close",
            overlay.destroy,
            colours['button_secondary'],
            colours['text_primary'],
            colours['hover'],
            width=240,
            height=38,
            parent_bg=colours['card']
        )
        close_btn.pack()

    def import_selected_goals(self, overlay):
        selected = self.past_listbox.curselection()
        imported_texts = [self.past_goal_map[i]["text"] for i in selected]

        if imported_texts:
            for g in self.goal_manager.get_incomplete_last_week_goals():
                if g["text"] in imported_texts:
                    self.goal_manager.add_goal(g["text"], imported_from=g["date"])
            self.load_todays_goals()
            messagebox.showinfo("Success", f"Imported {len(imported_texts)} goal(s)!")

        
        overlay.destroy()

    def set_pomodoro_duration(self, minutes):
        if self.pomodoro_running:
            self.toggle_pomodoro()
        self.pomodoro_total = minutes * 60
        self.pomodoro_seconds = self.pomodoro_total
        self.update_pomodoro_display()
        self.timer_canvas.itemconfigure('timer_status', text="Ready to focus")
        colours = self.get_current_colours()
        for button in self.duration_buttons:
            selected = button.cget('text') == f"{minutes} min"
            button.configure(
                bg=colours['accent'] if selected else colours['bg_secondary'],
                fg='#FFFFFF' if selected else colours['text_secondary'],
                activebackground=colours['accent_hover'] if selected else colours['hover'],
            )

    def toggle_pomodoro(self):
        if self.pomodoro_running:
            self.pomodoro_running = False
            if self.pomodoro_after_id:
                self.root.after_cancel(self.pomodoro_after_id)
                self.pomodoro_after_id = None
            self.pomodoro_start_button.configure(text="▷  Start")
            self.timer_canvas.itemconfigure('timer_status', text="Paused")
        else:
            self.pomodoro_running = True
            self.pomodoro_start_button.configure(text="Ⅱ  Pause")
            self.timer_canvas.itemconfigure('timer_status', text="Focus in progress")
            self.tick_pomodoro()

    def tick_pomodoro(self):
        if not self.pomodoro_running:
            return
        if self.pomodoro_seconds > 0:
            self.pomodoro_seconds -= 1
            self.update_pomodoro_display()
            self.pomodoro_after_id = self.root.after(1000, self.tick_pomodoro)
        else:
            self.pomodoro_running = False
            self.pomodoro_start_button.configure(text="▷  Start")
            self.timer_canvas.itemconfigure('timer_status', text="Ready to focus")
            messagebox.showinfo("Time for a break", "The focus session is finished. Stretch and breathe!")

    def reset_pomodoro(self):
        if self.pomodoro_running:
            self.toggle_pomodoro()
        self.pomodoro_seconds = self.pomodoro_total
        self.update_pomodoro_display()
        self.timer_canvas.itemconfigure('timer_status', text="Ready to focus")

    def update_pomodoro_display(self):
        minutes = self.pomodoro_seconds // 60
        seconds = self.pomodoro_seconds % 60
        self.timer_canvas.itemconfigure('timer_text', text=f"{minutes:02d}:{seconds:02d}")
        self.draw_timer_progress()

    def draw_timer_progress(self):
        if not hasattr(self, 'timer_canvas'):
            return
        progress = (self.pomodoro_total - self.pomodoro_seconds) / self.pomodoro_total
        self.timer_canvas.itemconfigure(
            'progress',
            extent=-360 * progress,
            outline=self.get_current_colours()['accent'],
        )

    def select_ambient_sound(self, preset):
        sound = next((sound for sound in SOUNDS if sound['id'] == preset), None)
        if sound is None:
            raise ValueError(f"Unknown ambient sound: {preset}")

        colours = self.get_current_colours()
        self.selected_sound = preset
        self.active_sound = preset
        self.ambient_audio.play(preset)
        for name, button in self.sound_buttons.items():
            selected = name == preset
            bg = colours['hover'] if selected else colours['card']
            button.configure(
                bg=bg,
                highlightbackground=colours['accent_hover'] if selected else colours['border_light'],
            )
            for child in button.winfo_children():
                child.configure(bg=bg)
        self.sound_player_icon.configure(text=sound['icon'])
        self.sound_player_title.configure(text=sound['title'])
        self.sound_player_subtitle.configure(text=sound['subtitle'])
        self.sound_player_button.configure(text="Ⅱ")

    def toggle_selected_sound(self):
        if self.active_sound == self.selected_sound:
            self.stop_ambient_sound()
        else:
            self.select_ambient_sound(self.selected_sound)

    def stop_ambient_sound(self):
        self.active_sound = None
        self.ambient_audio.stop()
        self.sound_player_button.configure(text="▷")

    def close_app(self):
        self.ambient_audio.stop()
        if self.pomodoro_running:
            self.pomodoro_running = False
        if self.pomodoro_after_id:
            self.root.after_cancel(self.pomodoro_after_id)
            self.pomodoro_after_id = None
        self.root.destroy()




