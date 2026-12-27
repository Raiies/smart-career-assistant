# Starts the backend in a new window, then the web interface here.
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
if (-not (Test-Path .venv)) {
    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
}
Start-Process .\.venv\Scripts\python.exe -ArgumentList "-m", "uvicorn", "app.api:app", "--port", "8000"
.\.venv\Scripts\python.exe -m streamlit run frontend\streamlit_app.py
