# LOWPOLY AI development log

## Cycle 28589ca2-dbb5-41db-86cd-b936eff80248

Objective: Generate and inspect two complete 36-39 second productions with actual TTS, 3D animation, captions, music, and MP4 exports.

### Video 1

- Topic: "Why a familiar shortcut can feel completely new"
- Duration: 36 seconds
- Resolution: 1080 x 1920
- FPS: 30
- Frames: 1080
- Video: H.264
- Audio: AAC, stereo, 44.1 kHz
- Export: [lowpoly-ai-cycle-28589ca2-dbb5-41db-86cd-b936eff80248-1.mp4](</D:/Coding Projects/Low Poly Editor/exports/lowpoly-ai-cycle-28589ca2-dbb5-41db-86cd-b936eff80248-1.mp4>)
- Cameras: over-the-shoulder, high-angle, medium
- Environments: park, restaurant, school classroom

### Video 2

- Topic: "What if a quiet city began to rearrange its lost objects"
- Duration: 39 seconds
- Resolution: 1080 x 1920
- FPS: 30
- Frames: 1170
- Video: H.264
- Audio: AAC, stereo, 44.1 kHz
- Export: [lowpoly-ai-cycle-28589ca2-dbb5-41db-86cd-b936eff80248-2.mp4](</D:/Coding Projects/Low Poly Editor/exports/lowpoly-ai-cycle-28589ca2-dbb5-41db-86cd-b936eff80248-2.mp4>)
- Cameras: medium, close-up, over-the-shoulder
- Environments: school classroom, residential neighborhood, city street

Both exports passed FFprobe H.264, 1080x1920, 30 FPS, frame-count, duration, and stereo-AAC checks. Multi-timestamp JPEG frame samples were extracted from both files.

## LOWPOLY AI implementation

Implemented:

- Modular script, storyboard, character, animation, camera, audio, editing, and quality-control architecture
- Persistent production and test-cycle history
- Persisted 14-topic weekly batch plans
- Sequential resumable batch worker
- Pause, resume, cancel, retry-failed, status, and reviewable publishing-schedule endpoints
- Actual Jaccard-style script/storyboard similarity checks
- Real plan and FFprobe quality checks
- CPU-oriented count-based script checkpoint training on three repository-owned examples
- Hardware profile and local disk benchmark
- YouTube OAuth credential storage, authorization URL, code exchange, and honest authorization status

Not yet externally verified:

- YouTube API upload and scheduled-publication confirmation
- Authorized OAuth account integration
- 14-video batch rendering at full target duration
- Real frame/visual review by a vision model
- Listening-based audio assessment
- OptiPlex 9020-specific RAM/CPU benchmark

## Actual hardware benchmark

The current development machine reports 11.91 GB RAM, 81% memory load, 4 logical CPUs, and a 16 MiB sequential disk write throughput of 29.06 MB/s. The production profile remains serial, one render at a time, to reduce memory use.

## Phase 10 cycle: caption and scene improvement

Objective: Replace single-topic prototype behavior with five-scene productions, add environment props and additional animation actions, add audibility and black-frame validation, and eliminate duplicated captions.

Verified exports:

- 36-second lost-object video: [42784b4f-b0ae-49ad-b19f-858800522781-fb2b5e74-2be2-442a-ab01-79e1bb280cd1.mp4](</D:/Coding Projects/Low Poly Editor/exports/42784b4f-b0ae-49ad-b19f-858800522781-fb2b5e74-2be2-442a-ab01-79e1bb280cd1.mp4>)
- 39-second quiet-city video: [271ad45e-88c4-468f-b9b1-88c0e3ea9d0c-aed4b765-fbe1-4cd5-9975-0a0bf32a80ec.mp4](</D:/Coding Projects/Low Poly Editor/exports/271ad45e-88c4-468f-b9b1-88c0e3ea9d0c-aed4b765-fbe1-4cd5-9975-0a0bf32a80ec.mp4>)

Both corrected exports passed H.264, 1080x1920, 30 FPS, 1080/1170 frame, stereo AAC, FFmpeg mean-volume, and black-frame checks. Final frame review confirmed a single readable, bottom-positioned caption and no duplicate browser/ASS caption layer.

Implementation status:

- Frame-cache invalidation now forces fresh renderer frames on every export, preventing stale captions and stale scene content.
- Ollama is supported but unavailable on this machine.
- GGUF configuration is supported only when the user supplies an existing CLI and model.
- The three-example n-gram remains an auxiliary checkpoint, not a neural script model.
- The production fallback is now a five-scene validated local production director, not a three-scene repeated prototype.
- Neural script inference is not claimed without a configured local runtime and model.

## Phase 11 cycle: fast narrator-driven storytelling

Objective: Replace 5–6-second talking beats with 12 validated 2.1–4.3-second shots, primary narration, visible actions, varied cameras, and distinct topic-specific story events.

### Verified exports

