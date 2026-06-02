# This file contains the data model classes for the program.
# The GUI files only display or update data; the track data itself lives here.


class LibraryItem:
    """A single music track in the jukebox library."""

    def __init__(self, name, artist, rating=0, audio_path="", image_path=""):
        # Private attributes are used to show encapsulation in OOP.
        # Other classes should read them through properties instead of changing them directly.
        self._name = name
        self._artist = artist
        self._rating = 0
        self._play_count = 0
        self._audio_path = audio_path
        self._image_path = image_path

        # Rating is set through set_rating() so the 0-5 validation is always applied.
        self.set_rating(rating)

    @property
    def name(self):
        # Property getter lets other classes read the name safely.
        return self._name

    @name.setter
    def name(self, value):
        # Setter keeps the public interface simple: item.name = "New Name".
        self._name = value

    @property
    def artist(self):
        return self._artist

    @artist.setter
    def artist(self, value):
        self._artist = value

    @property
    def rating(self):
        # Rating has no setter because updates should go through set_rating().
        return self._rating

    @property
    def play_count(self):
        # Play count is read-only from outside; it is changed by increment_play_count().
        return self._play_count

    @property
    def audio_path(self):
        # Stores the local audio file path used by pygame playback.
        return self._audio_path

    @audio_path.setter
    def audio_path(self, value):
        self._audio_path = value

    @property
    def image_path(self):
        # Stores the local image file path used by the GUI artwork preview.
        return self._image_path

    @image_path.setter
    def image_path(self, value):
        self._image_path = value

    def stars(self):
        # Converts the numeric rating into stars so list rows are easy to read.
        return "★" * self.rating + "☆" * (5 - self.rating)

    def media_type(self):
        # Base class type; AlbumTrack overrides this to show polymorphism.
        return "Music Track"

    def info(self):
        # Shared text format used when listing or debugging track data.
        return f"{self.name} - {self.artist} {self.stars()}"

    def set_rating(self, rating):
        # Important validation: ratings outside 0-5 are ignored.
        if isinstance(rating, int) and 0 <= rating <= 5:
            self._rating = rating

    def increment_play_count(self):
        # Called every time a track is played so usage is recorded.
        self._play_count += 1

    def matches_artist(self, artist):
        # Case-insensitive comparison makes filtering easier for the user.
        return self.artist.lower() == artist.lower()

    def matches_keyword(self, keyword):
        # Search checks both title and artist in the base class.
        keyword = keyword.lower()
        return keyword in self.name.lower() or keyword in self.artist.lower()


class AlbumTrack(LibraryItem):
    """A music track that also stores its album name."""

    def __init__(self, name, artist, album, rating=0, audio_path="", image_path=""):
        # Inheritance: reuse all LibraryItem fields, then add the album field.
        super().__init__(name, artist, rating, audio_path, image_path)
        self._album = album

    @property
    def album(self):
        return self._album

    @album.setter
    def album(self, value):
        self._album = value

    def media_type(self):
        # Polymorphism: same method name, different output for album tracks.
        return "Album Track"

    def info(self):
        # AlbumTrack extends the base info with album name.
        return f"{self.name} - {self.artist} ({self.album}) {self.stars()}"

    def matches_keyword(self, keyword):
        # AlbumTrack can also be found by searching the album name.
        keyword = keyword.lower()
        return super().matches_keyword(keyword) or keyword in self.album.lower()
