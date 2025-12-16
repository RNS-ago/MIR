Set-Location $PSScriptRoot

$VENV_FOLDER = ".\.venv"
if (-not (Test-Path $VENV_FOLDER)) {
    Write-Host "Virtual environment not found. Creating..."
    python -m venv $VENV_FOLDER
    Write-Host "Virtual environment created. Activating..."
    .\.venv\Scripts\Activate.ps1
    Write-Host "Virtual environment activated. Installing requirements..."
    python -m pip install -r .\requirements.txt
    Write-Host "Requirements installed."
}

Start-Process -FilePath ".\.venv\Scripts\python.exe" -ArgumentList "src/src/recipeManager.py" -WindowStyle Hidden