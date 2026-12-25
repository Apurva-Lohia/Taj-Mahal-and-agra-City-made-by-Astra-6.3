import bpy
from pathlib import Path
import time, traceback

log = Path(__file__).with_name('play_trilogy.log')
log.write_text("Opening the film workspace\n", encoding='utf-8')
start = time.monotonic()
observed = []
ready = False

def report(line):
    with log.open('a', encoding='utf-8') as f:
        print(line, file=f)

def play():
    global ready
    try:
        if time.monotonic()-start > 100:
            report('Timed out waiting for the preview')
            return None
        windows = bpy.context.window_manager.windows
        if not windows:
            return 0.25
        window = windows[0]
        workspace = bpy.data.workspaces['Watch film']
        if observed and (window.workspace != workspace or window.scene != workspace.sequencer_scene):
            report('Workspace changed')
            return None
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
        region = next(r for r in area.regions if r.type == 'PREVIEW')
        with bpy.context.temp_override(window=window, area=area, region=region):
            if not ready:
                scene.frame_set(1)
                area.spaces.active.use_zoom_to_fit = True
                area.tag_redraw()
                ready = True
                if not screen.show_fullscreen and bpy.ops.screen.screen_full_area.poll():
                    report(str(bpy.ops.screen.screen_full_area(use_hide_panels=False)))
                return 3.0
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
                if observed[-1]>=886 or (observed[-2]>867 and observed[-1]<observed[-2]):
                    bpy.ops.screen.animation_cancel(restore_frame=False)
                    scene.frame_set(886)
                    report('Playback finished, paused in the garden')
                    return None
            if len(observed)>4 and not screen.is_animation_playing:
                report('Playback stopped')
                return None
        return 0.12
    except Exception:
        report(traceback.format_exc())
        return None

bpy.app.timers.register(play, first_interval=0.7)
