# Fetch the 16-bit Qwen3-4B (unsloth/Qwen3-4B) with resumable curl: needed to merge the QLoRA adapter (Unsloth refuses to merge into the nf4 copy).
# Writes dataset\train\v1\curl4b16.done when every file has its expected size. Sizes from the Hugging Face API (2026-11-09).
$ErrorActionPreference = 'Continue'
Set-Location C:\Users\Bedon\Desktop\bachproj
$D = "dataset\train\v1\qwen3-4b-16bit"
New-Item $D -ItemType Directory -Force | Out-Null
$files = [ordered]@{
  "config.json" = 752; "generation_config.json" = 237; "tokenizer_config.json" = 10534; "tokenizer.json" = 11422654
  "vocab.json" = 2776833; "merges.txt" = 1671853; "special_tokens_map.json" = 614; "added_tokens.json" = 707
  "model.safetensors.index.json" = 32819
  "model-00002-of-00002.safetensors" = 3077766632; "model-00001-of-00002.safetensors" = 4967215360
}
for ($i = 1; $i -le 300; $i++) {
  $missing = 0
  foreach ($n in $files.Keys) {
    $p = "$D\$n"
    if ((Test-Path $p) -and (Get-Item $p).Length -eq $files[$n]) { continue }
    $missing++
    curl.exe -L -C - --connect-timeout 30 --speed-time 30 --speed-limit 20000 -o $p "https://huggingface.co/unsloth/Qwen3-4B/resolve/main/$n" 2>> dataset\train\v1\curl4b16.err
  }
  if ($missing -eq 0) { "DONE" | Out-File dataset\train\v1\curl4b16.done; break }
  Start-Sleep 5
}
