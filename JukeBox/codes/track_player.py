import os
import tkinter as tk
from tkinter import ttk

try:
    # pygame is used for real audio playback.
    # The try/except keeps the GUI working even if pygame is not installed.
    import pygame
    pygame.mixer.init()
    HAS_PYGAME = True
except Exception:
    HAS_PYGAME = False

try:
    # PIL is used for album artwork in the now-playing bar.
    from PIL import Image, ImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

from add_track import TrackAdder
import app_style as style
from create_track_list import TrackListCreator
from font_manager import FontManager
from track_library import TrackLibrary
from update_tracks import TrackUpdater
from view_tracks import TrackViewer


# JukeBox is the main controller class.
# It owns the root window, shared data library, feature sections and player controls.
class JukeBox:
    """Main window that connects all sections of the jukebox app."""

    def __init__(self, window):
        # Main window setup.
        self.window = window
        self.window.title("JukeBox")
        self.window.geometry("1180x720")
        style.setup_style(self.window)

        # One shared TrackLibrary object is passed to every feature section.
        # This is important because all screens must see the same track data.
        self.library = TrackLibrary()
        self.sections = {}
        self.section_objects = {}

        # Playback state used by play, pause, stop, next and previous.
        self.current_section = None
        self.current_key = None
        self.current_photo = None
        self.is_paused = False
        self.track_length = 0
        self.progress_job = None
        self.volume = tk.DoubleVar(value=70)
        self.current_queue = []
        self.queue_index = 0

        # Build the interface, then start on the View Tracks section.
        self.build_widgets()
        self.show_section("view")

    def build_widgets(self):
        # Header contains app name and short description.
        header = ttk.Frame(self.window, padding=(18, 14))
        header.pack(fill="x")
        logo = tk.Label(
            header,
            text="JukeBox",
            bg=style.BG,
            fg=style.ACCENT,
            font=FontManager.TITLE_FONT
        )
        logo.pack(side="left")
        ttk.Label(
            header,
            text="Music library, playlist and rating manager",
            style="Header.TLabel"
        ).pack(side="left", padx=14)

        body = ttk.Frame(self.window)
        body.pack(fill="both", expand=True, padx=18)

        # Left menu lets the user switch between sections in one window.
        sidebar = style.card(body)
        sidebar.pack(side="left", fill="y", pady=(0, 14), padx=(0, 14))

        menu_title = tk.Label(
            sidebar,
            text="MENU",
            bg=style.PANEL,
            fg=style.MUTED,
            font=FontManager.SMALL_FONT
        )
        menu_title.pack(anchor="w", pady=(0, 10))
        ttk.Button(sidebar, text="View Tracks", command=lambda: self.show_section("view"), style="Accent.TButton").pack(fill="x", pady=5)
        ttk.Button(sidebar, text="Create Track List", command=lambda: self.show_section("playlist")).pack(fill="x", pady=5)
        ttk.Button(sidebar, text="Update Tracks", command=lambda: self.show_section("update")).pack(fill="x", pady=5)
        ttk.Button(sidebar, text="Add Track", command=lambda: self.show_section("add"), style="Purple.TButton").pack(fill="x", pady=5)

        # Main content area holds all four screens stacked on top of each other.
        self.content = style.card(body)
        self.content.pack(side="left", fill="both", expand=True, pady=(0, 14))

        # Create empty frames first; show_section() later raises the selected frame.
        self.sections["view"] = self.make_section()
        self.sections["playlist"] = self.make_section()
        self.sections["update"] = self.make_section()
        self.sections["add"] = self.make_section()

        # Create each feature class and pass callbacks back to this main controller.
        self.section_objects["view"] = TrackViewer(self.sections["view"], self.library, self.play_track)
        self.section_objects["playlist"] = TrackListCreator(self.sections["playlist"], self.library, self.play_queue)
        self.section_objects["update"] = TrackUpdater(self.sections["update"], self.library)
        self.section_objects["add"] = TrackAdder(self.sections["add"], self.library)

        # Bottom player bar stays visible no matter which section is selected.
        player = ttk.Frame(self.window, style="Player.TFrame", padding=14)
        player.pack(fill="x", padx=18, pady=(0, 18))

        self.art_label = ttk.Label(player, text="No Image", width=12, anchor="center", style="Player.TLabel")
        self.art_label.pack(side="left", padx=(0, 10))

        info_area = ttk.Frame(player, style="Player.TFrame")
        info_area.pack(side="left", fill="x", expand=True)

        self.now_playing = ttk.Label(info_area, text="No track playing", style="Player.TLabel", font=FontManager.SUBTITLE_FONT)
        self.now_playing.pack(anchor="w")

        # Progress row contains current time, canvas progress bar and duration.
        progress_row = ttk.Frame(info_area, style="Player.TFrame")
        progress_row.pack(fill="x", pady=(8, 0))

        self.time_label = ttk.Label(progress_row, text="0:00", style="Player.TLabel")
        self.time_label.pack(side="left", padx=(0, 8))

        self.progress_canvas = tk.Canvas(
            progress_row,
            height=10,
            bg=style.PROGRESS_BG,
            highlightthickness=0,
            relief="flat"
        )
        self.progress_canvas.pack(side="left", fill="x", expand=True)

        self.duration_label = ttk.Label(progress_row, text="0:00", style="Player.TLabel")
        self.duration_label.pack(side="left", padx=(8, 12))

        # Playback control buttons call methods in this controller.
        ttk.Button(player, text="Previous", command=self.previous_track).pack(side="left", padx=4)
        ttk.Button(player, text="Play/Pause", command=self.toggle_pause, style="Accent.TButton").pack(side="left", padx=4)
        ttk.Button(player, text="Next", command=self.next_track).pack(side="left", padx=4)
        ttk.Button(player, text="Stop", command=self.stop_music).pack(side="left", padx=4)

        # Volume slider is connected to change_volume().
        volume_box = ttk.Frame(player, style="Player.TFrame")
        volume_box.pack(side="left", padx=(14, 0))
        ttk.Label(volume_box, text="Volume", style="Player.TLabel").pack(anchor="w")
        self.volume_slider = ttk.Scale(
            volume_box,
            from_=0,
            to=100,
            orient="horizontal",
            variable=self.volume,
            command=self.change_volume,
            length=120
        )
        self.volume_slider.pack()

    def make_section(self):
        # Every screen is a frame inside self.content.
        # place() lets all screens occupy the same area, and tkraise() chooses the visible one.
        frame = ttk.Frame(self.content, style="Card.TFrame")
        frame.place(relx=0, rely=0, relwidth=1, relheight=1)
        return frame

    def show_section(self, name):
        # Bring the selected frame to the front.
        self.sections[name].tkraise()
        self.current_section = name
        section = self.section_objects.get(name)

        # Refresh sections when opened so new tracks/ratings are visible.
        if hasattr(section, "refresh"):
            section.refresh()

    def play_track(self, key, count_play=True):
        # Find the selected track object from the shared library.
        item = self.library.get_item(key)
        if item is None:
            self.now_playing.config(text="Track not found")
            return

        # If playing from the View screen, use the full library as the queue.
        if self.current_section == "view" or not self.current_queue or key not in self.current_queue:
            self.current_queue = self.library.get_all_keys()
        if key in self.current_queue:
            self.queue_index = self.current_queue.index(key)

        # Cancel the old progress timer before starting another track.
        if self.progress_job is not None:
            self.window.after_cancel(self.progress_job)
            self.progress_job = None

        # Reset playback state for the new track.
        self.current_key = key
        self.is_paused = False
        self.track_length = 0
        self.update_progress_bar(0)

        # count_play is False when play_queue() already counted the playlist plays.
        if count_play:
            self.library.increment_play_count(key)

        # Update the shared player bar text and image.
        self.now_playing.config(text=f"Now Playing: {item.name} - {item.artist}")
        self.show_now_playing_image(item.image_path)

        # If pygame is unavailable, the UI still updates but no audio is played.
        if not HAS_PYGAME:
            return

        # Load and play the local audio file if the path is valid.
        if item.audio_path and os.path.exists(item.audio_path):
            pygame.mixer.music.stop()
            pygame.mixer.music.load(item.audio_path)
            pygame.mixer.music.set_volume(self.volume.get() / 100)
            self.track_length = self.get_track_length(item.audio_path)
            self.duration_label.config(text=self.format_time(self.track_length))
            pygame.mixer.music.play()
            self.update_progress()

    def play_queue(self, queue, start_index=0):
        # Called by TrackListCreator when the user plays a saved/created playlist.
        if not queue:
            return
        self.current_queue = list(queue)
        self.queue_index = start_index
        self.play_track(self.current_queue[self.queue_index], count_play=False)

    def next_track(self):
        # If there is no active playlist, next/previous use the full library.
        if not self.current_queue:
            self.current_queue = self.library.get_all_keys()
        if not self.current_queue:
            return
        self.queue_index += 1
        # Wrap around at the end of the queue.
        if self.queue_index >= len(self.current_queue):
            self.queue_index = 0
        self.play_track(self.current_queue[self.queue_index])

    def previous_track(self):
        # Move backwards through the same current queue.
        if not self.current_queue:
            self.current_queue = self.library.get_all_keys()
        if not self.current_queue:
            return
        self.queue_index -= 1
        # Wrap to the last item when moving before the first track.
        if self.queue_index < 0:
            self.queue_index = len(self.current_queue) - 1
        self.play_track(self.current_queue[self.queue_index])

    def toggle_pause(self):
        # Pause/unpause only works when pygame is available and a track is active.
        if not HAS_PYGAME:
            return
        if self.current_key is None:
            return
        if self.is_paused:
            # Resume playback and restart progress updates.
            pygame.mixer.music.unpause()
            self.is_paused = False
            self.update_progress()
        else:
            # Pause audio and stop progress updates until resumed.
            pygame.mixer.music.pause()
            self.is_paused = True

    def stop_music(self):
        # Cancel progress timer so the UI stops updating after Stop is pressed.
        if self.progress_job is not None:
            self.window.after_cancel(self.progress_job)
            self.progress_job = None
        if HAS_PYGAME:
            pygame.mixer.music.stop()

        # Reset all displayed playback information.
        self.current_key = None
        self.is_paused = False
        self.track_length = 0
        self.now_playing.config(text="No track playing")
        self.time_label.config(text="0:00")
        self.duration_label.config(text="0:00")
        self.update_progress_bar(0)

    def change_volume(self, value):
        # ttk.Scale passes the value as a string-like value, so convert to float.
        if HAS_PYGAME:
            pygame.mixer.music.set_volume(float(value) / 100)

    def get_track_length(self, audio_path):
        # pygame.Sound can read the audio duration for the progress bar.
        try:
            sound = pygame.mixer.Sound(audio_path)
            return int(sound.get_length())
        except Exception:
            # If duration cannot be read, keep the app running with 0 seconds.
            return 0

    def format_time(self, seconds):
        # Convert seconds into m:ss format for the player bar.
        minutes = seconds // 60
        seconds = seconds % 60
        return f"{minutes}:{seconds:02d}"

    def update_progress(self):
        # Stop updating when there is no real audio, no selected track or playback is paused.
        if not HAS_PYGAME or self.current_key is None or self.is_paused:
            return

        # pygame returns milliseconds since playback started.
        position = pygame.mixer.music.get_pos()
        if position < 0:
            position = 0
        seconds = position // 1000
        self.time_label.config(text=self.format_time(seconds))

        # Only draw a fraction if the total length is known.
        if self.track_length > 0:
            self.update_progress_bar(seconds / self.track_length)

        # Schedule the next progress update while music is still playing.
        if pygame.mixer.music.get_busy():
            self.progress_job = self.window.after(500, self.update_progress)
        else:
            self.update_progress_bar(0)

    def update_progress_bar(self, fraction):
        # Clamp the progress fraction so drawing never goes outside the canvas.
        if fraction < 0:
            fraction = 0
        if fraction > 1:
            fraction = 1

        # Redraw the progress bar from scratch each time.
        self.progress_canvas.delete("all")
        width = self.progress_canvas.winfo_width()
        if width < 10:
            # Canvas width is tiny before first layout pass, so use a fallback.
            width = 300
        height = 10
        self.progress_canvas.create_rectangle(0, 0, width, height, fill=style.PROGRESS_BG, outline="")
        self.progress_canvas.create_rectangle(0, 0, width * fraction, height, fill=style.ACCENT, outline="")

    def show_now_playing_image(self, image_path):
        # Show fallback text if PIL is missing or no valid artwork exists.
        if not HAS_PIL or not image_path or not os.path.exists(image_path):
            self.current_photo = None
            self.art_label.config(image="", text="No Image")
            return

        # Resize artwork for the compact bottom player bar.
        image = Image.open(image_path)
        image.thumbnail((70, 70))
        self.current_photo = ImageTk.PhotoImage(image)
        self.art_label.config(image=self.current_photo, text="")


if __name__ == "__main__":
    # Program entry point.
    root = tk.Tk()
    JukeBox(root)
    root.mainloop()
