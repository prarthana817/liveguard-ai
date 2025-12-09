param(
    [string]$DlibWheelPath = "$PSScriptRoot\..\vendor\dlib-19.24.2-cp311-cp311-win_amd64.whl",
    [string]$FaceRecWheelPath = "$PSScriptRoot\..\vendor\face_recognition-1.3.0-cp311-cp311-win_amd64.whl"
)

function Write-Heading {
    param([string]$Text)
    Write-Host ""
    Write-Host "==== $Text ====" -ForegroundColor Cyan
}

if (-not (Test-Path ".\venv\Scripts\python.exe")) {
    Write-Error "Python virtual environment not found at .\venv. Create it with:  python -m venv venv"
    exit 1
}

Write-Heading "Activating virtual environment"
. ".\venv\Scripts\Activate.ps1"

Write-Heading "Upgrading pip"
python -m pip install --upgrade pip

if (-not (Test-Path $DlibWheelPath)) {
    Write-Heading "dlib wheel missing"
    Write-Host "Expected wheel at: $DlibWheelPath" -ForegroundColor Yellow
    Write-Host "Download the CP311 Win64 dlib wheel (e.g. dlib_bin-19.24.2-cp311-cp311-win_amd64.whl) and place it at that path." -ForegroundColor Yellow
    Write-Host "Then rerun this script." -ForegroundColor Yellow
    exit 1
}

Write-Heading "Installing dlib from local wheel"
pip install "$DlibWheelPath"

$faceRecInstalledViaWheel = $false
if (Test-Path $FaceRecWheelPath) {
    Write-Heading "Installing face_recognition from local wheel"
    pip install "$FaceRecWheelPath"
    $faceRecInstalledViaWheel = $true
} else {
    Write-Heading "face_recognition wheel optional"
    Write-Host "Wheel not found at: $FaceRecWheelPath" -ForegroundColor Yellow
    Write-Host "Will install face_recognition from PyPI (requires build tools if dlib wheel is missing)." -ForegroundColor Yellow
}

Write-Heading "Installing project requirements"
if ($faceRecInstalledViaWheel) {
    pip install --no-deps -r "$PSScriptRoot\..\requirements.txt"
} else {
    pip install -r "$PSScriptRoot\..\requirements.txt"
}

Write-Heading "Done"
Write-Host "All dependencies installed. Launch the app with:  python app.py" -ForegroundColor Green

