# Post-training chain for Plan 4 (Tasks 5 and 6), run as the scheduled task coach-train-chain2. Waits for chain.done (training finished).
# Export route: Unsloth merged 16-bit model -> `ollama create ... -q q4_K_M` (no llama.cpp, CMake or compiler on this machine, so the plan's route A fails
# and route B's download is avoided). If export or create fails, the tuned steps are SKIPPED and the stock and few-shot runs still happen.
# Tuned model is Qwen3-4B (8B does not fit the GPU for QLoRA), named coach-qwen3-4b-v1. Logs: dataset\train\v1\chain2.log and one log per step.
$ErrorActionPreference = "Continue"
Set-Location C:\Users\Bedon\Desktop\bachproj
$py = "C:\Users\Bedon\venvs\coach-train\Scripts\python.exe"   # training venv (GPU export)
$sys = "python"                                               # system python (demo, evals)
$V = "dataset\train\v1"
$env:PYTHONIOENCODING = "utf-8"; $env:PYTHONUTF8 = "1"; $env:HF_HUB_OFFLINE = "1"
$TUNED = "coach-qwen3-4b-v1"

function Log($m) { "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') $m" | Tee-Object -FilePath "$V\chain2.log" -Append }
Add-Type -Namespace Win2 -Name Power -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
[void][Win2.Power]::SetThreadExecutionState([uint32]2147483649)

Log "chain2 started, waiting for chain.done"
while (-not (Test-Path "$V\chain.done")) { Start-Sleep 60 }
Log "training chain done"
$tunedOk = $false

# --- export and create (GPU is free now) ---
ollama stop qwen3:8b 2>&1 | Out-Null
Remove-Item "$V\merged" -Recurse -Force -ErrorAction SilentlyContinue
& $py demo\export_gguf.py --adapter "$V\run1\adapter" --out "$V\merged" --merged-only *> "$V\export.log"
if ($LASTEXITCODE -eq 0 -and (Test-Path "$V\merged\config.json")) {
    cmd /c "ollama show qwen3:8b --modelfile > $V\stock.Modelfile"
    & $sys demo\make_modelfile.py "$V\stock.Modelfile" "$V\merged" "$V\tuned.Modelfile" *> "$V\modelfile.log"
    if ($LASTEXITCODE -eq 0) {
        ollama create $TUNED -f "$V\tuned.Modelfile" -q q4_K_M *> "$V\ollama_create.log"
        if ($LASTEXITCODE -eq 0) { $tunedOk = $true; Log "tuned model created: $TUNED" } else { Log "ollama create FAILED (exit $LASTEXITCODE), see $V\ollama_create.log" }
    } else { Log "make_modelfile FAILED, see $V\modelfile.log" }
} else { Log "export FAILED (exit $LASTEXITCODE), see $V\export.log" }
if (-not $tunedOk) { Log "TUNED STEPS WILL BE SKIPPED" }

function Step($name, $cmd) { Log "start: $name"; Invoke-Expression "$cmd *> `"$V\step_$name.log`""; Log "end: $name (exit $LASTEXITCODE)" }

# --- sanity check of the tuned model on TRAINING briefs (not a result), then remove those records ---
if ($tunedOk) {
    Step "tuned_sanity_fight" "& $sys demo\eval_frozen.py --task fight --model $TUNED --tag p4_smoke_tuned --split train --limit 5"
    Step "tuned_sanity_report" "& $sys demo\eval_frozen.py --task report --model $TUNED --tag p4_smoke_tuned --split train --limit 3"
    Remove-Item research\llm_eval\p4_smoke_tuned_*.jsonl -ErrorAction SilentlyContinue
}

# --- stock and few-shot on the 300 + 300 frozen test briefs ---
Step "stock_fight"    "& $sys demo\eval_frozen.py --task fight  --model qwen3:8b --variant plain   --tag p4_stock"
Step "stock_report"   "& $sys demo\eval_frozen.py --task report --model qwen3:8b --variant plain   --tag p4_stock"
Step "fewshot_fight"  "& $sys demo\eval_frozen.py --task fight  --model qwen3:8b --variant fewshot --tag p4_fewshot"
Step "fewshot_report" "& $sys demo\eval_frozen.py --task report --model qwen3:8b --variant fewshot --tag p4_fewshot"
Step "spot_stock"     "& $sys demo\spotcheck.py notes --model qwen3:8b --tag p4_stock"

# --- tuned on the same briefs, then the verdict ---
if ($tunedOk) {
    Step "tuned_fight"  "& $sys demo\eval_frozen.py --task fight  --model $TUNED --variant plain --tag p4_tuned"
    Step "tuned_report" "& $sys demo\eval_frozen.py --task report --model $TUNED --variant plain --tag p4_tuned"
    Step "spot_tuned"   "& $sys demo\spotcheck.py notes --model $TUNED --tag p4_tuned"
    Step "verdict"      "& $sys demo\keep_or_drop.py --write"
    Step "sheet"        "& $sys demo\spotcheck.py sheet --a p4_stock --b p4_tuned"
}
New-Item "$V\chain2.done" -ItemType File -Force | Out-Null
Log "chain2 finished (tuned steps ran: $tunedOk)"
