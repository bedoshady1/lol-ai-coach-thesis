# NOT RUN, NOT SCHEDULED: the owner said (2026-11-17) to hold the training step until they say so. Do not start this script or register the task before then.
# Plan C chain v4 (fight notes with verdicts, facts v4): train Qwen3-4B on the 400 Claude-written notes, merge, convert to GGUF Q8_0, import into Ollama as coach-fight-v4,
# then run the frozen 100-sheet v4 test for stock, few-shot and tuned, apply the committed rule (research/train/keep_or_drop_rule_v4.json), and build the two blinded sheets for the owner.
# Scheduled task coach-train-chain7 (survives the Claude session). Logs: dataset\train\v4\chain7.log and one log per step. chain7.done marks the end.
# Config (committed with this script): QLoRA rank 16, lr 2e-4, 3 epochs, batch 1 x 8, max_seq 2560, base = the local Qwen3-4B nf4 copy, data = all 400 notes (the v4 export).
$ErrorActionPreference = "Continue"
Set-Location C:\Users\Bedon\Desktop\bachproj
$py = "C:\Users\Bedon\venvs\coach-train\Scripts\python.exe"
$sys = "python"
$V1 = "dataset\train\v1"; $V = "dataset\train\v4"; New-Item $V -ItemType Directory -Force | Out-Null
$env:PYTHONIOENCODING = "utf-8"; $env:PYTHONUTF8 = "1"; $env:HF_HUB_OFFLINE = "1"; $env:FIGHT_SET_VERSION = "4"; $env:NOTE_VER = "v4"
$TUNED = "coach-fight-v4"
$MAXSEQ = 4096   # real-tokenizer lengths of the 400 v4 notes (2026-11-17): median 3,369, p95 3,630, max 3,763; the old limit 2,560 would drop every example
$VRAM_LIMIT_MB = 7600
$DATA = "research\train\notes_v4\train_notes_v4.jsonl"

