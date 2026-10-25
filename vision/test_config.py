"""Tests for vision/config.py."""
import pathlib, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import config, testkit


def test_paths_are_inside_the_repo():
    for p in (config.DATA, config.LABELS, config.EVAL):
        assert config.ROOT in p.parents, p


def test_private_files_are_git_ignored():
    for rel in ("vision_data/clips/x.webm", ".gemini_key"):
        r = subprocess.run(["git", "check-ignore", "-q", rel], cwd=config.ROOT)
        assert r.returncode == 0, f"{rel} is not ignored by .gitignore"


def test_label_vocabulary():
    assert config.ABILITY_KEYS == ["Q", "W", "E", "R"]
    assert config.CAST_OUTCOMES == ["hit", "missed", "na"]
    assert config.POS_CATEGORIES[-1] == "other" and len(config.POS_CATEGORIES) == 6


if __name__ == "__main__":
    testkit.run(globals())
