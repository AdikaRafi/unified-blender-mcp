param(
    [ValidateSet("cloudflare", "ngrok", "local")]
    [string]$Provider = "cloudflare",
    [int]$Port = 9878,
    [int]$BlenderPort = 9876,
    [switch]$SecretPath,
    [string]$Record = ""
)

$ErrorActionPreference = "Stop"
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path

if ($Provider -eq "cloudflare" -and -not (Get-Command cloudflared -ErrorAction SilentlyContinue)) {
    Write-Host "cloudflared belum terpasang. Install: winget install --id Cloudflare.cloudflared -e" -ForegroundColor Yellow
    exit 1
}
if ($Provider -eq "ngrok" -and -not (Get-Command ngrok -ErrorAction SilentlyContinue)) {
    Write-Host "ngrok belum terpasang. Install: winget install --id Ngrok.Ngrok -e" -ForegroundColor Yellow
    exit 1
}

$mcpArgs = @(
    "run",
    "--with", '"mcp>=1.26.0,<2"',
    "unified_mcp.py",
    "--transport", "http",
    "--port", "$Port",
    "--blender-port", "$BlenderPort"
)
if ($SecretPath) { $mcpArgs += "--secret-path" }
if ($Record) { $mcpArgs += @("--record", "`"$Record`"") }

if ($Provider -eq "local") {
    Push-Location $dir
    try {
        & uv run --with "mcp>=1.26.0,<2" unified_mcp.py --transport http --port "$Port" --blender-port "$BlenderPort" $(if ($SecretPath) { "--secret-path" }) $(if ($Record) { "--record"; $Record })
        exit $LASTEXITCODE
    } finally {
        Pop-Location
    }
}

Write-Host "Menjalankan Unified Blender MCP di 127.0.0.1:$Port -> Blender 127.0.0.1:$BlenderPort ..." -ForegroundColor Green
$proc = Start-Process -FilePath "uv" -ArgumentList $mcpArgs -WorkingDirectory $dir -NoNewWindow -PassThru

try {
    Start-Sleep -Seconds 3
    if ($proc.HasExited) {
        Write-Host "ERROR: unified_mcp.py gagal start (exit code $($proc.ExitCode)). Cek output di atas." -ForegroundColor Red
        exit 1
    }
    if ($Provider -eq "cloudflare") {
        Write-Host "Cloudflare Quick Tunnel aktif -> paste https://<domain>.trycloudflare.com/mcp ke Gemini/ChatGPT/n8n" -ForegroundColor Cyan
        cloudflared tunnel --url "http://127.0.0.1:$Port"
    } else {
        Write-Host "ngrok Tunnel aktif -> paste https://<domain>.ngrok-free.app/mcp ke Gemini/ChatGPT/n8n" -ForegroundColor Cyan
        ngrok http $Port
    }
} finally {
    if ($proc -and -not $proc.HasExited) {
        Stop-Process -Id $proc.Id -Force
    }
}
