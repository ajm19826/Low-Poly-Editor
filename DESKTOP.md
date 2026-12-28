# Low Poly AI Studio — Windows Desktop

## Executable

`dist/LowPolyAIStudio.exe`

## Launch

Double-click the executable. No Python or Node.js installation is required for the packaged release.

## Included desktop features

- Projects with SQLite storage
- New-video prompt entry
- Limited local AI plan generation with Ollama attempt and explicit fallback status
- Character and scene views
- Ten voice configurations
- Piper neural voice preview generation
- Procedural preview
- Local MP4 render queue
- FFmpeg-based export

## External runtime requirements

- Piper neural models are bundled under `models/tts` if installed in the source workspace.
- FFmpeg must be available on the packaged machine or bundled separately.
- Ollama is optional and must be installed separately.
- The executable is built for the development machine's Windows architecture and runtime. Windows 7/6 GB RAM compatibility is not claimed until real-hardware testing.

## Build from source

Install Git LFS before cloning. In the cloned workspace, run `git lfs install` and `git lfs pull` before building so the Piper ONNX model files are available to PyInstaller.
