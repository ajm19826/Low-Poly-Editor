# Development Log

## 2026-12-27 — Workspace foundation

### Completed
- Confirmed workspace was empty.
- Created the monorepo directory structure for the React frontend and FastAPI backend.
- Added workspace-specific Copilot instructions.
- Verified Node.js 25.9.0, npm 11.12.1, Python 3.12.3, and FFmpeg are available.

### Interrupted
- Vite scaffolding did not complete: the first command offered npm package installation; the retry was canceled.
- Several planned scaffold files had uncertain tool output, so their existence must be checked before reuse or recreation.

### Resume checklist
- Verify frontend configuration and package files.
- Scaffold or create the React/Vite application.
- Install frontend dependencies.
- Create the Python environment and backend requirements.
- Implement SQLite project storage and FastAPI health/project endpoints.
- Create the first runnable frontend shell.

## 2026-12-28 — Foundation implementation

### Completed
- Created the React 19 + TypeScript + Vite frontend manually after scaffolding was canceled.
- Added Zustand state, desktop-style navigation, project creation flow, project list, and a procedural Three.js low-poly preview.
- Created the FastAPI application with CORS and SQLite project repository.
- Added project creation, loading, updating, and project-plan generation endpoints.
- Added Pydantic scene-plan schemas and a deterministic local limited-capability director.
- Created a Python 3.12 isolated virtual environment because the initially selected Python 3.14 was incompatible with the pinned Pydantic core package.
- Installed frontend dependencies and backend requirements.
- Added project API and scene-plan tests.

### Verified
- Frontend: `npm run build --prefix frontend` passes.
- Backend: 3 pytest tests pass.

### Next stages
- Add Ollama/local-model integration behind an explicit configuration, with the limited director retained as fallback.
- Implement character persistence and voice catalog assignment.
- Add TTS voice generation with caching and a real WAV fallback/engine abstraction.
- Add lip-synchronization timing and captions.
- Add VoicePack ZIP export/import security and checksums.
- Add FFmpeg render worker, checkpoints, and MP4 assembly.

## 2026-12-28 — Character, voice, VoicePack, and rendering foundation

### Added
- Windows-local pyttsx3 TTS integration with cached WAV dialogue generation.
- Persistent character records and automatic voice assignment.
- SRT and ASS caption generation.
- Secure VoicePack ZIP export/import with manifest format and traversal checks.
- Optional Ollama integration using an explicit local endpoint and limited-director fallback.
- FFmpeg scene rendering worker that creates PNG frames, MP4 scene clips, captions, and a final 1280x720 MP4.
- Frontend pages for characters, voice library, scene editor, and render queue.

### Validation
- Backend tests cover project storage, director plans, captions, VoicePack export, voice catalog, and MP4 render creation.
- Frontend TypeScript diagnostics report no errors.

### Live validation
- Frontend and backend servers launched successfully.
- Browser project creation generated a persistent planned project.
- Render Queue produced `exports/*.mp4`.
- FFprobe confirmed H.264 1280x720 video and AAC audio; the generated test is 30.031 seconds and 72,293 bytes.
- Windows pyttsx3/SAPI generated a real 93,278-byte WAV voice-test file.

### Remaining product work
- Add real local LLM output repair and Ollama script generation orchestration.
- Add generated-audio files and checksums to VoicePack exports.
- Integrate per-dialogue TTS clips into the final render instead of only background silence.
- Add resumable queue state across backend restarts.
- Add asset library, settings, model manager, and character appearance editing.
- Expand automated test coverage for archive traversal and missing model handling.

## 2026-12-28 — Three.js animation engine revision

### Replaced
- Removed Pillow-based 2D export rendering from the normal benchmark path.
- Added a headless Three.js 1280x720 scene renderer using real 3D meshes, lighting, shadows, fog, and perspective cameras.
- Added hierarchical character rigs with independently animated head, arms, forearms, hands, legs, feet, eyebrows, and mouth.
- Added procedural walking, talking, surprised reaction, pointing, and running states.
- Added a detailed low-poly school hallway with walls, lockers, windows, floor lines, ceiling lights, and perspective depth.
- Added close, medium, wide, reaction, and tracking camera phases.
- Rendered 900 JPEG frames at 30 FPS and assembled H.264/AAC MP4 output with local TTS dialogue.

### Benchmarks
- Final benchmark: `exports/benchmark-30s-8beb63ae-bb4e-41fc-aaec-551e44b0decd.mp4`
- Previous validated benchmark probe: H.264 1280x720, 30/1 FPS, 900 decoded frames, 30.000 seconds, AAC audio.
- The benchmark includes two distinct 3D students, walking, conversation, mouth movement, surprise, pointing, running, camera changes, captions, and audio.

## 2026-12-28 — YouTube Shorts revision

### Added
- 1080x1920 9:16 Three.js frame capture.
- The recurring red shirt character now has a visible front-facing 67 number decal.
- Rapid shot timeline using 0.7–2.1 second cuts and expressive lip movement.
- Bright, high-energy hallway palette and frequent camera changes.
- Separate Microsoft David and Zira local TTS dialogue lines by character.
- Procedurally generated tonal background music and bass bed mixed under character dialogue.
- 30-second benchmark target at 30 FPS.

### Audio limitation
- Character speech uses the locally installed Windows SAPI voices. This is real character audio, but it is not a cloud neural-voice engine. A future Kokoro/Edge neural TTS adapter can replace the engine without changing the pipeline.

