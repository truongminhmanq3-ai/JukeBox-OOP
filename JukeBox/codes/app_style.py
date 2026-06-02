import tkinter as tk
from tkinter import ttk
from font_manager import FontManager


# Shared colour palette for the whole app.
# Keeping colours here makes the four screens look like one connected program.
BG = "#121212"
PANEL = "#181818"
PANEL_LIGHT = "#282828"
TEXT = "#f5f5f5"
TEXT_ON_DARK = "#f5f5f5"
MUTED = "#b3b3b3"
ACCENT = "#1db954"
ACCENT_DARK = "#169c46"
SECONDARY = "#535353"
SUCCESS = "#1db954"
DANGER = "#e11d48"
LIST_BG = "#202020"
LIST_SELECT = "#333333"
PROGRESS_BG = "#5a5a5a"


def setup_style(window):
    # Applies the dark app background and configures the shared fonts first.
    window.configure(bg=BG)
    FontManager().configure()

    # ttk.Style controls the look of ttk widgets such as Button, Frame and Entry.
    style = ttk.Style()
    style.theme_use("clam")

    # Base frames and labels.
    style.configure("TFrame", background=BG)
    style.configure("Card.TFrame", background=PANEL)
    style.configure("Player.TFrame", background=PANEL_LIGHT)
    style.configure("TLabel", background=BG, foreground=TEXT, font=FontManager.BODY_FONT)
    style.configure("Card.TLabel", background=PANEL, foreground=TEXT, font=FontManager.BODY_FONT)
    style.configure("Player.TLabel", background=PANEL_LIGHT, foreground=TEXT_ON_DARK, font=FontManager.BODY_FONT)
    style.configure("Header.TLabel", background=BG, foreground=MUTED, font=FontManager.BODY_FONT)
    style.configure("Title.TLabel", background=BG, foreground=TEXT, font=FontManager.TITLE_FONT)
    style.configure("Section.TLabel", background=PANEL, foreground=TEXT, font=FontManager.SECTION_FONT)
    style.configure("Status.TLabel", background=PANEL, foreground=MUTED, font=FontManager.SMALL_FONT)

    # Button styles: normal dark buttons plus green accent buttons for main actions.
    style.configure("TButton", font=FontManager.SMALL_FONT, padding=(10, 6), background=PANEL_LIGHT, foreground=TEXT)
    style.map("TButton", background=[("active", "#3a3a3a")], foreground=[("active", TEXT)])
    style.configure("Accent.TButton", background=ACCENT, foreground="white")
    style.map("Accent.TButton", background=[("active", ACCENT_DARK)])
    style.configure("Purple.TButton", background=SECONDARY, foreground="white")
    style.map("Purple.TButton", background=[("active", "#666666")])

    # Entry and labelframe styling keeps form controls readable on the dark theme.
    style.configure("TEntry", padding=5, fieldbackground=LIST_BG, foreground=TEXT, insertcolor=TEXT)
    style.configure("TCombobox", padding=5, fieldbackground=LIST_BG, foreground=TEXT)
    style.configure("TLabelframe", background=PANEL, foreground=TEXT)
    style.configure("TLabelframe.Label", background=PANEL, foreground=TEXT, font=FontManager.SUBTITLE_FONT)


def card(parent):
    # Reusable padded container used for sidebar and main content panels.
    frame = ttk.Frame(parent, style="Card.TFrame", padding=14)
    return frame


def style_listbox(listbox):
    # Listbox is a tk widget, so it must be configured directly instead of through ttk.Style.
    listbox.configure(
        bg=LIST_BG,
        fg=TEXT,
        selectbackground=LIST_SELECT,
        selectforeground=TEXT,
        relief="flat",
        borderwidth=0,
        highlightthickness=1,
        highlightbackground="#333333",
        activestyle="none",
        font=FontManager.LIST_FONT,
    )


def style_text(text):
    # Text panels display selected track details and status information.
    text.configure(
        bg=LIST_BG,
        fg=TEXT,
        relief="flat",
        borderwidth=0,
        highlightthickness=1,
        highlightbackground="#333333",
        font=FontManager.BODY_FONT,
        padx=10,
        pady=10,
    )


def style_option_menu(menu_button):
    # OptionMenu is also a tk widget, so both button and menu need manual styling.
    menu_button.configure(
        bg=LIST_BG,
        fg=TEXT,
        activebackground="#333333",
        activeforeground=TEXT,
        relief="flat",
        borderwidth=0,
        highlightthickness=1,
        highlightbackground="#333333",
        font=FontManager.SMALL_FONT,
        padx=10,
    )

    # Style the drop-down menu itself to match the button.
    menu = menu_button["menu"]
    menu.configure(
        bg=LIST_BG,
        fg=TEXT,
        activebackground=LIST_SELECT,
        activeforeground=TEXT,
        relief="flat",
        borderwidth=0,
        font=FontManager.SMALL_FONT,
    )
