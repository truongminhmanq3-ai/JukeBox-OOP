from library_item import AlbumTrack, LibraryItem


# PyTest unit tests for the LibraryItem model class.
# These tests match Stage 4 of the coursework: unit testing LibraryItem with PyTest.


def test_library_item_stores_basic_track_data():
    # Arrange: create one normal track object with all important fields.
    item = LibraryItem("Shape of You", "Ed Sheeran", 4, "shape.mp3", "shape.jpg")

    # Assert: properties should return the same data that was passed into the constructor.
    assert item.name == "Shape of You"
    assert item.artist == "Ed Sheeran"
    assert item.rating == 4
    assert item.play_count == 0
    assert item.audio_path == "shape.mp3"
    assert item.image_path == "shape.jpg"


def test_stars_converts_rating_to_five_star_display():
    # A rating of 3 should show three filled stars and two empty stars.
    item = LibraryItem("Highway to Hell", "AC/DC", 3)

    assert item.stars() == "★★★☆☆"


def test_set_rating_accepts_valid_rating():
    # Valid ratings from 0 to 5 should update the private _rating value.
    item = LibraryItem("Promise", "Laufey", 1)

    item.set_rating(5)

    assert item.rating == 5


def test_set_rating_rejects_invalid_rating():
    # Invalid ratings should be ignored, so the old rating stays unchanged.
    item = LibraryItem("Goddess", "Laufey", 4)

    item.set_rating(8)

    assert item.rating == 4


def test_increment_play_count_adds_one_play_each_time():
    # Play count starts at 0 and increases when the track is played.
    item = LibraryItem("Roses", "The Chainsmokers", 4)

    item.increment_play_count()
    item.increment_play_count()

    assert item.play_count == 2


def test_matches_artist_is_case_insensitive():
    # Artist filter should still work when the user types different capital letters.
    item = LibraryItem("Someone Like You", "Adele", 5)

    assert item.matches_artist("adele") is True
    assert item.matches_artist("Taylor Swift") is False


def test_matches_keyword_checks_track_name_and_artist():
    # Keyword search should find a word in either the track name or artist name.
    item = LibraryItem("Another Brick in the Wall", "Pink Floyd", 4)

    assert item.matches_keyword("brick") is True
    assert item.matches_keyword("pink") is True
    assert item.matches_keyword("jazz") is False


def test_album_track_inherits_library_item_and_searches_album():
    # AlbumTrack reuses LibraryItem behaviour and adds album-specific search.
    item = AlbumTrack("Goddess", "Laufey", "Bewitched", 5)

    assert isinstance(item, LibraryItem)
    assert item.album == "Bewitched"
    assert item.media_type() == "Album Track"
    assert item.matches_keyword("bewitched") is True
