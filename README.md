# AI Post-Match Coach for League of Legends (bachelor thesis project)

Thesis: *Enhancing Gaming Experience Through AI Coaching* (GIU Cairo). Project memory and all findings: `CLAUDE.md`.

## What is here
- `examples/` - finished reports you can open by double-click (no install): `3_demo_games_rule_based.html` (3 games, rule engine only) and two AI-written reports of real games (`*_ai.html`, written by a local Qwen3-8B and checked by the grounding gate).
- `demo/` - the pipeline: `analyze.py` (match + timeline -> facts), `engine.py` (rules -> findings), `coach.py` (LLM brief + grounding gate), `llm.py` (Ollama client), `app.py` (local web app), `eval_llm.py` (model test), `riot_live.py` (live Riot lookup).
- `collector/` - resumable Riot API collector that built Dataset v1 (20,000 ranked matches; **not in the repo**, 1.5 GB and contains player identifiers).
- `research/` - LLM selection report.

## Run on another machine
1. Install Python 3.11+ and (for AI text) [Ollama](https://ollama.com), then `ollama pull qwen3:8b`.
2. `python demo/app.py` -> http://127.0.0.1:8800
3. Saved games need the dataset/probe files (not in the repo); a Riot ID lookup needs a development key in a file named `.riot_key` in the project root (24 h life, never commit it).

## Not in the repo on purpose
`.riot_key`, `dataset/`, `probe_output/raw/`, `demo/live_cache/` (API key and player identifiers).
