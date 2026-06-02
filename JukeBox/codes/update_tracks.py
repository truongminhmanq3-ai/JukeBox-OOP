import tkinter as tk
from tkinter import ttk
import app_style as style
from font_manager import FontManager
from track_library import TrackLibrary


# TrackUpdater lets the user edit ratings without changing any other track data.
# It uses TrackLibrary.set_rating(), so rating validation is still centralised in the model.
class TrackUpdater:
    """GUI section for updating a track rating."""

    def __init__(self, window, library):
        # The same shared TrackLibrary is used by every screen.
        self.window = window
        self.library = library
        self.selected_key = None

        # Linked to the rating input field.
        self.rating_text = tk.StringVar()

        self.build_widgets()
        self.refresh_tracks()

    def build_widgets(self):
        # Section title.
        title = tk.Label(
            self.window,
            text="Update Track Rating",
            bg=style.PANEL,
            fg=style.ACCENT,
            font=FontManager.SECTION_FONT
        )
        title.pack(anchor="w", pady=(0, 10))

        main = ttk.Frame(self.window, style="Card.TFrame")
        main.pack(fill="both", expand=True)

        left = ttk.Frame(main, style="Card.TFrame")
        left.pack(side="left", fill="both", expand=True, padx=(0, 10))

        tk.Label(
            left,
            text="Tracks",
            bg=style.PANEL,
            fg=style.SECONDARY,
            font=FontManager.SUBTITLE_FONT
        ).pack(anchor="w", pady=(0, 6))

        self.track_list = tk.Listbox(left, height=18)
        style.style_listbox(self.track_list)
        self.track_list.pack(fill="both", expand=True)

        # Clicking a row selects the track and loads its current rating into the input.
        self.track_list.bind("<<ListboxSelect>>", self.track_clicked)

        right = ttk.Frame(main, style="Card.TFrame")
        right.pack(side="left", fill="y")

        ttk.Label(right, text="New rating (0-5):", style="Card.TLabel").pack(anchor="w")
        rating_entry = ttk.Entry(right, textvariable=self.rating_text, width=10)
        rating_entry.pack(anchor="w", pady=5)

        # Pressing Enter is a shortcut for the Update Rating button.
        rating_entry.bind("<Return>", self.update_rating_clicked)

        ttk.Button(right, text="Update Rating", command=self.update_rating_clicked, style="Accent.TButton").pack(fill="x", pady=5)

        self.details = tk.Text(right, width=36, height=10, wrap="word")
        style.style_text(self.details)
        self.details.pack(pady=8)

        self.status = ttk.Label(self.window, text="Click a track, enter a rating, then update.", style="Status.TLabel")
        self.status.pack(fill="x", pady=(10, 0))

    def refresh_tracks(self):
        # Rebuild the list so new ratings and play counts are visible.
        self.track_list.delete(0, tk.END)
        self.track_list.insert(tk.END, f"{'No':<4}{'Track':<32}{'Artist':<22}{'Rating':<10}{'Plays':<6}")
        for key, item in self.library.get_all_items():
            self.track_list.insert(
                tk.END,
                f"{key:<4}{item.name[:30]:<32}{item.artist[:20]:<22}{item.stars():<10}{item.play_count:<6}"
            )

    def refresh(self):
        # Called when JukeBox switches to this section.
        self.refresh_tracks()

    def set_details(self, text):
        # Replace the details panel with selected/updated track information.
        self.details.delete("1.0", tk.END)
        self.details.insert("1.0", text)

    def get_selected_key(self):
        # Track key is read from the first column of the selected listbox row.
        selected = self.track_list.curselection()
        if not selected:
            return None
        line = self.track_list.get(selected[0])
        if line.startswith("No"):
            # Header row is not a real track.
            return None
        return line.split()[0]

    def track_clicked(self, event=None):
        # Load selected track data into the form.
        key = self.get_selected_key()
        if key is None:
            return
        item = self.library.get_item(key)
        if item is None:
            return
        self.selected_key = key
        self.rating_text.set(str(item.rating))
        self.set_details(
            f"Track Number: {key}\n"
            f"Name: {item.name}\n"
            f"Artist: {item.artist}\n"
            f"Current Rating: {item.rating}\n"
            f"Play Count: {item.play_count}\n"
        )
        self.status.config(text=f"Selected track {key}.")

    def update_rating_clicked(self, event=None):
        # The user must select a track before updating.
        key = self.selected_key
        if key is None:
            self.status.config(text="Please select a track first.")
            return

        rating_input = self.rating_text.get().strip()
        # Numeric validation happens before int() conversion.
        if not rating_input.isdigit():
            self.status.config(text="Rating must be a number from 0 to 5.")
            return

        rating = int(rating_input)
        # Rating is limited to the coursework scale of 0-5.
        if rating < 0 or rating > 5:
            self.status.config(text="Rating must be between 0 and 5.")
            return

        # Update the shared model, then refresh the GUI to show the new stars.
        self.library.set_rating(key, rating)
        item = self.library.get_item(key)
        self.set_details(
            f"Updated Track: {key}\n"
            f"Name: {item.name}\n"
            f"Artist: {item.artist}\n"
            f"New Rating: {item.rating}\n"
            f"Play Count: {item.play_count}\n"
        )
        self.refresh_tracks()
        self.status.config(text=f"Track {key} rating updated.")


if __name__ == "__main__":
    # Standalone test mode for this section.
    root = tk.Tk()
    root.title("Update Tracks")
    style.setup_style(root)
    TrackUpdater(root, TrackLibrary())
    root.mainloop()
