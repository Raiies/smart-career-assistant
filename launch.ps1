# Started by SmartCareerAssistant.exe. First run downloads Python and the packages into .runtime
$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"
Set-Location -LiteralPath $PSScriptRoot
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$runtime = Join-Path $PSScriptRoot ".runtime"
$uv = Join-Path $runtime "uv.exe"
$python = Join-Path $runtime "venv\Scripts\python.exe"
$ready = Join-Path $runtime "ready"
$env:UV_PYTHON_INSTALL_DIR = Join-Path $runtime "python"
$env:UV_CACHE_DIR = Join-Path $runtime "cache"
$env:HF_HOME = Join-Path $runtime "models"
$env:SCA_API = "http://127.0.0.1:8765"

if (-not (Test-Path -LiteralPath $ready)) {
    Write-Host "First-time setup. This needs internet and can take several minutes."
    New-Item -ItemType Directory -Force $runtime | Out-Null
    $zip = Join-Path $runtime "uv.zip"
    Invoke-WebRequest "https://github.com/astral-sh/uv/releases/latest/download/uv-x86_64-pc-windows-msvc.zip" -OutFile $zip -UseBasicParsing
    Expand-Archive -LiteralPath $zip -DestinationPath $runtime -Force
    & $uv venv --clear --python 3.12 (Join-Path $runtime "venv")
    if ($LASTEXITCODE -ne 0) { throw "Could not set up Python." }
    & $uv pip install --python $python -r requirements.txt
    if ($LASTEXITCODE -ne 0) { throw "Could not install the packages." }
    New-Item -ItemType File $ready | Out-Null
}

$api = $null; $ui = $null
try {
    Write-Host "Starting the app..."
    $api = Start-Process $python -ArgumentList "-m uvicorn app.api:app --port 8765" -NoNewWindow -PassThru
    $ui = Start-Process $python -ArgumentList "-m streamlit run frontend\streamlit_app.py --server.port 8766 --server.address 127.0.0.1 --server.headless true --browser.gatherUsageStats false" -NoNewWindow -PassThru
    $up = $false
    foreach ($i in 1..120) {
        if ($api.HasExited -or $ui.HasExited) { throw "The app failed to start." }
        try {
            Invoke-WebRequest "http://127.0.0.1:8765/health" -UseBasicParsing | Out-Null
            Invoke-WebRequest "http://127.0.0.1:8766" -UseBasicParsing | Out-Null
            $up = $true; break
        } catch { Start-Sleep -Seconds 1 }
    }
    if (-not $up) { throw "The app did not respond in time." }
    Start-Process "http://127.0.0.1:8766"
    Write-Host "`nThe app is open in your browser: http://127.0.0.1:8766"
    Write-Host "Keep this window open. Close it to stop the app.`n"
    Wait-Process -Id $ui.Id
} finally {
    foreach ($p in $api, $ui) { if ($p -and -not $p.HasExited) { Stop-Process -Id $p.Id -Force } }
}
