# Tutorial: Creating a Low-Poly 3D Short

## 1. Create the project

Open **New Video** in the desktop app or web preview. Enter:

- A project title.
- The story prompt.
- A genre.
- A target duration if editing supports it.

Describe the setting, characters, conflict, reactions, joke, and ending. A useful prompt includes all of those elements.

Example:

> A red-shirted student named 67 walks into a bright low-poly school hallway. Another student warns him that a locker is moving. 67 becomes shocked, points, and both characters deliver a fast comedic punchline.

## 2. Generate the plan

Create the project and generate the scene plan. The app tries an installed local Ollama model first. It can report a repair failure or use a clearly labeled limited fallback when no local model is available.

The scene plan includes:

- Scene ID and duration.
- Environment.
- Lighting.
- Camera shot and movement.
- Character positions and actions.
- Expressions.
- Dialogue.
- Sound-effect cues.
- Scene transition.

## 3. Review characters

Open **Characters**. Review:

- Persistent character IDs.
- Names and descriptions.
- Personality.
- Appearance.
- Voice assignment.
- Character model reference.

Keep the same character identity, appearance, and voice in every scene.

## 4. Choose voices

Open **Voice Library**. Preview the ten local voice configurations and choose the one matching the character. Piper neural models are local. Windows SAPI is retained only as an explicit fallback and is not described as neural TTS.

Voice changes should use the same character assignment throughout the project.

## 5. Review the scene timeline

Open **Scene Editor** to verify:

- Scene order.
- 0.6–2.1 second cuts for fast comedy.
- Character movement.
- Hand gestures.
- Head movements.
- Facial expressions.
- Dialogue timing.
- Camera shots.
- Reaction shots.
- Transitions.
- Music and sound-effect cues.

## 6. Check the preview

Open **Preview** or **3D Preview** to inspect the visual direction.

Confirm:

- The characters have recognizable silhouettes.
- The red 67 character remains consistent.
- The hallway or environment has perspective.
- Character mouths move while speaking.
- Listening characters react naturally.
- Cameras use close-ups, mediums, wides, and tracking.

## 7. Render

Open **Render Queue** and start the local render.

The renderer should:

- Capture sequential frames.
- Generate character WAV dialogue line by line.
- Assemble procedural music.
- Place sound effects.
- Add captions.
- Combine video and audio with FFmpeg.
- Create a final MP4.

## 8. Verify the export

Check the MP4 for:

- 1080×1920 for YouTube Shorts or 1280×720/1920×1080 for landscape.
- 30 FPS or the selected FPS.
- H.264 video.
- AAC audio.
- Audible dialogue and music.
- Yellow captions with a thick black outline.
- Captions synchronized with speech.
- Smooth character and camera motion.
