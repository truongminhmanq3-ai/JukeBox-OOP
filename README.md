# JukeBox - Python OOP Music Library

JukeBox is a desktop music library application built with Python and Tkinter for an Object-Oriented Programming coursework project. It lets users browse tracks, search and filter by artist, update ratings, create playlists, add local music files, and control playback from a shared player bar.

## Highlights

- Object-oriented structure with separate model, library manager, and GUI controller classes
- Tkinter interface with multiple sections in one main window
- Search, artist filtering, track detail view, and rating updates
- Playlist creation with next, previous, pause, stop, and volume controls
- Optional album artwork preview using Pillow
- Audio playback support using pygame
- PyTest unit tests for the core `LibraryItem` and `AlbumTrack` model behavior

## OOP Concepts Demonstrated

| Concept | Implementation |
| --- | --- |
| Encapsulation | `LibraryItem` stores track data with private attributes and controlled properties. |
| Inheritance | `AlbumTrack` extends `LibraryItem` with album-specific data. |
| Polymorphism | `media_type()`, `info()`, and `matches_keyword()` behave differently for normal tracks and album tracks. |
| Composition | `JukeBox` owns one shared `TrackLibrary` and passes it into each GUI section. |
| Separation of concerns | Model logic, library operations, styling, and GUI screens are split across focused modules. |

## Project Structure

```text
JukeBox/
  codes/
    track_player.py       # Main application entry point
    library_item.py       # Track model classes
    track_library.py      # Shared music library manager
    view_tracks.py        # Browse, search, filter, and view track details
    create_track_list.py  # Playlist creation screen
    update_tracks.py      # Rating update screen
    add_track.py          # Add local track screen
    app_style.py          # Tkinter theme and styling helpers
    test_library_item.py  # Unit tests
  music image/            # Artwork used by the demo library
  Music links/            # Local audio files, not included in GitHub commits
```

## Requirements

- Python 3.10 or newer
- Tkinter, included with most Python installations
- Pillow, optional but recommended for artwork previews
- pygame, optional but recommended for audio playback
- pytest, for running unit tests

Install Python dependencies:

```bash
pip install -r requirements.txt
```

## How To Run

```bash
cd "JukeBox/codes"
python3 track_player.py
```

If pygame is not installed, the interface can still open and the library features still work, but audio playback will be disabled.

## Testing

```bash
cd "JukeBox/codes"
pytest -q
```

## Notes For Recruiters

This project was developed as part of an Object-Oriented Programming coursework assignment. The focus is on clean class design, GUI interaction, data validation, and a practical desktop workflow rather than on a production music-streaming backend.

The repository intentionally excludes local audio files from commits because those files can be large and may require usage rights. Users can add their own audio through the application or place local files inside `JukeBox/Music links/`.

Full coursework documentation or report material can be provided on request.
