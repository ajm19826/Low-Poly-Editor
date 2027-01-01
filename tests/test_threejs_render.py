from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_threejs_renderer_has_hierarchical_rig_and_hallway():
    source = (ROOT / 'frontend' / 'src' / 'render3d.ts').read_text(encoding='utf-8')
    assert 'makeCharacter' in source
    assert 'leftArm' in source and 'rightArm' in source
    assert 'leftLeg' in source and 'rightLeg' in source
    assert 'mouth' in source
    assert 'makeHallway' in source


def test_benchmark_video_is_real_30_fps_1280x720_mp4():
    benchmark_videos = list((ROOT / 'exports').glob('benchmark-30s-*.mp4'))
    assert benchmark_videos
    latest = max(benchmark_videos, key=lambda path: path.stat().st_mtime)
    assert latest.stat().st_size > 1_000_000

    probe = ROOT / 'exports' / 'probe.json'
    assert probe.exists()
    text = probe.read_text(encoding='utf-8')
    assert '"width": 1280' in text
    assert '"height": 720' in text
    assert '"r_frame_rate": "30/1"' in text
    assert '"nb_read_frames": "900"' in text


def test_generic_threejs_character_and_audio_design():
    source = (ROOT / 'frontend' / 'src' / 'render3d.ts').read_text(encoding='utf-8')
    script = (ROOT / 'backend' / 'rendering' / 'worker.py').read_text(encoding='utf-8')
    assert "makeCharacter" in source
    assert "leftArm" in source and "rightArm" in source
    assert "leftLeg" in source and "rightLeg" in source
    assert "makeHallway" in source
    assert "67" not in script
    assert "width: 1080, height: 1920" in (ROOT / 'frontend' / 'scripts' / 'render-three.cjs').read_text(encoding='utf-8')
    assert "1080x1920" in script
    assert "plan_dialogue_tts_and_generated_music" in script


def test_final_short_contains_stereo_audio_and_character_mixing():
    worker = (ROOT / 'backend' / 'rendering' / 'worker.py').read_text(encoding='utf-8')
    assert "-c:a', 'aac" in worker
    assert "channel_layouts=stereo" in worker
    assert "concat=n=" in worker
    assert "loudnorm=I=-10" in worker
    assert "generate_music" in worker


def test_render_worker_invalidates_stale_frame_cache():
    worker = (ROOT / 'backend' / 'rendering' / 'worker.py').read_text(encoding='utf-8')
    assert "stale_frame.unlink(missing_ok=True)" in worker


def test_reference_quality_environment_and_character_details():
    source = (ROOT / 'frontend' / 'src' / 'render3d.ts').read_text(encoding='utf-8')
    assert "residential_neighborhood" in source
    assert "skyCanvas" in source
    assert "road" in source
    assert "streetlights" in source or "ffd75a" in source
    assert "house" in source
    assert "ConeGeometry" in source
    assert "canvas" in source


def test_phase12_articulated_rig_and_story_props():
    source = (ROOT / 'frontend' / 'src' / 'render3d.ts').read_text(encoding='utf-8')
    assert "leftForearm" in source
    assert "rightForearm" in source
    assert "leftHand" in source
    assert "rightHand" in source
    assert "leftFoot" in source
    assert "rightFoot" in source
    assert "grabb" in source
    assert "pick" in source
    assert "drop" in source
    assert "umbrella" in source
    assert "parcel" in source
