# Low Poly AI Video Editor

Local-first workspace for generating low-poly animated videos from prompts.

## Current implementation

- React 19, TypeScript, Vite, Three.js, and Zustand frontend
- FastAPI and SQLite backend
- Local project creation and persistence
- Limited local director mode that creates validated scene plans without external AI services
- Optional local Ollama endpoint; no hosted AI service is required
- Persistent characters and automatic local voice assignment
- Windows pyttsx3/SAPI TTS with cached WAV dialogue generation
- SRT and ASS caption generation
- Secure VoicePack ZIP export/import with manifest validation and traversal protection
- Procedural low-poly PNG scene frames and FFmpeg 1280x720 MP4 assembly
- Procedural animated low-poly 3D preview
- Phase 7 plan-driven Three.js/FFmpeg production: topic-to-script, varied environments, reusable rigs, camera directions, TTS dialogue, captions, procedural music, and vertical MP4 export

## Run

Backend:

```powershell
& '.\.venv312\Scripts\python.exe' -m uvicorn backend.api.main:app --reload --port 8000
```

Frontend:

```powershell
npm run dev --prefix frontend
```

Open `http://localhost:5173`.

## Test

```powershell
& '.\.venv312\Scripts\python.exe' -m pytest tests -q
npm run build --prefix frontend
```

## Development state

The core pipeline foundation is implemented locally. Optional Ollama and TTS integrations remain explicit and do not require hosted APIs.
