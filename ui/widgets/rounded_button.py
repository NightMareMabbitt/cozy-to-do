import tkinter as tk
from config.fonts import FONTS
from config.constants import RADIUS

class RoundedButton(tk.Canvas):
  def __init__(self, parent, text, command, bg_color, text_color='#FFFFF', hover_color=None, **kwargs):
    width =kwargs.pop('width', 120)
    height = kwargs.pop('height', 48)
    parent_bg = kwargs.pop('parent_bg', '#FFFFFF')

    self.bg_color = bg_color
    self.text_color = text_color
    self.hover_color = hover_color
    self.text = text
    self.command = command
    self.is_hovered = False

    super().__init__(parent, width=width, height=height, bg=parent_bg, highlightthickness=0, cursor='hand2')


    self.draw_button()

    self.bind("<Button-1>", self.on_click)
    self.bind("<Enter>", self.on_enter)
    self.bind("<Leave>", self.on_leave)

  def draw_button(self):
    self.delete("all")
    color = self.hover_color if self.is_hovered and self.hover_color else self.bg_color

    x0, y0 = 0, 0
    x1, y1, =  self.winfo_reqwidth(), self.winfo_reqheight()
    radius = RADIUS['button']

    self.create_arc(x0, y0, x0 + radius*2, y0 + radius*2, start=90, extent=90, fill=color, outline='')
    self.create_arc(x1 - radius*2, y0, x1, y0 + radius*2, start=0, extent=90, fill=color, outline='')
    self.create_arc(x0, y1 - radius*2, x0 + radius*2, y1, start=180, extent=90, fill=color, outline='')
    self.create_arc(x1 - radius*2, y1 - radius*2, x1, y1, start=270, extent=90, fill=color, outline='')

    self.create_rectangle(x0+radius, y0, x1-radius, y1, fill=color, outline='')
    self.create_rectangle(x0, y0+radius, x1, y1-radius, fill=color, outline='')

    self.create_text(x1//2, y1//2, text=self.text, fill=self.text_color, font=FONTS['button'])

  def on_enter(self, e):
    self.is_hovered = True
    self.draw_button()

  def on_leave(self, e):
    self.is_hovered = False
    self.draw_button()  

  def on_click(self, e):
    if self.command:
      self.command()

  def update_colors(self, bg_color, text_color=None, hover_color=None, card_color=None):
    self.bg_color = bg_color
    if text_color:
      self.text_color = text_color
    if hover_color:
      self.hover_color = hover_color
    self.draw_button()







