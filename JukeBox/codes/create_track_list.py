import csv
import tkinter as tk
from tkinter import filedialog, ttk
import app_style as style
from font_manager import FontManager
from track_library import TrackLibrary


# This section manages a temporary playlist made from tracks in TrackLibrary.
# It also demonstrates the updated feature: playlist save/load using CSV files.
class TrackListCreator:
    """GUI section for creating and playing a simple playlist."""

    def __init__(self, window, library, on_play_queue=None):
        # on_play_queue is a callback from JukeBox, so this class does not play audio directly.
        self.window = window
        self.library = library
        self.on_play_queue = on_play_queue

        # Playlist stores only track keys, not whole objects, to avoid duplicate data.
        self.playlist = []

        self.build_widgets()
        self.refresh_library()

    def build_widgets(self):
        # Page title for the playlist section.
        title = tk.Label(
            self.window,
            text="Create Track List",
            bg=style.PANEL,
            fg=style.ACCENT,
            font=FontManager.SECTION_FONT
        )
        title.pack(anchor="w", pady=(0, 10))

        main = ttk.Frame(self.window, style="Card.TFrame")
        main.pack(fill="both", expand=True)

        library_frame = ttk.LabelFrame(main, text="Track Library")
        library_frame.pack(side="left", fill="both", expand=True, padx=(0, 8))

        self.library_list = tk.Listbox(library_frame, height=18)
        style.style_listbox(self.library_list)
        self.library_list.pack(fill="both", expand=True, padx=5, pady=5)

        # Important usability feature: double-click a library row to add it to the playlist.
        # This means the user does not need to type a track number manually.
        self.library_list.bind("<Double-Button-1>", self.add_track_clicked)

        buttons = ttk.Frame(main)
        buttons.pack(side="left", fill="y", padx=5)

        # Buttons call the same methods as the double-click shortcuts.
        ttk.Button(buttons, text="Add >", command=self.add_track_clicked, style="Accent.TButton").pack(fill="x", pady=4)
        ttk.Button(buttons, text="Play Playlist", command=self.play_playlist_clicked, style="Purple.TButton").pack(fill="x", pady=4)
        ttk.Button(buttons, text="Remove Selected", command=self.remove_selected_clicked).pack(fill="x", pady=4)
        ttk.Button(buttons, text="Reset", command=self.reset_playlist_clicked).pack(fill="x", pady=4)
        ttk.Button(buttons, text="Save Playlist", command=self.save_playlist_clicked).pack(fill="x", pady=(18, 4))
        ttk.Button(buttons, text="Load Playlist", command=self.load_playlist_clicked).pack(fill="x", pady=4)

        playlist_frame = ttk.LabelFrame(main, text="Playlist")
        playlist_frame.pack(side="left", fill="both", expand=True, padx=(8, 0))

        self.playlist_list = tk.Listbox(playlist_frame, height=18)
        style.style_listbox(self.playlist_list)
        self.playlist_list.pack(fill="both", expand=True, padx=5, pady=5)

        # Double-clicking a playlist item starts playback from that exact position.
        self.playlist_list.bind("<Double-Button-1>", self.play_from_double_click)

        self.status = ttk.Label(self.window, text="Double-click a track to add it.", style="Status.TLabel")
        self.status.pack(fill="x", pady=(10, 0))

    def refresh_library(self):
        # Rebuild the library list from the shared TrackLibrary.
        self.library_list.delete(0, tk.END)
        self.library_list.insert(tk.END, f"{'No':<4}{'Track':<32}{'Artist':<22}{'Rating':<10}")
        for key, item in self.library.get_all_items():
            # Fixed-width columns make the Tkinter Listbox look like a table.
            row = f"{key:<4}{item.name[:30]:<32}{item.artist[:20]:<22}{item.stars():<10}"
            self.library_list.insert(tk.END, row)

    def refresh(self):
        # Called by JukeBox whenever this section becomes visible.
        self.refresh_library()
        self.refresh_playlist()

    def refresh_playlist(self):
        # Rebuild the playlist display from the stored track keys.
        self.playlist_list.delete(0, tk.END)
        self.playlist_list.insert(tk.END, f"{'No':<4}{'Track':<32}{'Artist':<22}")
        for key in self.playlist:
            item = self.library.get_item(key)
            if item is not None:
                # Missing tracks are ignored instead of crashing the UI.
                row = f"{key:<4}{item.name[:30]:<32}{item.artist[:20]:<22}"
                self.playlist_list.insert(tk.END, row)

    def get_selected_library_key(self):
        # Extract the track key from the selected library listbox row.
        selected = self.library_list.curselection()
        if not selected:
            return None
        line = self.library_list.get(selected[0])
        if line.startswith("No"):
            # Header row should not be treated as a real track.
            return None
        return line.split()[0]

    def get_selected_playlist_index(self):
        # Playlist display has one header row, so the real playlist index is row - 1.
        selected = self.playlist_list.curselection()
        if not selected:
            return None
        if selected[0] == 0:
            return None
        return selected[0] - 1

    def add_track_clicked(self, event=None):
        # Used by both the Add button and double-click binding.
        key = self.get_selected_library_key()
        if key is None:
            self.status.config(text="Select a track from the library first.")
            return
        if self.library.get_item(key) is None:
            # Extra validation in case a row cannot be matched to a real library item.
            self.status.config(text="Invalid track number.")
            return
        self.playlist.append(key)
        self.refresh_playlist()
        self.status.config(text=f"Track {key} added to playlist.")

    def play_playlist_clicked(self):
        # The playlist must contain at least one track before it can be played.
        if not self.playlist:
            self.status.config(text="Playlist is empty.")
            return

        # Playing the whole playlist counts every track as played.
        for key in self.playlist:
            self.library.increment_play_count(key)

        # Send the queue back to the JukeBox player; audio logic stays in track_player.py.
        if self.on_play_queue is not None:
            self.on_play_queue(self.playlist, 0)
        self.refresh_playlist()
        self.status.config(text="Playlist played. Play count increased.")

    def play_from_double_click(self, event=None):
        # Starts playback from the selected item inside the playlist listbox.
        index = self.get_selected_playlist_index()
        if index is None:
            return
        self.library.increment_play_count(self.playlist[index])
        if self.on_play_queue is not None:
            self.on_play_queue(self.playlist, index)
        self.refresh_playlist()
        self.status.config(text=f"Playing playlist from position {index + 1}.")

    def remove_selected_clicked(self):
        # Remove the selected playlist item but keep the original library unchanged.
        index = self.get_selected_playlist_index()
        if index is None:
            self.status.config(text="Select a playlist item to remove.")
            return
        removed_key = self.playlist.pop(index)
        self.refresh_playlist()
        self.status.config(text=f"Removed track {removed_key}.")

    def reset_playlist_clicked(self):
        # Clear only the temporary playlist list.
        self.playlist = []
        self.refresh_playlist()
        self.status.config(text="Playlist cleared.")

    def save_playlist_clicked(self):
        # Do not save an empty playlist because it would create an unhelpful CSV file.
        if not self.playlist:
            self.status.config(text="Playlist is empty. Add tracks before saving.")
            return

        # Ask the user where to save the playlist file.
        file_path = filedialog.asksaveasfilename(
            title="Save Playlist",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if file_path == "":
            return

        # CSV format is simple and readable: one column containing the track key.
        with open(file_path, "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["track_key"])
            for key in self.playlist:
                writer.writerow([key])

        self.status.config(text="Playlist saved as CSV.")

    def load_playlist_clicked(self):
        # Let the user pick a CSV playlist that was saved earlier.
        file_path = filedialog.askopenfilename(
            title="Load Playlist",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if file_path == "":
            return

        loaded_playlist = []
        # DictReader reads by header name, so the code is clearer than using column indexes.
        with open(file_path, "r", newline="") as file:
            reader = csv.DictReader(file)
            for row in reader:
                key = row["track_key"].strip()
                # Only keep track keys that still exist in the current library.
                if self.library.get_item(key) is not None:
                    loaded_playlist.append(key)

        # Replace the current temporary playlist with the loaded valid keys.
        self.playlist = loaded_playlist
        self.refresh_playlist()
        self.status.config(text=f"Loaded {len(self.playlist)} track(s) into playlist.")


if __name__ == "__main__":
    # Standalone test mode for this section.
    root = tk.Tk()
    root.title("Create Track List")
    style.setup_style(root)
    TrackListCreator(root, TrackLibrary())
    root.mainloop()
