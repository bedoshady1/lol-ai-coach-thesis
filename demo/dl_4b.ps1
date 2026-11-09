$ErrorActionPreference='Continue'
Set-Location C:\Users\Bedon\Desktop\bachproj
for ($i=1; $i -le 200; $i++) {
  curl.exe -L -C - --connect-timeout 30 --speed-time 30 --speed-limit 20000 -o "dataset\train\v1\qwen3-4b-bnb4\model.safetensors" "https://huggingface.co/unsloth/Qwen3-4B-unsloth-bnb-4bit/resolve/main/model.safetensors" 2>> dataset\train\v1\curl4b.err
  if ((Get-Item "dataset\train\v1\qwen3-4b-bnb4\model.safetensors").Length -eq 3551775523) { "DONE" | Out-File dataset\train\v1\curl4b.done; break }
  Start-Sleep 5
}
