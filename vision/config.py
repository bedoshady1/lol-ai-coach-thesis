"""Paths and fixed numbers for the vision proof (EXECUTION_VLM_PLAN.md).

Values marked PROPOSED are our own choices. They may change only during the pilot (Task 14);
once research/vision_eval/bar.json is committed they are frozen.
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "vision_data"                    # clips, frames, icons, reports: never in git
LABELS = ROOT / "research" / "vision_labels"   # owner's labels: committed (champion names and times only)
EVAL = ROOT / "research" / "vision_eval"       # fights, sets, sensors, answers, results, bar: committed
FIELDS_FILE = pathlib.Path(__file__).parent / "replay_fields.json"
HUD_FILE = pathlib.Path(__file__).parent / "hud_layout.json"
GEMINI_KEY_FILE = ROOT / ".gemini_key"

# Section 2: fight windows
MERGE_GAP_S = 15.0
LEAD_S = 20.0           # PROPOSED
TAIL_S = 5.0            # PROPOSED
NEAR_UNITS = 2500       # same radius as demo/analyze.py PARAMS["r_near"]
MAP_MAX = 14870         # same as demo/analyze.py PARAMS["map_max"]

# Recording
RECORD_FPS = 30
RECORD_W, RECORD_H = 1920, 1080
RECORD_OVERSHOOT = 3.0   # G1: the client stops at its own clock; video covers only ~45% of the requested window (PROPOSED fix)

# Sections 3 and 5: matching tolerances (PROPOSED)
DEATH_TOL_S = 2.0
CAST_TOL_S = 0.3
DODGE_TOL_S = 1.0
POS_TOL_S = 1.0
DEDUPE_DEATH_S = 3.0    # the same victim reported again within this gap is the same death

# Section 4: frame plan (PROPOSED, fixed after the pilot)
PIECE_S = 2.0
FRAMES_PER_PIECE = 4
B_BEFORE_S, B_AFTER_S, B_STEP_S = 0.3, 1.2, 0.1
C_BEFORE_S, C_STEP_S = 1.0, 0.125
D_STEP_S = 0.5
HUD_STEP_S = 0.1
IMG_WIDTH = 960

# Labels and sampling
ABILITY_KEYS = ["Q", "W", "E", "R"]
CAST_OUTCOMES = ["hit", "missed", "na"]
POS_CATEGORIES = ["ahead_of_team", "alone", "in_range_of_several", "unwarded_bush_or_fog", "cut_off", "other"]
MAIN_SET_N = 20
SAMPLE_SEED = 2026
BOOT_N = 2000
