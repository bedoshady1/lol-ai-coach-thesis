# Overnight chain for Plan 4 Task 4: measure (downloads base weights, retried) -> smoke -> full run. Training only; merge/GGUF/eval are done later.
# Started as a Windows scheduled task so it survives the Claude session ending. Logs: dataset\train\v1\chain.log (+ one log per step).
# The full run starts only if the smoke run finished and its peak VRAM is below the limit below; otherwise the chain stops and says why.
$ErrorActionPreference = "Continue"
Set-Location C:\Users\Bedon\Desktop\bachproj
$py = "C:\Users\Bedon\venvs\coach-train\Scripts\python.exe"
$V = "dataset\train\v1"
$env:PYTHONIOENCODING = "utf-8"; $env:PYTHONUTF8 = "1"; $env:HF_HUB_DISABLE_XET = "1"; $env:HF_HUB_DOWNLOAD_TIMEOUT = "120"   # the xet path lost its partial files on every timeout; plain HTTP resumes
$VRAM_LIMIT_MB = 7600
# Qwen3-8B (unsloth 4-bit, 7.1 GB on disk) does NOT fit: Unsloth refused to load it with 6.88 GB of GPU memory free (2026-11-09). Fallback (a) of the plan: Qwen3-4B.
# The Hugging Face client stalled twice on this network, so the 4B files are fetched with curl (demo\dl_4b.ps1) into a local folder and used offline.
$BASE = "dataset\train\v1\qwen3-4b-bnb4"
$env:HF_HUB_OFFLINE = "1"

function Log($m) { "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') $m" | Tee-Object -FilePath "$V\chain.log" -Append }

# keep Windows awake while this process lives
Add-Type -Namespace Win -Name Power -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
[void][Win.Power]::SetThreadExecutionState([uint32]2147483649)   # ES_CONTINUOUS | ES_SYSTEM_REQUIRED

Log "chain started"
ollama stop qwen3:8b 2>&1 | Out-Null
while (-not (Test-Path "$V\curl4b.done")) { Start-Sleep 30 }   # wait for the curl download of the 4B weights
Log "4B weights present: $((Get-Item "$BASE\model.safetensors").Length) bytes"

# 1. measure (retry: the weight download resumes after a network drop)
$ok = $false
for ($i = 1; $i -le 6 -and -not $ok; $i++) {
    Log "measure attempt $i"
    & $py demo\train_qlora.py --out "$V\measure" --measure --base $BASE *> "$V\measure.log"
    if ($LASTEXITCODE -eq 0 -and (Test-Path "$V\measure\lengths.json")) { $ok = $true } else { Log "measure attempt $i failed (exit $LASTEXITCODE)"; Start-Sleep 30 }
}
if (-not $ok) { Log "STOP: measure never succeeded, see $V\measure.log"; exit 1 }
Log ("measure done: " + (Get-Content "$V\measure\lengths.json" -Raw).Replace("`n", " ").Replace("`r", ""))

# 2. smoke (20 steps on the 50 longest examples)
Remove-Item "$V\smoke" -Recurse -Force -ErrorAction SilentlyContinue
& $py demo\train_qlora.py --out "$V\smoke" --smoke --base $BASE *> "$V\smoke.log"
if ($LASTEXITCODE -ne 0 -or -not (Test-Path "$V\smoke\summary.json")) { Log "STOP: smoke run failed (exit $LASTEXITCODE), see $V\smoke.log"; exit 2 }
$s = Get-Content "$V\smoke\summary.json" -Raw | ConvertFrom-Json
Log "smoke done: vram_peak_mb=$($s.vram_peak_mb) seconds_per_step=$($s.seconds_per_step) planned_full_steps=$($s.planned_full_steps) final_loss=$($s.final_loss)"
if ($s.vram_peak_mb -ge $VRAM_LIMIT_MB) { Log "STOP: smoke peak VRAM $($s.vram_peak_mb) MB is at or above $VRAM_LIMIT_MB MB, no margin; the full run is not started"; exit 3 }

# 3. full run
Log ("full run starting; estimate (upper bound) = {0:N1} h" -f ($s.planned_full_steps * $s.seconds_per_step / 3600))
& $py demo\train_qlora.py --out "$V\run1" --base $BASE *> "$V\run1.log"
if ($LASTEXITCODE -ne 0 -or -not (Test-Path "$V\run1\summary.json")) { Log "STOP: full run failed (exit $LASTEXITCODE), see $V\run1.log"; exit 4 }
$f = Get-Content "$V\run1\summary.json" -Raw | ConvertFrom-Json
Log "full run done: steps=$($f.steps) seconds=$($f.seconds) vram_peak_mb=$($f.vram_peak_mb) final_loss=$($f.final_loss)"
New-Item "$V\chain.done" -ItemType File -Force | Out-Null
Log "chain finished"