function Log($m) { "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') $m" | Tee-Object -FilePath "$V\chain7.log" -Append }
Add-Type -Namespace Win7 -Name Power -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
[void][Win7.Power]::SetThreadExecutionState([uint32]2147483649)
function Step($name, $cmd) { Log "start: $name"; Invoke-Expression "$cmd *> `"$V\step7_$name.log`""; Log "end: $name (exit $LASTEXITCODE)" }

Log "chain7 started"
Get-Process ollama* -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue   # free the GPU for training
Start-Sleep 5

# 0. smoke (20 steps on the 50 longest examples at the longer sequence length): the examples are about 1,000 tokens longer than in v3, so check the memory first
if (-not (Test-Path "$Vun7\summary.json")) {
Remove-Item "$V\smoke" -Recurse -Force -ErrorAction SilentlyContinue
& $py demo\train_qlora.py --out "$V\smoke" --smoke --max-seq $MAXSEQ --base "$V1\qwen3-4b-bnb4" --data $DATA --epochs 3 *> "$V\smoke7.log"
if ($LASTEXITCODE -ne 0 -or -not (Test-Path "$V\smoke\summary.json")) { Log "STOP: smoke run failed (exit $LASTEXITCODE), see $V\smoke7.log"; exit 1 }
$sm = Get-Content "$V\smoke\summary.json" -Raw | ConvertFrom-Json
Log "smoke done: vram_peak_mb=$($sm.vram_peak_mb) seconds_per_step=$($sm.seconds_per_step) planned_full_steps=$($sm.planned_full_steps)"
if ($sm.vram_peak_mb -ge $VRAM_LIMIT_MB) { Log "STOP: smoke peak VRAM $($sm.vram_peak_mb) MB is at or above $VRAM_LIMIT_MB MB; the full run is not started"; exit 1 }
}

# 1. measure, then train (resume: if run7\summary.json already exists the training finished earlier and is not repeated)
if (-not (Test-Path "$V\run7\summary.json")) {
& $py demo\train_qlora.py --out "$V\measure" --measure --max-seq $MAXSEQ --base "$V1\qwen3-4b-bnb4" --data $DATA --epochs 3 *> "$V\measure7.log"
if ($LASTEXITCODE -ne 0 -or -not (Test-Path "$V\measure\lengths.json")) { Log "STOP: measure failed, see $V\measure7.log"; exit 1 }
Log ("measure done: " + (Get-Content "$V\measure\lengths.json" -Raw).Replace("`n", " ").Replace("`r", ""))
Remove-Item "$V\run7" -Recurse -Force -ErrorAction SilentlyContinue
& $py demo\train_qlora.py --out "$V\run7" --max-seq $MAXSEQ --base "$V1\qwen3-4b-bnb4" --data $DATA --epochs 3 *> "$V\run7.log"
if ($LASTEXITCODE -ne 0 -or -not (Test-Path "$V\run7\summary.json")) { Log "STOP: training failed (exit $LASTEXITCODE), see $V\run7.log"; exit 2 }
}
$f = Get-Content "$V\run7\summary.json" -Raw | ConvertFrom-Json
Log "training done: steps=$($f.steps) seconds=$($f.seconds) vram_peak_mb=$($f.vram_peak_mb) final_loss=$($f.final_loss) examples=$($f.examples) dropped=$($f.dropped_too_long)"

# 2. merge, convert, import
Remove-Item "$V\merged" -Recurse -Force -ErrorAction SilentlyContinue
& $py demo\merge_peft.py --base "$V1\qwen3-4b-16bit" --adapter "$V\run7\adapter" --out "$V\merged" *> "$V\merge7.log"
if ($LASTEXITCODE -ne 0 -or -not (Test-Path "$V\merged\config.json")) { Log "STOP: merge failed, see $V\merge7.log"; exit 3 }
Log "merge done"
& $py C:\Users\Bedon\llamacpp\convert_hf_to_gguf.py "$V\merged" --outfile "$V\merged_q8.gguf" --outtype q8_0 *> "$V\gguf7.log"
if ($LASTEXITCODE -ne 0 -or -not (Test-Path "$V\merged_q8.gguf")) { Log "STOP: GGUF conversion failed, see $V\gguf7.log"; exit 4 }
Log "gguf done: $((Get-Item "$V\merged_q8.gguf").Length) bytes"

Start-Process -FilePath "ollama" -ArgumentList "serve" -WindowStyle Hidden
for ($i = 0; $i -lt 30; $i++) { Start-Sleep 2; try { Invoke-WebRequest http://127.0.0.1:11434/api/tags -UseBasicParsing -TimeoutSec 3 | Out-Null; break } catch {} }
& $sys demo\make_modelfile.py "$V1\stock.Modelfile" "$V\merged_q8.gguf" "$V\tuned.Modelfile" *> "$V\modelfile7.log"
if ($LASTEXITCODE -ne 0) { Log "STOP: make_modelfile failed, see $V\modelfile7.log"; exit 5 }
ollama create $TUNED -f "$V\tuned.Modelfile" *> "$V\ollama_create7.log"
if ($LASTEXITCODE -ne 0) { Log "STOP: ollama create failed (exit $LASTEXITCODE), see $V\ollama_create7.log"; exit 6 }
Log "tuned model created: $TUNED"

# 3. sanity check on TRAINING sheets (not a result; the records are removed), then the frozen test
Step "sanity" "& $sys demo\eval_fight2.py --model $TUNED --variant plain --tag p7_smoke_tuned --split train --limit 5"
Remove-Item research\llm_eval\p7_smoke_tuned_*.jsonl -ErrorAction SilentlyContinue
Step "tuned"   "& $sys demo\eval_fight2.py --model $TUNED --variant plain --tag p7_tuned"
Step "stock"   "& $sys demo\eval_fight2.py --model qwen3:8b --variant plain --tag p7_stock"
Step "fewshot" "& $sys demo\eval_fight2.py --model qwen3:8b --variant fewshot --tag p7_fewshot"
Step "verdict" "& $sys demo\keep_or_drop.py --rule research\train\keep_or_drop_rule_v4.json --write"
Step "blind" "& $sys demo\blindsheet2.py --a p7_tuned --b p7_stock --shown final"
Step "blind_fewshot" "& $sys demo\blindsheet2.py --a p7_tuned --b p7_fewshot --shown final --suffix _fewshot"
New-Item "$V\chain7.done" -ItemType File -Force | Out-Null
Log "chain7 finished"
