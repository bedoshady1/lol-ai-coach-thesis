# Plan C chain (v2 fight notes): train Qwen3-4B on the 200 Claude-written notes, merge, convert to GGUF Q8_0, import into Ollama as coach-fight-v2,
# then run the frozen 100-sheet test for stock, few-shot and tuned, and apply the committed rule (research/train/keep_or_drop_rule_v2.json).
# Scheduled task coach-train-chain5 (survives the Claude session). Logs: dataset\train\v2\chain5.log and one log per step. chain5.done marks the end.
# Config (committed with this script): QLoRA rank 16, lr 2e-4, 3 epochs, batch 1 x 8, max_seq 2560, base = the local Qwen3-4B nf4 copy, first-pass data = all 200 notes.
$ErrorActionPreference = "Continue"
Set-Location C:\Users\Bedon\Desktop\bachproj
$py = "C:\Users\Bedon\venvs\coach-train\Scripts\python.exe"
$sys = "python"
$V1 = "dataset\train\v1"; $V = "dataset\train\v2"
$env:PYTHONIOENCODING = "utf-8"; $env:PYTHONUTF8 = "1"; $env:HF_HUB_OFFLINE = "1"
$TUNED = "coach-fight-v2"
$DATA = "research\train\notes_v2\train_notes_v2.jsonl"

function Log($m) { "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') $m" | Tee-Object -FilePath "$V\chain5.log" -Append }
Add-Type -Namespace Win5 -Name Power -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
[void][Win5.Power]::SetThreadExecutionState([uint32]2147483649)
function Step($name, $cmd) { Log "start: $name"; Invoke-Expression "$cmd *> `"$V\step5_$name.log`""; Log "end: $name (exit $LASTEXITCODE)" }

Log "chain5 started"
Get-Process ollama* -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue   # free the GPU for training
Start-Sleep 5

# 1. measure, then train
& $py demo\train_qlora.py --out "$V\measure" --measure --base "$V1\qwen3-4b-bnb4" --data $DATA --epochs 3 *> "$V\measure5.log"
if ($LASTEXITCODE -ne 0 -or -not (Test-Path "$V\measure\lengths.json")) { Log "STOP: measure failed, see $V\measure5.log"; exit 1 }
Log ("measure done: " + (Get-Content "$V\measure\lengths.json" -Raw).Replace("`n", " ").Replace("`r", ""))
Remove-Item "$V\run2" -Recurse -Force -ErrorAction SilentlyContinue
& $py demo\train_qlora.py --out "$V\run2" --base "$V1\qwen3-4b-bnb4" --data $DATA --epochs 3 *> "$V\run2.log"
if ($LASTEXITCODE -ne 0 -or -not (Test-Path "$V\run2\summary.json")) { Log "STOP: training failed (exit $LASTEXITCODE), see $V\run2.log"; exit 2 }
$f = Get-Content "$V\run2\summary.json" -Raw | ConvertFrom-Json
Log "training done: steps=$($f.steps) seconds=$($f.seconds) vram_peak_mb=$($f.vram_peak_mb) final_loss=$($f.final_loss) examples=$($f.examples) dropped=$($f.dropped_too_long)"

# 2. merge, convert, import
Remove-Item "$V\merged" -Recurse -Force -ErrorAction SilentlyContinue
& $py demo\merge_peft.py --base "$V1\qwen3-4b-16bit" --adapter "$V\run2\adapter" --out "$V\merged" *> "$V\merge5.log"
if ($LASTEXITCODE -ne 0 -or -not (Test-Path "$V\merged\config.json")) { Log "STOP: merge failed, see $V\merge5.log"; exit 3 }
Log "merge done"
& $py C:\Users\Bedon\llamacpp\convert_hf_to_gguf.py "$V\merged" --outfile "$V\merged_q8.gguf" --outtype q8_0 *> "$V\gguf5.log"
if ($LASTEXITCODE -ne 0 -or -not (Test-Path "$V\merged_q8.gguf")) { Log "STOP: GGUF conversion failed, see $V\gguf5.log"; exit 4 }
Log "gguf done: $((Get-Item "$V\merged_q8.gguf").Length) bytes"

Start-Process -FilePath "ollama" -ArgumentList "serve" -WindowStyle Hidden
for ($i = 0; $i -lt 30; $i++) { Start-Sleep 2; try { Invoke-WebRequest http://127.0.0.1:11434/api/tags -UseBasicParsing -TimeoutSec 3 | Out-Null; break } catch {} }
& $sys demo\make_modelfile.py "$V1\stock.Modelfile" "$V\merged_q8.gguf" "$V\tuned.Modelfile" *> "$V\modelfile5.log"
if ($LASTEXITCODE -ne 0) { Log "STOP: make_modelfile failed, see $V\modelfile5.log"; exit 5 }
ollama create $TUNED -f "$V\tuned.Modelfile" *> "$V\ollama_create5.log"
if ($LASTEXITCODE -ne 0) { Log "STOP: ollama create failed (exit $LASTEXITCODE), see $V\ollama_create5.log"; exit 6 }
Log "tuned model created: $TUNED"

# 3. sanity check on TRAINING sheets (not a result; the records are removed), then the frozen test
Step "sanity" "& $sys demo\eval_fight2.py --model $TUNED --variant plain --tag p5_smoke_tuned --split train --limit 5"
Remove-Item research\llm_eval\p5_smoke_tuned_*.jsonl -ErrorAction SilentlyContinue
Step "tuned"   "& $sys demo\eval_fight2.py --model $TUNED --variant plain --tag p5_tuned"
Step "stock"   "& $sys demo\eval_fight2.py --model qwen3:8b --variant plain --tag p5_stock"
Step "fewshot" "& $sys demo\eval_fight2.py --model qwen3:8b --variant fewshot --tag p5_fewshot"
Step "verdict" "& $sys demo\keep_or_drop.py --rule research\train\keep_or_drop_rule_v2.json --write"
New-Item "$V\chain5.done" -ItemType File -Force | Out-Null
Log "chain5 finished"
