# Stop on any error
$ErrorActionPreference = 'Stop'

# Step 1: Read version string from a text file
$env:VERSION = Get-Content -Path "overstim\version.txt" -Raw
Write-Host "Version read from file: $env:VERSION"

# Step 2: Run PyInstaller
Write-Host "Running PyInstaller..."
& ".venv\Scripts\pyinstaller.exe" `
    --add-data="assets:assets" `
    --contents-directory="." `
    --icon="assets\icon.ico" `
    --noconfirm `
    OverStim.pyw

# Step 3: Run Inno Setup
Write-Host "Running Inno Setup..."
& "iscc" "setup.iss"
