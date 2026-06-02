import os
import tkinter as tk
from tkinter import ttk
import app_style as style
from font_manager import FontManager
from track_library import TrackLibrary

try:
    # PIL is optional. If it is not installed, the app still runs without image previews.
    from PIL import Image, ImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False


# TrackViewer is the first screen of the app.
# It focuses on reading library data, searching/filtering, showing details and playing a selection.
class TrackViewer:
    """GUI section for viewing, searching and filtering tracks."""

    def __init__(self, window, library, on_play_track=None):
        # on_play_track is provided by JukeBox, keeping audio playback in the main controller.
        self.window = window
        self.library = library
        self.on_play_track = on_play_track
        self.selected_key = None

        # Keep a reference to the PhotoImage so Tkinter does not remove it from memory.
        self.current_photo = None

        # Variables are linked directly to the search entry and artist drop-down.
        self.search_text = tk.StringVar()
        self.artist_choice = tk.StringVar(value="All Artists")

        self.build_widgets()
        self.list_all_tracks()

    def build_widgets(self):
        # Section title.
        title = tk.Label(
            self.window,
            text="View Tracks",
            bg=style.PANEL,
            fg=style.ACCENT,
            font=FontManager.SECTION_FONT
        )
        title.pack(anchor="w", pady=(0, 10))

        top = ttk.Frame(self.window, style="Card.TFrame")
        top.pack(fill="x", pady=(0, 12))

        ttk.Label(top, text="Search:", style="Card.TLabel").pack(side="left")
        ttk.Entry(top, textvariable=self.search_text, width=25).pack(side="left", padx=5)
        ttk.Button(top, text="Search", command=self.search_tracks, style="Accent.TButton").pack(side="left", padx=5)
        ttk.Button(top, text="List All", command=self.list_all_tracks).pack(side="left", padx=5)

        ttk.Label(top, text="Artist:", style="Card.TLabel").pack(side="left", padx=(20, 5))

        # Artist options come from TrackLibrary, not hard-coded in the GUI.
        self.artist_box = tk.OptionMenu(top, self.artist_choice, *self.get_artist_options())
        style.style_option_menu(self.artist_box)
        self.artist_box.pack(side="left")
        ttk.Button(top, text="Filter", command=self.filter_tracks).pack(side="left", padx=5)

        main = ttk.Frame(self.window, style="Card.TFrame")
        main.pack(fill="both", expand=True)

        left = ttk.Frame(main, style="Card.TFrame")
        left.pack(side="left", fill="both", expand=True)

        tk.Label(
            left,
            text="Track Library",
            bg=style.PANEL,
            fg=style.SECONDARY,
            font=FontManager.SUBTITLE_FONT
        ).pack(anchor="w", pady=(0, 6))

        self.track_header = tk.Label(
            left,
            text=self.format_header(),
            bg=style.LIST_BG,
            fg=style.MUTED,
            anchor="w",
            font=FontManager.LIST_HEADER_FONT,
            padx=6,
            pady=4
        )
        self.track_header.pack(fill="x")

        self.track_list = tk.Listbox(left, height=18)
        style.style_listbox(self.track_list)
        self.track_list.pack(fill="both", expand=True)

        # Single click shows track details.
        self.track_list.bind("<<ListboxSelect>>", self.track_clicked)

        # Double-click plays the selected track immediately.
        # This is easier for the user than typing an ID into a separate box.
        self.track_list.bind("<Double-Button-1>", self.track_double_clicked)

        right = ttk.Frame(main, style="Card.TFrame")
        right.pack(side="left", fill="y", padx=(10, 0))

        self.image_label = ttk.Label(right, text="No Image", anchor="center", style="Card.TLabel")
        self.image_label.pack(pady=(0, 8))

        self.details = tk.Text(right, width=34, height=10, wrap="word")
        style.style_text(self.details)
        self.details.pack()

        ttk.Button(right, text="Play Selected", command=self.play_selected, style="Accent.TButton").pack(fill="x", pady=8)

        self.status = ttk.Label(self.window, text="Click a track to view details.", style="Status.TLabel")
        self.status.pack(fill="x", pady=(10, 0))

    def set_details(self, text):
        # Replace the text panel content with details for the selected track.
        self.details.delete("1.0", tk.END)
        self.details.insert("1.0", text)

    def refresh(self):
        # Refresh artist options when new tracks have been added.
        menu = self.artist_box["menu"]
        menu.delete(0, "end")
        for artist in self.get_artist_options():
            menu.add_command(label=artist, command=lambda value=artist: self.artist_choice.set(value))
        style.style_option_menu(self.artist_box)
        self.list_all_tracks()

    def get_artist_options(self):
        # "All Artists" is a GUI option; the rest come from unique library artists.
        return ["All Artists"] + self.library.get_artists()

    def format_header(self):
        # Header uses fixed-width spacing to line up with format_track_row().
        return f"{'No':<4}{'Track':<34}{'Artist':<24}{'Rating':<10}{'Plays':<6}"

    def format_track_row(self, key, item):
        # Long names are sliced so they do not break the listbox column layout.
        return (
            f"{key:<4}"
            f"{item.name[:32]:<34}"
            f"{item.artist[:22]:<24}"
            f"{item.stars():<10}"
            f"{item.play_count:<6}"
        )

    def show_tracks(self, items):
        # Generic display helper used by List All, Search and Filter actions.
        self.track_list.delete(0, tk.END)
        for key, item in items:
            self.track_list.insert(tk.END, self.format_track_row(key, item))

    def list_all_tracks(self):
        # Reset search/filter controls, then show the full library.
        self.search_text.set("")
        self.artist_choice.set("All Artists")
        self.show_tracks(self.library.get_all_items())
        self.status.config(text="All tracks displayed.")

    def search_tracks(self):
        # Search is delegated to TrackLibrary, keeping model logic out of the GUI.
        keyword = self.search_text.get()
        results = self.library.search(keyword)
        self.show_tracks(list(results.items()))
        self.status.config(text=f"{len(results)} matching track(s).")

    def filter_tracks(self):
        # Artist filter uses the drop-down selection.
        artist = self.artist_choice.get()
        if artist == "All Artists":
            self.list_all_tracks()
            return
        results = self.library.filter_by_artist(artist)
        self.show_tracks(list(results.items()))
        self.status.config(text=f"{len(results)} track(s) by {artist}.")

    def get_selected_key(self):
        # The first column in every listbox row is the track key.
        selected = self.track_list.curselection()
        if not selected:
            return None
        line = self.track_list.get(selected[0])
        return line.split()[0]

    def track_clicked(self, event=None):
        # Single click updates details and image preview.
        key = self.get_selected_key()
        if key is not None:
            self.show_details(key)

    def track_double_clicked(self, event=None):
        # Double-click reuses play_selected(), so button and shortcut behave the same.
        self.play_selected()

    def show_details(self, key):
        # Find the selected object from the shared library.
        item = self.library.get_item(key)
        if item is None:
            self.status.config(text="Track not found.")
            return

        self.selected_key = key

        # Details panel proves that object data is being read from LibraryItem properties.
        text = (
            f"Track Number: {key}\n"
            f"Name: {item.name}\n"
            f"Artist: {item.artist}\n"
            f"Type: {item.media_type()}\n"
            f"Rating: {item.rating}/5\n"
            f"Stars: {item.stars()}\n"
            f"Play Count: {item.play_count}\n"
        )
        if hasattr(item, "album"):
            # AlbumTrack has an album property, so show it only when available.
            text += f"Album: {item.album}\n"
        self.set_details(text)
        self.show_image(item.image_path)
        self.status.config(text=f"Showing details for track {key}.")

    def show_image(self, image_path):
        # If PIL or the image path is missing, show text instead of crashing.
        if not HAS_PIL or not image_path or not os.path.exists(image_path):
            self.current_photo = None
            self.image_label.config(image="", text="No Image")
            return

        # Resize image to fit the detail panel while keeping the original aspect ratio.
        image = Image.open(image_path)
        image.thumbnail((220, 220))
        self.current_photo = ImageTk.PhotoImage(image)
        self.image_label.config(image=self.current_photo, text="")

    def play_selected(self):
        # Use current listbox selection first; fallback to the last clicked track.
        key = self.get_selected_key() or self.selected_key
        if key is None:
            self.status.config(text="Please select a track first.")
            return
        if self.on_play_track is not None:
            # Real playback is handled by JukeBox through the callback.
            self.on_play_track(key)
            self.status.config(text=f"Playing track {key}.")
        else:
            # Standalone test mode: increment play count without audio playback.
            self.library.increment_play_count(key)
            self.status.config(text=f"Simulated playing track {key}.")


if __name__ == "__main__":
    # Allows the View Tracks screen to be tested by itself.
    root = tk.Tk()
    root.title("View Tracks")
    style.setup_style(root)
    TrackViewer(root, TrackLibrary())
    root.mainloop()
