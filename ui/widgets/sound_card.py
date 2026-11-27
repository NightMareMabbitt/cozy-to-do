import tkinter as tk
from config.fonts import FONTS
from config.constants import RADIUS

class SoundCard(tk.Frame):
  '''Soundcard widget for selecting sounds'''

  def __init__(self, parent, icon, title, subtitle, colors, is_selected=False, on_click=None):
    bg_color =colors.get('timer_bg') if is_selected else colors.get('card_bg')

    super().__init__(parent, bg=bg_color, relief='solid',
                     bd=2 if is_selected else 1,
                     highlightbackground=colors.get('border'),
                     cursor='hand2')
    
    self.colors = colors
    self.is_selected = is_selected
    self.on_click = on_click

    if on_click:
      self.bind('<Button-1>', lambda e: on_click())

    # Icon
    icon_label = tk.Label(self, text=icon, font=FONTS['icon_medium'],
                          bg=bg_color)
    icon_label.pack(pady=(16, 8))

    # Title
    title_label = tk.Label(self, text=title, 
                           font=FONTS['body_hold'], 
                           fg=colors.get('text_primary'),
                           bg=bg_color)
    title_label.pack()

    # Subtitle
    subtitle_label = tk.Label(self, text=subtitle,
                              font=FONTS['small'],
                              fg=colors.get('text_secondary'),
                              bg=bg_color)
    subtitle_label.pack(pady=(4, 16))

  def select(self):
    self.is_selected = True
    self.configure(bg=self.colors.get('timer_bg'), bd=2)
    for child in self.winfo.children():
      child.configure(bg=self.colors.get('timer_bg'))

  def deselect(self):
    self.is_selected = False
    self.configure(bg=self.colors.get('card_bg'), bd=1)
    for child in self.winfo.children():
      child.configure(bg=self.colors.get('card_bg'))


