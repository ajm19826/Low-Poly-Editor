# PyInstaller specification for the native Windows desktop application.
# This is not a web build: all FFmpeg/Piper paths must be explicitly bundled or installed locally.
from PyInstaller.building.build_main import Analysis, PYZ, EXE, COLLECT

block_cipher = None

analysis = Analysis(
    ['scripts/run_desktop.py'],
    pathex=['.'],
    binaries=[],
    datas=[('models', 'models'), ('assets', 'assets')],
    hiddenimports=['backend.projects.repository', 'backend.characters.service', 'backend.voices.service', 'backend.voices.tts', 'backend.rendering.worker'],
    hookspath=[],
    runtime_hooks=[],
    excludes=['fastapi', 'uvicorn', 'starlette'],
    noarchive=False,
)
pyz = PYZ(analysis.pure, analysis.zipped_data, cipher=block_cipher)
exe = EXE(pyz, analysis.scripts, [], name='LowPolyAIStudio', console=False, icon=None)
