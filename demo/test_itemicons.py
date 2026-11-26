"""Tests for itemicons.py (temp cache, no network)."""
import pathlib, sys, tempfile
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import itemicons, testkit

PNG = b"\x89PNG\r\n\x1a\n" + b"x" * 40
DB = {3111: {"name": "Mercury's Treads"}, 103111: {"name": "Mercury's Treads"}, 6655: {"name": "Luden's Echo"}}


def test_id_of_prefers_the_summoners_rift_id():
    assert itemicons.id_of(DB, "Mercury's Treads") == 3111 and itemicons.id_of(DB, "Nothing") is None


def test_cached_pictures_become_data_uris_and_missing_ones_are_left_out():
    d = pathlib.Path(tempfile.mkdtemp(prefix="itemicons_"))
    old = itemicons.CACHE
    itemicons.CACHE = d
    try:
        (d / "16.99.1" / "items").mkdir(parents=True)
        (d / "16.99.1" / "items" / "3111.png").write_bytes(PNG)
        r = itemicons.for_names(["Mercury's Treads", "Luden's Echo", "Nothing"], DB, "16.99.1", download=False)
        assert list(r) == ["Mercury's Treads"] and r["Mercury's Treads"].startswith("data:image/png;base64,")
    finally:
        itemicons.CACHE = old


testkit.run(globals())