- 38-second neighborhood-dog story: [825cd47c-f8d0-4d9f-b3b8-c71349fecca2-1c47e035-038a-4f8f-b4ba-07a73ef91ece.mp4](</D:/Coding Projects/Low Poly Editor/exports/825cd47c-f8d0-4d9f-b3b8-c71349fecca2-1c47e035-038a-4f8f-b4ba-07a73ef91ece.mp4>)
- 38-second umbrella-bus story: [caf4e395-a1da-417f-b558-bd12120c8bad-7378e19b-55b7-42ea-bafb-f89d8ad7aa96.mp4](</D:/Coding Projects/Low Poly Editor/exports/caf4e395-a1da-417f-b558-bd12120c8bad-7378e19b-55b7-42ea-bafb-f89d8ad7aa96.mp4>)

Both exports passed:

- H.264 1080x1920 at 30 FPS
- 1140 frames
- Stereo AAC at 44.1 kHz
- FFprobe duration verification
- FFmpeg mean-volume and peak-volume verification
- Black-frame detection
- A 12-shot plan with every shot inside 2.1–4.3 seconds
- 12 narration fields and zero character dialogue fields

Measured shot durations:

- Dog story: 3.33, 3.09, 3.25, 3.01, 3.17, 3.33, 3.09, 3.25, 3.01, 3.17, 3.33, 2.97 seconds
- Bus story: 3.17, 3.33, 3.09, 3.25, 3.01, 3.17, 3.33, 3.09, 3.25, 3.01, 3.17, 3.13 seconds

Implemented changes:

- Hard shot-timeline validation and normalization
- Automatic 12-shot conversion for 36–41-second production plans
- Narrator-only TTS synthesis for story text
- Character dialogue removed from the primary storytelling audio
- Faster Piper narration length scale
- Topic-specific dog and umbrella-bus narrative kernels
- Fast-cut, wide, medium, close-up, high-angle, low-angle, over-the-shoulder, and tracking camera directions
- Running, walking, pointing, listening, surprise, waving, and laughing actions
- Dog ears/tail and bus-driver headwear in the 3D character renderer
- Frame-level single caption with safe placement
- Fresh-frame invalidation on every export

Known limitations:

- Script variety is generated by validated local story kernels plus Ollama fallback, not a large fine-tuned neural script model.
- Piper may sound synthetic on older machines and cannot be claimed as human-quality without subjective listening.
- A human or vision model was not available to judge every frame; defect checks are documented as FFprobe, FFmpeg, metadata, and representative-frame evidence.

## Visual reference comparison

Reference inspected:

- [Uploaded YouTube reference](D:\Downloads\(10) Why do we fake check our phone before turning around_ #shorts - YouTube.webm)
- Duration: 44.57 seconds
- Reference resolution: 512 x 872
- Reference codec: VP9 video plus Opus stereo audio
- Representative frames extracted at 0, 9, 18, 27, 36, and 42 seconds

Observed reference qualities:

- Detailed recognizable suburban houses and porches
- Paved roads, sidewalks, fences, street trees, streetlights, bushes, and utility props
- Warm sunset and dusk lighting with horizon detail
- Expressive low-poly characters with distinct faces, clothing, and hairstyles
- Fast close, medium, wide, and environmental coverage
- Bold lower-screen white/yellow text with thick outlines

Upgraded implementation:

- Warm sky-gradient texture
- Residential houses with walls, roofs, doors, windows, porches, fences, shrubs, and street props
- Road, sidewalk, curb strips, streetlamps, trees, and environment-scale geometry
- Improved character heads with eyes, eyebrows, nose, mouth, hair, and species details
- Dog ears/tail and bus-driver hat support
- More purposeful walking, running, looking, pointing, waving, sitting, and falling branches
- Tracking, close, wide, low-angle, high-angle, over-the-shoulder, and zoom camera directions

Two upgraded exports:

- [Dog story upgraded](</D:/Coding Projects/Low Poly Editor/exports/825cd47c-f8d0-4d9f-b3b8-c71349fecca2-005b0213-6d8d-4b54-8160-832db8a20c08.mp4>)
- [Umbrella-bus story upgraded](</D:/Coding Projects/Low Poly Editor/exports/caf4e395-a1da-417f-b558-bd12120c8bad-dfd8eae0-72b4-46b8-941b-73c38ec976e0.mp4>)

Both passed H.264, 1080x1920, 30 FPS, 1140 frames, stereo AAC, FFmpeg audibility, and black-frame checks.

Current visual limitation:

- The renderer is improved but is not yet at the reference's geometric detail and character quality.
- Character rigs remain simple low-poly assemblies rather than fully detailed humanoid/animal assets.
- Human or vision-model listening/frame review is not available in this session, so subjective audio-naturalness and visual quality claims remain limited.

## Training provenance

The repository-owned dataset contains three explicit original examples. A real count-based n-gram checkpoint was generated at `training/checkpoints/lowpoly_script_ngram_v1.json`. This is a lightweight auxiliary checkpoint, not a large neural script-generation model. The present production fallback remains the structured local director and, when reachable, Ollama.
