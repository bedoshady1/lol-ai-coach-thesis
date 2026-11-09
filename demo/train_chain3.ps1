# Third chain for Plan 4: the first export failed (Unsloth will not merge into the nf4 copy). Waits for the 16-bit Qwen3-4B download (curl4b16.done),
# merges the adapter with plain PEFT (CPU), imports the merged model into Ollama (-q q4_K_M) and runs the TUNED steps that chain2 skipped.
# The stock and few-shot runs already exist from chain2 (p4_stock_*, p4_fewshot_*, spotcheck_p4_stock.jsonl) and are not repeated.
# Scheduled task coach-train-chain3. Logs: dataset\train\v1\chain3.log and one log per step.
$ErrorActionPreference = "Continue"
Set-Location C:\Users\Bedon\Desktop\bachproj
$py = "C:\Users\Bedon\venvs\coach-train\Scripts\python.exe"
$sys = "python"
$V = "dataset\train\v1"
$env:PYTHONIOENCODING = "utf-8"; $env:PYTHONUTF8 = "1"; $env:HF_HUB_OFFLINE = "1"
$TUNED = "coach-qwen3-4b-v1"

function Log($m) { "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') $m" | Tee-Object -FilePath "$V\chain3.log" -Append }
Add-Type -Namespace Win3 -Name Power -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
[void][Win3.Power]::SetThreadExecutionState([uint32]2147483649)

Log "chain3 started, waiting for the 16-bit download (curl4b16.done)"
while (-not (Test-Path "$V\curl4b16.done")) { Start-Sleep 60 }
Log "16-bit base present"
$tunedOk = $false

ollama stop qwen3:8b 2>&1 | Out-Null
Remove-Item "$V\merged" -Recurse -Force -ErrorAction SilentlyContinue
& $py demo\merge_peft.py --base "$V\qwen3-4b-16bit" --adapter "$V\run1\adapter" --out "$V\merged" *> "$V\merge.log"
if ($LASTEXITCODE -eq 0 -and (Test-Path "$V\merged\config.json")) {
    Log "merge done"
    cmd /c "ollama show qwen3:8b --modelfile > $V\stock.Modelfile"
    & $sys demo\make_modelfile.py "$V\stock.Modelfile" "$V\merged" "$V\tuned.Modelfile" *> "$V\modelfile.log"
    if ($LASTEXITCODE -eq 0) {
        ollama create $TUNED -f "$V\tuned.Modelfile" -q q4_K_M *> "$V\ollama_create.log"
        if ($LASTEXITCODE -eq 0) { $tunedOk = $true; Log "tuned model created: $TUNED" } else { Log "ollama create FAILED (exit $LASTEXITCODE), see $V\ollama_create.log" }
    } else { Log "make_modelfile FAILED, see $V\modelfile.log" }
} else { Log "merge FAILED (exit $LASTEXITCODE), see $V\merge.log" }

function Step($name, $cmd) { Log "start: $name"; Invoke-Expression "$cmd *> `"$V\step_$name.log`""; Log "end: $name (exit $LASTEXITCODE)" }

if ($tunedOk) {
    # sanity check on TRAINING briefs (not a result); those records are removed afterwards
    Step "tuned_sanity_fight"  "& $sys demo\eval_frozen.py --task fight  --model $TUNED --tag p4_smoke_tuned --split train --limit 5"
    Step "tuned_sanity_report" "& $sys demo\eval_frozen.py --task report --model $TUNED --tag p4_smoke_tuned --split train --limit 3"
    Remove-Item research\llm_eval\p4_smoke_tuned_*.jsonl -ErrorAction SilentlyContinue
    Step "tuned_fight"  "& $sys demo\eval_frozen.py --task fight  --model $TUNED --variant plain --tag p4_tuned"
    Step "tuned_report" "& $sys demo\eval_frozen.py --task report --model $TUNED --variant plain --tag p4_tuned"
    Step "spot_tuned"   "& $sys demo\spotcheck.py notes --model $TUNED --tag p4_tuned"
    Step "verdict"      "& $sys demo\keep_or_drop.py --write"
    Step "sheet"        "& $sys demo\spotcheck.py sheet --a p4_stock --b p4_tuned"
}
New-Item "$V\chain3.done" -ItemType File -Force | Out-Null
Log "chain3 finished (tuned steps ran: $tunedOk)"
