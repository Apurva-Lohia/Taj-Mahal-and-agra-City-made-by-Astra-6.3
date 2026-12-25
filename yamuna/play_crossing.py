import bpy
from pathlib import Path
import time, traceback

log = Path(__file__).with_name('play_crossing.log')
log.write_text("Opening the film workspace\n", encoding='utf-8')
start = time.monotonic()
observed = []

def report(line):
    with log.open('a', encoding='utf-8') as f:
        print(line, file=f)

def play():
    try:
        if time.monotonic()-start > 35:
            report('Timed out waiting for the preview')
            return None
        windows = bpy.context.window_manager.windows
        if not windows:
            return 0.25
        window = windows[0]
        workspace = bpy.data.workspaces['Watch film']
        if window.workspace != workspace:
            window.workspace = workspace
            return 0.35
        scene = workspace.sequencer_scene
        if window.scene != scene:
            window.scene = scene
            return 0.25
        screen = window.screen
        area = next((a for a in screen.areas if a.type == 'SEQUENCE_EDITOR' and a.spaces.active.view_type == 'PREVIEW'), None)
        if area is None:
            return 0.25
        region = next(r for r in area.regions if r.type == 'WINDOW')
        with bpy.context.temp_override(window=window, screen=screen, area=area, region=region):
            if not observed:
                movie = next(st for st in scene.sequence_editor.strips if st.type == 'MOVIE')
                assert Path(bpy.path.abspath(movie.filepath)).is_file()
                area.spaces.active.use_zoom_to_fit = True
                scene.frame_set(1)
                if not screen.is_animation_playing:
                    report(str(bpy.ops.screen.animation_play()))
                report(f'{workspace.name} / {scene.name} / {movie.filepath}')
            observed.append(scene.frame_current)
            report(f'Playing={screen.is_animation_playing} frame={scene.frame_current}')
            if len(set(observed)) >= 3 and screen.is_animation_playing:
                report('Playback verified')
                return None
        return 0.6
    except Exception:
        report(traceback.format_exc())
        return None

bpy.app.timers.register(play, first_interval=0.7)
