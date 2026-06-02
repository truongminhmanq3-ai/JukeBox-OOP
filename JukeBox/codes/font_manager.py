import tkinter.font as tkfont


# FontManager keeps typography in one place.
# This avoids repeating font tuples in every GUI class.
class FontManager:
    """Stores and applies the fonts used in the JukeBox interface."""

    # Different font roles make the interface consistent across all sections.
    TITLE_FONT = ("Helvetica", 28, "bold")
    SECTION_FONT = ("Helvetica", 18, "bold")
    SUBTITLE_FONT = ("Helvetica", 12, "bold")
    BODY_FONT = ("Helvetica", 11)
    SMALL_FONT = ("Helvetica", 10)
    LIST_FONT = ("Courier New", 11)
    LIST_HEADER_FONT = ("Courier New", 11, "bold")

    def __init__(self, family="Helvetica", fixed_family="Courier New"):
        # family is used for normal labels; fixed_family is used for aligned list rows.
        self.family = family
        self.fixed_family = fixed_family

    def configure(self):
        # Configure Tkinter's default fonts once when the app starts.
        default_font = tkfont.nametofont("TkDefaultFont")
        default_font.configure(size=11, family=self.family)

        # Text widgets use a separate Tk named font, so it is configured too.
        text_font = tkfont.nametofont("TkTextFont")
        text_font.configure(size=11, family=self.family)

        # Fixed font keeps columns lined up in track listboxes.
        fixed_font = tkfont.nametofont("TkFixedFont")
        fixed_font.configure(size=11, family=self.fixed_family)
