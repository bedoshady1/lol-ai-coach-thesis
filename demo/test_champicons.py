"""Tests for champicons.py (temp cache folders, no network)."""
import pathlib, sys, tempfile
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import champicons, testkit

PNG = b"\x89PNG\r\n\x1a\n" + b"x" * 40


def match(*ids):
    return {"info": {"participants": [{"championName": c} for c in ids]}}


def with_cache(fn):
    d = pathlib.Path(tempfile.mkdtemp(prefix="champicons_"))
    old = champicons.CACHES
    champicons.CACHES = [d]
    try:
        return fn(d)
    finally:
        champicons.CACHES = old


def test_cached_portraits_become_data_uris_under_display_names():
    def run(d):
        (d / "16.99.1").mkdir()
        (d / "16.99.1" / "Kaisa.png").write_bytes(PNG)
        (d / "16.99.1" / "Kayn.png").write_bytes(PNG)
        r = champicons.for_match(match("Kaisa", "Kayn", "Kayn"), "16.99.1", {"Kaisa": "Kai'Sa", "Kayn": "Kayn"}, download=False)
        assert sorted(r) == ["Kai'Sa", "Kayn"] and r["Kayn"].startswith("data:image/png;base64,")
    with_cache(run)


def test_a_missing_portrait_is_left_out_not_a_crash():
    with_cache(lambda d: None)
    r = with_cache(lambda d: champicons.for_match(match("Nobody"), "16.99.1", {}, download=False))
    assert r == {}


def test_download_only_accepts_a_small_png():
    old = champicons.urllib.request.urlopen

    class R:
        def __init__(self, b): self.b = b
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def read(self, n): return self.b[:n]

    def run(d):
        champicons.urllib.request.urlopen = lambda *a, **k: R(PNG)
        assert champicons._download("Zed", "16.99.1") == PNG and (d / "16.99.1" / "Zed.png").exists()
        champicons.urllib.request.urlopen = lambda *a, **k: R(b"<html>not a png</html>")
        assert champicons._download("Zed2", "16.99.1") is None
        champicons.urllib.request.urlopen = lambda *a, **k: R(PNG + b"y" * champicons.MAX_BYTES)
        assert champicons._download("Zed3", "16.99.1") is None
    try:
        with_cache(run)
    finally:
        champicons.urllib.request.urlopen = old


testkit.run(globals())
