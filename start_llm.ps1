param(
    [ValidateRange(512, 32768)][int]$ContextSize = 8192,
    [ValidateRange(0, 999)][int]$GpuLayers = 99,
    [switch]$Verify
)
$ErrorActionPreference = 'Stop'
$server = Join-Path $PSScriptRoot '.local/llama/llama-server.exe'
$model = Join-Path $PSScriptRoot '.local/models/Qwen4-35B-A3B-UD-Q4_K_XL-00001-of-00002.gguf'
$second = $model.Replace('00001-of-00002', '00002-of-00002')

function Test-ModelPart([string]$Path, [long]$Size, [string]$Hash) {
    if (!(Test-Path -LiteralPath $Path) -or (Get-Item -LiteralPath $Path).Length -ne $Size) {
        throw "Missing or incomplete model part: $Path"
    }
    if ($Verify -and (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash -ne $Hash) {
        throw "SHA-256 mismatch: $Path"
    }
}

Test-ModelPart $model 24719106144 'df7f699db92f4950ec820c89925eb40d912ea6a4c3f0388610b37ffe8a9421e6'
Test-ModelPart $second 11520258240 '419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4'
if (!(Test-Path -LiteralPath $server)) {
    throw "Missing llama.cpp server: $server"
}

# Keep the large expert tensors in RAM on GPUs with limited VRAM.
& $server -m $model --alias qwen4-test --host 127.0.0.1 --port 8000 `
    --ctx-size $ContextSize --parallel 1 --gpu-layers $GpuLayers --cpu-moe --reasoning off
if ($LASTEXITCODE) { throw "llama-server exited with code $LASTEXITCODE" }
