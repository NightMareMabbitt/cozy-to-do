import tkinter as tk
from config.fonts import FONTS
from config.constants import SPACING

class GoalsPanel:
  def __init__(self, parent, colors, goal_manager):
    self.parent = parent
    self.colors = colors
    self.goal_manager = goal_manager

    self.panel = None
    self.goals_frame = None

  def create_panel(self):
    self.panel = tk.Frame(self.parent, bg=self.colors.get('card_bg'))
    self.panel.pack(side='left', fill='both', expand=True, padx=(0, SPACING['md']), pady=SPACING['md'])

    self.create_header_image()

    tk.Label(self.panel, text="Focus on progress, not perfection",
                font=FONTS['heading'],
                fg=self.colors.get('text_primary'),
                bg=self.colors.get('card_bg'),
                wraplength=320).pack(anchor='w', padx=SPACING['lg'], pady=(0, SPACING['md']))

    self.create_input_section()

    self.goals_frame = tk.Frame(self.panel, bg=self.colors.get('card_bg'))
    self.goals_frame.pack(fill='both', expand=True, padx=SPACING['lg'])

    self.load_goals()

    self.create_footer()

    self.create_collapsible_section("Focus Timer")
    self.create_collapsible_section("Focus Sounds")

  def create_header_image(self):
        """Create header image placeholder."""
        img_frame = tk.Frame(self.panel, 
                            bg=self.colors.get('image_placeholder'), 
                            height=180)
        img_frame.pack(fill='x', padx=SPACING['lg'], 
                      pady=(SPACING['lg'], SPACING['md']))
        img_frame.pack_propagate(False)
        
        tk.Label(img_frame, text="🎨",
                font=FONTS['icon_large'],
                bg=self.colors.get('image_placeholder')).pack(expand=True)
    
  def create_input_section(self):
        """Create goal input section."""
        input_frame = tk.Frame(self.panel, bg=self.colors.get('card_bg'))
        input_frame.pack(fill='x', padx=SPACING['lg'], pady=(0, SPACING['md']))
        
        self.entry = tk.Entry(input_frame, font=FONTS['body'],
                             bg=self.colors.get('timer_bg'),
                             fg=self.colors.get('text_primary'),
                             relief='flat', bd=0)
        self.entry.insert(0, "Add a new goal...")
        self.entry.pack(side='left', fill='x', expand=True, 
                       ipady=12, padx=(0, SPACING['sm']))
        self.entry.bind('<Return>', lambda e: self.add_goal())
        
        # Add button
        add_btn = tk.Label(input_frame, text="✚",
                          font=FONTS['icon_small'],
                          bg=self.colors.get('accent'),
                          fg='white', width=3, height=1,
                          cursor='hand2')
        add_btn.pack(side='right')
        add_btn.bind('<Button-1>', lambda e: self.add_goal())
    
  def create_goal_item(self, goal_text, completed=False):
        """Create a goal checkbox item."""
        item = tk.Frame(self.goals_frame, bg=self.colors.get('card_bg'))
        item.pack(fill='x', pady=SPACING['xs'])
        
        # Checkbox
        check_text = "☑" if completed else "☐"
        check_color = self.colors.get('success') if completed else self.colors.get('text_muted')
        
        check = tk.Label(item, text=check_text,
                        font=FONTS['icon_small'],
                        fg=check_color,
                        bg=self.colors.get('card_bg'),
                        cursor='hand2')
        check.pack(side='left', padx=(0, 12))
        check.bind('<Button-1>', lambda e: self.toggle_goal(goal_text))
        
        # Text
        text_font = FONTS['body'] if not completed else ('Segoe UI', 13, 'overstrike')
        text_color = self.colors.get('text_primary') if not completed else self.colors.get('text_muted')
        
        label = tk.Label(item, text=goal_text,
                        font=text_font,
                        fg=text_color,
                        bg=self.colors.get('card_bg'),
                        anchor='w')
        label.pack(side='left', fill='x', expand=True)
    
  def create_footer(self):
        """Create footer with goal count."""
        remaining = len([g for g in self.goal_manager.get_today_goals() if not g.get('completed')])
        total = len(self.goal_manager.get_today_goals())
        
        tk.Label(self.panel, text=f"{remaining} of {total} goals remaining",
                font=FONTS['small'],
                fg=self.colors.get('text_muted'),
                bg=self.colors.get('card_bg')).pack(anchor='w', 
                                                    padx=SPACING['lg'], 
                                                    pady=SPACING['md'])
    
  def create_collapsible_section(self, title):
        """Create collapsible section."""
        section = tk.Frame(self.panel, bg=self.colors.get('timer_bg'),
                          cursor='hand2')
        section.pack(fill='x', padx=SPACING['lg'], pady=SPACING['xs'])
        
        tk.Label(section, text=title,
                font=FONTS['body'],
                fg=self.colors.get('text_primary'),
                bg=self.colors.get('timer_bg'),
                anchor='w').pack(side='left', padx=SPACING['md'], pady=12)
        
        tk.Label(section, text="⌄",
                font=FONTS['body'],
                fg=self.colors.get('text_secondary'),
                bg=self.colors.get('timer_bg')).pack(side='right', padx=SPACING['md'])
    
  def add_goal(self):
        """Add a new goal."""
        text = self.entry.get().strip()
        if text and text != "Add a new goal...":
            self.goal_manager.add_goal(text)
            self.entry.delete(0, tk.END)
            self.entry.insert(0, "Add a new goal...")
            self.load_goals()
    
  def toggle_goal(self, goal_text):
        """Toggle goal completion."""
        self.goal_manager.mark_goals_complete([goal_text])
        self.load_goals()
    
  def load_goals(self):
        """Load and display goals."""
        # Clear existing goals
        for widget in self.goals_frame.winfo_children():
            widget.destroy()
        
        # Load goals from manager
        for goal in self.goal_manager.get_today_goals():
            self.create_goal_item(goal['text'], goal.get('completed', False))