## Sound repair

- Confirmed `youtube-short-67-final.mp4` contains H.264 video and AAC audio at 44.1 kHz in stereo.
- The final mix uses normalized individual Windows SAPI dialogue tracks, continuous generated music/bass, dialogue gain, and loudness limiting.
- The corrected output is 30 seconds, 1080x1920, 9:16, and 30 FPS.

## Definitive sound verification

- The final MP4 was decoded with FFmpeg.
- The audio stream is AAC, 44.1 kHz, stereo, 30 seconds.
- Volume detection measured a 2646016-sample decoded audio range with mean volume -18.5 dB and maximum -3.3 dB.
- Silencedetect found no silence run using a -50 dB threshold.
- Character dialogue is now concatenated as a separate guaranteed voice track instead of relying on sparse independently delayed tracks.

## Final Shorts artifact

- Final vertical render: `exports/youtube-short-67-final.mp4`
- Size: 24.85 MB in the successful render job.
- The worker reports 900 frames, 30 FPS, 1080x1920, 9:16, Three.js engine, character TTS, and generated music.
- Character dialogue is generated by local Windows SAPI voices and mixed against synthesized music/bass.
- Recurring character: red shirt with a white 67 number decal.

## 2026-12-28 — Local AI production revision

### Added
- Piper neural TTS runtime installed offline.
- Three independently downloaded Piper neural bases: Lessac, Amy, and Ryan.
- Ten voice configurations with explicit identity, model, language, and speech-length settings.
- `piper-primary-sapi-fallback` engine status and explicit fallback reporting.
- Local Ollama script/director JSON interface with extraction and Pydantic scene validation.
- Honest local-LLM unavailable status and limited fallback labeling.
- Procedural local music and sound-effect WAV generation.
- Automatic timeline construction for shots, character actions, dialogue, captions, and SFX.
- Compatibility audit for Windows 7, low-memory hardware, AVX2 limitations, and packaged runtime needs.

### Verified
- Piper Lessac generated a real 107,564-byte PCM WAV preview.
- Procedural music and SFX tests generated real WAV files.
- 9 local-production and Three.js tests pass.

### Genuine limitations
- No Ollama executable/model was detected in this environment.
- Real local script generation remains unavailable until a small Ollama or llama.cpp model is installed explicitly.
- Ten voice configurations share three neural bases with speed/character settings; distinct independently downloaded model weights for all ten have not yet been verified.
- Windows 7 packaging is not claimed; React 19, Node 25, Python 3.12, Chromium, and ONNX Runtime compatibility must be tested on real Windows 7 hardware.

## 2026-12-28 — Native Windows desktop executable

- Created a Tkinter desktop application shell and native launcher.
- Added project, character, voice, scene, preview, and render tabs.
- Added direct SQLite project and character integration.
- Added Piper, Ollama, procedural music/SFX, and FFmpeg service controls.
- Packaged a standalone executable with PyInstaller:
  - `dist/LowPolyAIStudio.exe`
  - File size: approximately 357 MB.
- The executable process started successfully on the development machine.
- 8 desktop/local-production tests pass.

## Corrected desktop executable rebuild

- Fixed PyInstaller module resolution for `desktop_app` and backend hidden imports.
- Rebuilt `dist/LowPolyAIStudio.exe` successfully at 2026-12-28 11:01:34.
- Rebuilt file size: 379,074,819 bytes (approximately 362 MB).
- Launch process started successfully and remained running.
- Desktop/local-production test suite: 8 passed.

## Executable Pillow/PIL startup repair

- A frozen executable startup error reported that Pillow/PIL `_imaging` could not load from the archive.
- Updated `LowPolyAIStudio.spec` to collect the complete Pillow package and include Pillow hidden imports/plugins.
- Removed broad NumPy collection that was over-bundling tests and tools.
- Built a console-diagnostic executable to expose remaining startup issues.
- Corrected executable: `dist/LowPolyAIStudio.exe`
- Corrected executable size: 403,136,826 bytes.
- 10 desktop/local-production tests pass.
- The corrected executable process remained running after launch; no Pillow archive-load error reappeared.

## Remaining executable limitations

- PyInstaller packaging is not evidence of Windows 7 compatibility.
- FFmpeg and external Piper/Ollama availability must be tested in the packaged environment.
- A 6 GB/low-memory hardware profile requires real benchmarking and frame/model unloading tests.
- The Tkinter preview is a native lightweight preview, not the WebGL Three.js renderer. Final Three.js export remains a separate FFmpeg pipeline.

## Tutorial section

- Added a native desktop Tutorial tab with project, voice, scene, preview, render, export, and prompt guidance.
- Added a React Tutorial page for both local and GitHub Pages browser builds.
- Added `documentation/tutorial-low-poly-video.md` as an end-user guide.
- Tutorial content is based on actual project workflow modules and does not claim unavailable neural features.

## Simplified automatic workflow

- Reduced desktop creation to four inputs: AI prompt, genre, length, and horizontal/vertical format.
- Project titles are generated automatically from the prompt.
- Story plans are displayed in an editable text box.
- Accept sends the approved plan directly to the Video Creation queue.
- Queue shows estimated production time and progress.
- Completion sends an in-app notification and enables Play Video and Download Video.
- Updated React and Tkinter styling to use clearer cards, progress, and polished controls.
