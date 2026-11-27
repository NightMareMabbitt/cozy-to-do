import tkinter as tk

from config.fonts import FONTS


class EmptyStateLabel(tk.Label):
    """Label shown when the goals list has no items."""

    def __init__(self, parent, colours):
        super().__init__(
            parent,
            text="No goals yet. Add one above!",
            font=FONTS['body'],
            fg=colours['text_muted'],
            bg=colours['card'],
        )
