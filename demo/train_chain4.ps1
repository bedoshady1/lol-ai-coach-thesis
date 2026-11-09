# Fourth chain for Plan 4: the tuned model coach-qwen3-4b-v1 now exists in Ollama (merged with plain PEFT, converted to GGUF q8_0 with llama.cpp's converter,
# imported without quantisation, because this Ollama only quantises safetensors imports and only to int4/int8/... via MLX, and has no q4_K_M for GGUF).
# Runs the tuned steps that chain2 and chain3 skipped: tuned test runs, tuned spot-check notes, the keep-or-drop verdict, the blinded sheet.
# Scheduled task coach-train-chain4. Logs: dataset\train\v1\chain4.log and one log per step.
$ErrorActionPreference = "Continue"
Set-Location C:\Users\Bedon\Desktop\bachproj
$sys = "python"
$V = "dataset\train\v1"
$env:PYTHONIOENCODING = "utf-8"; $env:PYTHONUTF8 = "1"
$TUNED = "coach-qwen3-4b-v1"

function Log($m) { "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') $m" | Tee-Object -FilePath "$V\chain4.log" -Append }
Add-Type -Namespace Win4 -Name Power -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
[void][Win4.Power]::SetThreadExecutionState([uint32]2147483649)
function Step($name, $cmd) { Log "start: $name"; Invoke-Expression "$cmd *> `"$V\step_$name.log`""; Log "end: $name (exit $LASTEXITCODE)" }

Log "chain4 started (tuned steps)"
ollama stop qwen3:8b 2>&1 | Out-Null
Step "tuned_fight"  "& $sys demo\eval_frozen.py --task fight  --model $TUNED --variant plain --tag p4_tuned"
Step "tuned_report" "& $sys demo\eval_frozen.py --task report --model $TUNED --variant plain --tag p4_tuned"
Step "spot_tuned"   "& $sys demo\spotcheck.py notes --model $TUNED --tag p4_tuned"
Step "verdict"      "& $sys demo\keep_or_drop.py --write"
Step "sheet"        "& $sys demo\spotcheck.py sheet --a p4_stock --b p4_tuned"
New-Item "$V\chain4.done" -ItemType File -Force | Out-Null
Log "chain4 finished"
