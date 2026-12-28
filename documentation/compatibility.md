# Runtime Compatibility Audit

## Development runtime
- The current development environment uses Node.js 25, Vite 7, Python 3.12, React 19, Chromium, and modern FFmpeg.
- These components are not supported by Windows 7 and must not be presented as the packaged release runtime.

## Minimum hardware target
- 1st/2nd-generation Intel CPU, 6 GB DDR3 RAM, integrated graphics.
- The implementation is CPU-only; no CUDA, DirectML, AVX2, or NPU dependency is used by the Piper, procedural music, or FFmpeg paths.
- Piper ONNX Runtime may still require a compatible CPU instruction set. The installer must detect unsupported hardware before loading a model.
- Windows 7 support for modern Chromium, Node.js, Python, and ONNX Runtime is unverified and cannot be claimed in this repository.

## Offline behavior
- Ollama is optional and local-only.
- Missing Ollama models return an honest `fallback_required` or `honest_limited_fallback` status.
- Piper models remain local under `models/tts`.
- Voice model downloads are explicit operations and are not performed silently.
- Windows SAPI is retained only as an explicitly identified fallback, not as the neural voice engine.

## Required packaged release work
- Replace development runtimes with a supported Windows 7-compatible web runtime or native UI.
- Bundled Python/FFmpeg/ONNX Runtime components must be tested on Windows 7 SP1 64-bit.
- Use a CPU-only ONNX build and verify AVX/SSE compatibility.
- Provide low-memory frame rendering and model unloading.
- Do not claim Windows 7 support until clean-start, render, and model-loading tests pass on real hardware.
