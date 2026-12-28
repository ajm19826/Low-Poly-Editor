# -*- mode: python ; coding: utf-8 -*-

from PyInstaller.utils.hooks import collect_all

binaries = []
datas = [('models', 'models'), ('assets', 'assets')]
hiddenimports = [
    'desktop_app',
    'PIL', 'PIL.Image', 'PIL.ImageDraw', 'PIL.ImageFont',
    'pydantic', 'pydantic_core', 'pyttsx3', 'comtypes', 'comtypes.client',
    'numpy', 'onnxruntime', 'piper_tts',
    'backend.projects.repository', 'backend.characters.service', 'backend.voices.service',
    'backend.voices.tts', 'backend.rendering.worker', 'backend.ai.production_director', 'backend.audio.music',
]

pil_collected = collect_all('PIL')
datas += pil_collected[0]
binaries += pil_collected[1]
hiddenimports += pil_collected[2]

_a = Analysis(
    ['scripts/run_desktop.py'],
    pathex=['D:/Coding Projects/Low Poly Editor'],
    binaries=binaries,
    datas=datas,
    hiddenimports=list(dict.fromkeys(hiddenimports)),
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(_a.pure)

exe = EXE(
    pyz,
    _a.scripts,
    _a.binaries,
    _a.datas,
    [],
    name='LowPolyAIStudio',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
