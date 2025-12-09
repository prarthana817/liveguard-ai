## Smart Alert System Setup

These steps get the project running on Windows with Python 3.11 (matching the repo’s venv).

### 1. Install prerequisites (one time)
- Install [Python 3.11](https://www.python.org/downloads/) with “Add to PATH” enabled.
- Install the official [CMake](https://cmake.org/download/) **and** the MSVC Build Tools (Visual Studio Build Tools → C++ workload).  
  You only need these if you _don’t_ use the prebuilt wheels described below.

### 2. Prepare the project
```powershell
cd "C:\Users\Ritam\Desktop\smart alert system"
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Download prebuilt wheels (recommended)
Download the following CP311/Win64 wheels from the [Christoph Gohlke repository](https://www.lfd.uci.edu/~gohlke/pythonlibs/):
- `dlib-19.24.2-cp311-cp311-win_amd64.whl`
- `face_recognition-1.3.0-cp311-cp311-win_amd64.whl` (optional but avoids building from source)

Place the wheels in `vendor/` inside the project (create the folder if needed). Make sure the filenames use **regular ASCII hyphens (`-`)**; rename them if your browser saved Unicode en-dashes.

### 4. Run the installer script
```powershell
pwsh .\scripts\setup_env.ps1
```
The script will:
1. Activate the virtual environment.
2. Upgrade pip.
3. Install `dlib` from your local wheel (required).
4. Install `face_recognition` from the local wheel when available; otherwise it falls back to PyPI and will require CMake/MSVC.
5. Install the remaining dependencies from `requirements.txt`.

### 5. Launch the app
```powershell
python app.py
```
Navigate to `http://localhost:5000` to use the interface.

### Troubleshooting
- If the script says the wheel is missing, confirm the path it prints and that the filename contains only ASCII hyphens.
- After installation, verify with `pip show dlib` and `pip show face-recognition` to ensure both are detected by pip.
- To rebuild the environment from scratch, delete the `venv/` directory and rerun the steps above.

That’s it—you now only need to download the wheels (and optionally CMake) and run a single script to get started.***

