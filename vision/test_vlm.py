"""Tests for vision/vlm.py with a fake transport (no network, no model)."""
import json, pathlib, shutil, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import config, testkit, vlm

TEST_DIR = config.DATA / "redacted" / "_test_vlm"


def frames(n):
    TEST_DIR.mkdir(parents=True, exist_ok=True)
    out = []
    for i in range(n):
        p = TEST_DIR / f"f{i}.jpg"
        p.write_bytes(b"\xff\xd8fake" + bytes([i]))
        out.append(p)
    return out


def question(images):
    return {"group": "B", "system": "sys", "user": "usr", "images": images,
            "schema": {"type": "object", "required": ["x"], "properties": {"x": {"type": "integer", "minimum": 1, "maximum": 3}}}}


class Fake:
    def __init__(self, reply):
        self.reply, self.seen = reply, []

    def __call__(self, url, body, headers):
        self.seen.append((url, body, headers))
        return self.reply


def test_parse_spec_and_slug():
    assert vlm.parse_spec("ollama:qwen3-vl:8b") == ("ollama", "qwen3-vl:8b")
    assert vlm.slug("gemini:gemini-2.5-flash") == "gemini_gemini-2.5-flash"


def test_unredacted_images_are_refused():
    try:
        vlm.ask("ollama:x", question([config.ROOT / "README.md"]), post=Fake({}))
        raise AssertionError("an image outside vision_data/redacted was accepted")
    except ValueError:
        pass


def test_ollama_request_has_images_schema_and_zero_temperature():
    fake = Fake({"message": {"content": json.dumps({"x": 2})}})
    r = vlm.ask("ollama:qwen3-vl:8b", question(frames(2)), post=fake)
    url, body, _ = fake.seen[0]
    assert url == vlm.OLLAMA and body["model"] == "qwen3-vl:8b" and body["options"]["temperature"] == 0
    assert len(body["messages"][1]["images"]) == 2 and body["format"]["properties"]["x"]["type"] == "integer"
    assert r["answer"] == {"x": 2} and r["error"] is None


def test_gemini_schema_is_uppercased_and_drops_unsupported_keys():
    s = vlm.gemini_schema({"type": "object", "required": ["x"],
                           "properties": {"x": {"type": "integer", "minimum": 1, "enum": [1, 2]}}})
    assert s == {"type": "OBJECT", "required": ["x"], "properties": {"x": {"type": "INTEGER", "enum": [1, 2]}}}


def test_gemini_request_uses_the_key_header():
    TEST_DIR.mkdir(parents=True, exist_ok=True)
    key_file = TEST_DIR / "key.txt"
    key_file.write_text("k123")
    old, config.GEMINI_KEY_FILE = config.GEMINI_KEY_FILE, key_file
    try:
        fake = Fake({"candidates": [{"content": {"parts": [{"text": json.dumps({"x": 1})}]}}]})
        r = vlm.ask("gemini:gemini-2.5-flash", question(frames(1)), post=fake)
        url, body, headers = fake.seen[0]
        assert url.endswith("/gemini-2.5-flash:generateContent") and headers == {"x-goog-api-key": "k123"}
        assert body["generationConfig"]["temperature"] == 0 and len(body["contents"][0]["parts"]) == 2
        assert r["answer"] == {"x": 1}
    finally:
        config.GEMINI_KEY_FILE = old


def test_a_non_json_answer_is_recorded_as_an_error():
    r = vlm.ask("ollama:m", question(frames(1)), post=Fake({"message": {"content": "not json"}}))
    assert r["answer"] is None and "JSON" in r["error"]


def test_zz_cleanup():
    shutil.rmtree(TEST_DIR, ignore_errors=True)


if __name__ == "__main__":
    testkit.run(globals())
