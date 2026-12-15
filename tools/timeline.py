"""Run from Blender's Video Editing template to create self-contained relative VSE timelines."""
from pathlib import Path
import ast
import shutil
import subprocess
import sys

import bpy

ROOT = Path(__file__).resolve().parents[1]
LABELS = {
    'A': ['Одометр', 'Объектив', 'Эмблема', 'Сборка кузова', 'Корма', 'Воздуховод',
          'Разгон', 'Проводка', 'Колесо', 'Передача', 'Вопрос', 'Закат', 'Фара', 'Петля'],
    'B': ['Снежинка', 'Протектор', 'Сборка', 'Ступица', 'Кристаллы', 'Проезд', 'Лёд',
          'Цена', 'Вопрос', 'Приземления', 'Комплект', 'Петля']
}
NAMES = {'A': 'BMW-1M', 'B': 'Winter-R16'}
CARDS = {
    'A': [(0, 'Пробіг крутили?'), (82, 'Крутимо тільки камеру'), (281, 'BMW'),
          (408, 'Привід'), (521, 'Механіка'), (591, 'А ціна?'), (647, 'Оголошення'), (810, 'Контакт')],
    'B': [(0, 'Брати, є зима?'), (49, 'На 16?'), (99, 'Є!'), (175, 'Диски'), (270, '5×112'),
          (506, 'Ціна'), (566, 'Це за одне?'), (685, 'За всі чотири!'), (743, 'Оголошення'), (810, 'Контакт')]
}


def boundaries(k):
    module = ast.parse((ROOT / 'src' / f'film{k}.py').read_text(encoding='utf-8'))
    marks = next(ast.literal_eval(a.value) for a in module.body
                 if isinstance(a, ast.Assign) and getattr(a.targets[0], 'id', None) == 'cuts')
    return [round(900 * v / marks[-1]) for v in marks]


def timeline(k):
    directory = ROOT/'out'/'assembly'/NAMES[k]
    if directory.exists():
        raise FileExistsError(f'Move the existing edit before rebuilding: {directory}')
    media = directory/'Media'
    media.mkdir(parents=True, exist_ok=True)
    files = [ROOT/'out'/f'{k}-clean.mp4', ROOT/'out'/f'{k}-titles.mov', ROOT/'sound'/f'{k}-objects.wav']
    for p in files:
        shutil.copyfile(p, media/p.name)
    # Blender's AAC reader and FFmpeg treat priming differently. Decode the
    # locked ad soundtrack once so sub-frame transients land on the same sample.
    mix = media/f'{k}-mix.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-y', '-i', str(files[0]), '-map', '0:a:0',
                    '-af', 'atrim=end_sample=1440000', '-ar', '48000', '-c:a', 'pcm_s24le',
                    '-map_metadata', '-1', str(mix)], check=True)
    project = directory/(NAMES[k]+'.blend')
    scene = bpy.context.scene
    scene.name = NAMES[k]
    scene.frame_start, scene.frame_end = 1, 900
    scene.render.fps, scene.render.fps_base = 30, 1
    scene.render.resolution_x, scene.render.resolution_y = 1080, 1350
    scene.render.resolution_percentage = 100
    scene.render.use_sequencer = True
    scene.render.pixel_aspect_x = scene.render.pixel_aspect_y = 1
    scene.sequencer_colorspace_settings.name = 'sRGB'
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.look = 'None'
    scene.render.ffmpeg.audio_mixrate = 48000
    scene.render.ffmpeg.audio_bitrate = 320
    scene.render.ffmpeg.constant_rate_factor = 'PERC_LOSSLESS'
    scene.render.ffmpeg.audio_codec = 'AAC'
    scene.render.ffmpeg.audio_channels = 'STEREO'
    scene.render.ffmpeg.codec = 'H264'
    scene.render.ffmpeg.format = 'MPEG4'
    scene.render.filepath = '//Exports/'+NAMES[k]+'-'
    scene.render.use_file_extension = True
    # Anchor new_sound relative to this blend from the first call. Its private
    # strip directory is stored separately from the displayed sound datablock.
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(project), compress=True, relative_remap=False)
    ed = scene.sequence_editor or scene.sequence_editor_create()
    for old in list(ed.strips):
        ed.strips.remove(old)
    for i, label in enumerate(['Финальный микс', 'Шумы без музыки', '3D · монтаж', 'Титры · альфа'], start=1):
        ed.channels[i].name = label
    sound = ed.strips.new_sound('Микс  •  музыка и шумы', '//Media/'+mix.name, 1, 1)
    fx = ed.strips.new_sound('Только шумы  •  перед включением отключите микс', '//Media/'+files[2].name, 2, 1)
    for i, s in enumerate((sound, fx)):
        s.show_waveform = True
        s.color_tag = 'COLOR_04' if not i else 'COLOR_05'
        s.frame_final_end = 901
    ed.channels[2].mute = True
    marks = boundaries(k)
    assert len(marks) == len(LABELS[k]) + 1 and marks[0] == 0 and marks[-1] == 900
    for i, (a, b) in enumerate(zip(marks, marks[1:])):
        scene.timeline_markers.new(f'{i+1:02} {LABELS[k][i]}', frame=a+1)
        strip = ed.strips.new_movie(f'{i+1:02} · {LABELS[k][i]}', str(media/files[0].name), 3, 1)
        strip.frame_offset_start = a
        strip.frame_offset_end = 900-b
        strip.blend_type = 'REPLACE'
        strip.color_tag = ['COLOR_06', 'COLOR_05'][i % 2]
        assert strip.frame_final_start == a+1 and strip.frame_final_end == b+1
    cards = CARDS[k] + [(900, '')]
    for i, ((a, text), (b, _)) in enumerate(zip(cards, cards[1:])):
        strip = ed.strips.new_movie(f'Текст {i+1:02} · {text}', str(media/files[1].name), 4, 1)
        strip.frame_offset_start = a
        strip.frame_offset_end = 900-b
        strip.alpha_mode = 'STRAIGHT'
        strip.blend_type = 'ALPHA_OVER'
        strip.color_tag = 'COLOR_02'
        assert strip.frame_final_start == a+1 and strip.frame_final_end == b+1
    for s in ed.strips:
        s.select = False
        if s.type == 'MOVIE':
            s.filepath = '//Media/'+Path(s.filepath).name
            s.use_proxy = False
        if s.type == 'SOUND':
            s.sound.filepath = '//Media/'+Path(s.sound.filepath).name
    scene.frame_set(711 if k == 'A' else 415)
    for area in bpy.context.screen.areas:
        if area.type == 'SEQUENCE_EDITOR':
            area.spaces.active.show_region_ui = False
            if area.spaces.active.view_type == 'SEQUENCER':
                region = next(r for r in area.regions if r.type == 'WINDOW')
                with bpy.context.temp_override(area=area, region=region):
                    if bpy.ops.sequencer.view_all.poll():
                        bpy.ops.sequencer.view_all()
    # Avoid sending an unrelated user's recent directories or file selection.
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'FILE_BROWSER':
                params = area.spaces.active.params
                if params:
                    params.directory = b'//'
                    params.filename = ''
                area.type = 'OUTLINER'
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(project), compress=True, relative_remap=False, copy=True)
    print('Saved', project.name, len(ed.strips), 'strips')


if __name__ == '__main__':
    timeline(sys.argv[sys.argv.index('--')+1])
