# Optional Windows executable recipe

Use `RUN.bat` as the supported portable launcher. To build a real Windows executable, build **on Windows**:

1. Open PowerShell here with Python 3.9+ installed.
2. Create and activate: `py -3 -m venv .buildenv; .\.buildenv\Scripts\Activate.ps1`.
3. Install: `python -m pip install pyinstaller -r requirements.txt`.
4. Build: `pyinstaller --noconfirm --onefile --add-data "templates;templates" --add-data "static;static" --add-data "data;data" --add-data "samples;samples" run.py`.
5. Test `dist\run.exe` from a clean Windows computer before sharing it.
