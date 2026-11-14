# Plan C chain v3 (fight notes with facts v3 + advice): train Qwen3-4B on the 200 Claude-written notes, merge, convert to GGUF Q8_0, import into Ollama as coach-fight-v3,
# then run the frozen 100-sheet v3 test for stock, few-shot and tuned, apply the committed rule (research/train/keep_or_drop_rule_v3.json), and build the two blinded sheets for the owner.
# Scheduled task coach-train-chain6 (survives the Claude session). Logs: dataset\train\v3\chain6.log and one log per step. chain6.done marks the end.
# Config (committed with this script): QLoRA rank 16, lr 2e-4, 3 epochs, batch 1 x 8, max_seq 2560, base = the local Qwen3-4B nf4 copy, first-pass data = all 200 notes.
$ErrorActionPreference = "Continue"
Set-Location C:\Users\Bedon\Desktop\bachproj
$py = "C:\Users\Bedon\venvs\coach-train\Scripts\python.exe"
$sys = "python"
$V1 = "dataset\train\v1"; $V = "dataset\train\v3"; New-Item $V -ItemType Directory -Force | Out-Null
$env:PYTHONIOENCODING = "utf-8"; $env:PYTHONUTF8 = "1"; $env:HF_HUB_OFFLINE = "1"; $env:FIGHT_SET_VERSION = "3"
$TUNED = "coach-fight-v3"
$DATA = "research\train\notes_v2\train_notes_v2.jsonl"

function Log($m) { "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') $m" | Tee-Object -FilePath "$V\chain6.log" -Append }
Add-Type -Namespace Win6 -Name Power -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
[void][Win6.Power]::SetThreadExecutionState([uint32]2147483649)
function Step($name, $cmd) { Log "start: $name"; Invoke-Expression "$cmd *> `"$V\step6_$name.log`""; Log "end: $name (exit $LASTEXITCODE)" }

Log "chain6 started"
Get-Process ollama* -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue   # free the GPU for training
Start-Sleep 5

# 1. measure, then train (resume: if run3\summary.json already exists the training finished earlier and is not repeated)
if (-not (Test-Path "$V\run3\summary.json")) {
& $py demo\train_qlora.py --out "$V\measure" --measure --base "$V1\qwen3-4b-bnb4" --data $DATA --epochs 3 *> "$V\measure6.log"
if ($LASTEXITCODE -ne 0 -or -not (Test-Path "$V\measure\lengths.json")) { Log "STOP: measure failed, see $V\measure6.log"; exit 1 }
Log ("measure done: " + (Get-Content "$V\measure\lengths.json" -Raw).Replace("`n", " ").Replace("`r", ""))
Remove-Item "$V\run3" -Recurse -Force -ErrorAction SilentlyContinue
& $py demo\train_qlora.py --out "$V\run3" --base "$V1\qwen3-4b-bnb4" --data $DATA --epochs 3 *> "$V\run3.log"
if ($LASTEXITCODE -ne 0 -or -not (Test-Path "$V\run3\summary.json")) { Log "STOP: training failed (exit $LASTEXITCODE), see $V\run3.log"; exit 2 }
}
$f = Get-Content "$V\run3\summary.json" -Raw | ConvertFrom-Json
Log "training done: steps=$($f.steps) seconds=$($f.seconds) vram_peak_mb=$($f.vram_peak_mb) final_loss=$($f.final_loss) examples=$($f.examples) dropped=$($f.dropped_too_long)"

# 2. merge, convert, import
Remove-Item "$V\merged" -Recurse -Force -ErrorAction SilentlyContinue
& $py demo\merge_peft.py --base "$V1\qwen3-4b-16bit" --adapter "$V\run3\adapter" --out "$V\merged" *> "$V\merge6.log"
if ($LASTEXITCODE -ne 0 -or -not (Test-Path "$V\merged\config.json")) { Log "STOP: merge failed, see $V\merge6.log"; exit 3 }
Log "merge done"
& $py C:\Users\Bedon\llamacpp\convert_hf_to_gguf.py "$V\merged" --outfile "$V\merged_q8.gguf" --outtype q8_0 *> "$V\gguf6.log"
if ($LASTEXITCODE -ne 0 -or -not (Test-Path "$V\merged_q8.gguf")) { Log "STOP: GGUF conversion failed, see $V\gguf6.log"; exit 4 }
Log "gguf done: $((Get-Item "$V\merged_q8.gguf").Length) bytes"

Start-Process -FilePath "ollama" -ArgumentList "serve" -WindowStyle Hidden
for ($i = 0; $i -lt 30; $i++) { Start-Sleep 2; try { Invoke-WebRequest http://127.0.0.1:11434/api/tags -UseBasicParsing -TimeoutSec 3 | Out-Null; break } catch {} }
& $sys demo\make_modelfile.py "$V1\stock.Modelfile" "$V\merged_q8.gguf" "$V\tuned.Modelfile" *> "$V\modelfile6.log"
if ($LASTEXITCODE -ne 0) { Log "STOP: make_modelfile failed, see $V\modelfile6.log"; exit 5 }
ollama create $TUNED -f "$V\tuned.Modelfile" *> "$V\ollama_create6.log"
if ($LASTEXITCODE -ne 0) { Log "STOP: ollama create failed (exit $LASTEXITCODE), see $V\ollama_create6.log"; exit 6 }
Log "tuned model created: $TUNED"

# 3. sanity check on TRAINING sheets (not a result; the records are removed), then the frozen test
Step "sanity" "& $sys demo\eval_fight2.py --model $TUNED --variant plain --tag p6_smoke_tuned --split train --limit 5"
Remove-Item research\llm_eval\p6_smoke_tuned_*.jsonl -ErrorAction SilentlyContinue
Step "tuned"   "& $sys demo\eval_fight2.py --model $TUNED --variant plain --tag p6_tuned"
Step "stock"   "& $sys demo\eval_fight2.py --model qwen3:8b --variant plain --tag p6_stock"
Step "fewshot" "& $sys demo\eval_fight2.py --model qwen3:8b --variant fewshot --tag p6_fewshot"
Step "verdict" "& $sys demo\keep_or_drop.py --rule research\train\keep_or_drop_rule_v3.json --write"
Step "blind" "& $sys demo\blindsheet2.py --a p6_tuned --b p6_stock --shown final"
Step "blind_fewshot" "& $sys demo\blindsheet2.py --a p6_tuned --b p6_fewshot --shown final --suffix _fewshot"
New-Item "$V\chain6.done" -ItemType File -Force | Out-Null
Log "chain6 finished"
