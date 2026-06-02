import os
import tkinter as tk
from tkinter import filedialog, ttk
import app_style as style
from font_manager import FontManager
from track_library import TrackLibrary


# This screen lets the user add a new song without editing the source data.
# It is separate from TrackLibrary so the library only stores valid track objects.
class TrackAdder:
    """GUI section for adding a new track with music and image files."""

    def __init__(self, window, library):
        # The main JukeBox passes in the shared TrackLibrary object.
        self.window = window
        self.library = library

        # StringVar objects connect form inputs to Python variables.
        self.name_text = tk.StringVar()
        self.artist_text = tk.StringVar()
        self.rating_text = tk.StringVar(value="0")
        self.audio_text = tk.StringVar()
        self.image_text = tk.StringVar()

        # Build the form immediately when the section is created.
        self.build_widgets()

    def build_widgets(self):
        # Section title at the top of the Add Track panel.
        title = tk.Label(
            self.window,
            text="Add Track",
            bg=style.PANEL,
            fg=style.ACCENT,
            font=FontManager.SECTION_FONT
        )
        title.pack(anchor="w", pady=(0, 10))

        form = ttk.Frame(self.window, style="Card.TFrame")
        form.pack(fill="x")

        # Reusable helper methods keep the form layout short and consistent.
        self.add_row(form, "Track Name:", self.name_text, 0)
        self.add_row(form, "Artist:", self.artist_text, 1)
        self.add_row(form, "Rating (0-5):", self.rating_text, 2)
        self.add_file_row(form, "Music File:", self.audio_text, 3, self.choose_audio)
        self.add_file_row(form, "Image File:", self.image_text, 4, self.choose_image)

        # Main action button runs validation before adding anything to the library.
        ttk.Button(form, text="Add Track", command=self.add_track_clicked, style="Accent.TButton").grid(
            row=5, column=1, sticky="ew", pady=12)

        # Status label gives user feedback without opening extra pop-up windows.
        self.status = ttk.Label(self.window, text="Add a track using local music and image files.", style="Status.TLabel")
        self.status.pack(fill="x", pady=(10, 0))

    def add_row(self, parent, label, variable, row):
        # Creates a normal label and entry row for name, artist and rating.
        ttk.Label(parent, text=label, style="Card.TLabel").grid(row=row, column=0, sticky="w", pady=5)
        ttk.Entry(parent, textvariable=variable, width=45).grid(row=row, column=1, sticky="ew", pady=5)

    def add_file_row(self, parent, label, variable, row, command):
        # File rows include a Browse button that opens a file dialog.
        ttk.Label(parent, text=label, style="Card.TLabel").grid(row=row, column=0, sticky="w", pady=5)
        ttk.Entry(parent, textvariable=variable, width=45).grid(row=row, column=1, sticky="ew", pady=5)
        ttk.Button(parent, text="Browse", command=command).grid(row=row, column=2, padx=5)

    def choose_audio(self):
        # Only show common audio formats first, but allow all files if needed.
        path = filedialog.askopenfilename(
            title="Choose Music File",
            filetypes=[("Audio files", "*.mp3 *.wav *.ogg"), ("All files", "*.*")]
        )
        if path:
            # Save the chosen path in the entry field.
            self.audio_text.set(path)

    def choose_image(self):
        # Image file is optional, but if selected it will be shown in the player/view panel.
        path = filedialog.askopenfilename(
            title="Choose Image File",
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.webp"), ("All files", "*.*")]
        )
        if path:
            self.image_text.set(path)

    def add_track_clicked(self):
        # Read and strip input values before validation.
        name = self.name_text.get().strip()
        artist = self.artist_text.get().strip()
        rating_input = self.rating_text.get().strip()
        audio_path = self.audio_text.get().strip()
        image_path = self.image_text.get().strip()

        # Name and artist are required because a track needs meaningful display data.
        if name == "" or artist == "":
            self.status.config(text="Name and artist are required.")
            return

        # isdigit() prevents ValueError before converting the rating to int.
        if not rating_input.isdigit():
            self.status.config(text="Rating must be a number from 0 to 5.")
            return

        rating = int(rating_input)
        # Coursework rating rule: only values from 0 to 5 are accepted.
        if rating < 0 or rating > 5:
            self.status.config(text="Rating must be between 0 and 5.")
            return

        # If a music file path was entered, it must exist before being stored.
        if audio_path and not os.path.exists(audio_path):
            self.status.config(text="Music file does not exist.")
            return

        # Same validation for optional artwork image.
        if image_path and not os.path.exists(image_path):
            self.status.config(text="Image file does not exist.")
            return

        # After all validation passes, add_track() creates a new LibraryItem and key.
        key = self.library.add_track(name, artist, rating, audio_path, image_path)

        # Clear the form so the user can add another song quickly.
        self.name_text.set("")
        self.artist_text.set("")
        self.rating_text.set("0")
        self.audio_text.set("")
        self.image_text.set("")
        self.status.config(text=f"Track added as number {key}.")


if __name__ == "__main__":
    # Allows this section to be tested by itself outside the full JukeBox app.
    root = tk.Tk()
    root.title("Add Track")
    style.setup_style(root)
    TrackAdder(root, TrackLibrary())
    root.mainloop()
