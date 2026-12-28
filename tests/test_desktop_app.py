from pathlib import Path


def test_desktop_launcher_exists():
    assert Path('scripts/run_desktop.py').exists()


def test_desktop_app_entrypoint_exists():
    assert Path('desktop_app.py').exists()


def test_tkinter_import():
    import tkinter
    assert tkinter.Tk is not None


def test_desktop_tutorial_section_exists():
    assert 'tutorial_page' in Path('desktop_app.py').read_text(encoding='utf-8')


def test_web_tutorial_page_exists():
    assert Path('frontend/src/pages/Tutorial.tsx').exists()


def test_simple_video_workflow_is_present():
    source = Path('desktop_app.py').read_text(encoding='utf-8')
    assert '10 seconds' in source
    assert '30 seconds' in source
    assert '45 seconds' in source
    assert '2 minutes' in source
    assert 'Editable story plan' in source
    assert 'Accept and start creating video' in source
    assert 'Download Video' in source
