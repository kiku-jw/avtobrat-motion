"""Open the saved project with --disable-autoexec and render validation stills."""
from pathlib import Path
import sys
import bpy

scene = bpy.context.scene
ed = scene.sequence_editor
k = 'A' if scene.name == 'BMW-1M' else 'B'
root = Path(bpy.data.filepath).parent
out = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
out.mkdir(parents=True, exist_ok=True)
assert scene.frame_start == 1 and scene.frame_end == 900 and scene.render.fps == 30
assert (scene.render.resolution_x, scene.render.resolution_y) == (1080, 1350)
assert ed.channels[2].mute and not ed.channels[1].mute
assert len(ed.strips) == 24
for ch in range(1, 5):
    clips = sorted([s for s in ed.strips if s.channel == ch], key=lambda s: s.frame_final_start)
    start = 1
    for strip in clips:
        assert strip.frame_final_start == start, (ch, strip.name)
        start = strip.frame_final_end
        path = strip.filepath if strip.type == 'MOVIE' else strip.sound.filepath
        assert path.startswith('//Media/') and (root/path[2:]).is_file(), path
    assert start == 901, ch
assert not any(block.use_module for block in bpy.data.texts)
print('Verified', scene.name, '900 frames, 4 channels, all relative media present')
if hasattr(scene.render, 'image_settings') and hasattr(scene.render.image_settings, 'media_type'):
    scene.render.image_settings.media_type = 'IMAGE'
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.render.image_settings.compression = 12
for index in ([0, 32, 135, 445, 686, 710, 871, 899] if k == 'A' else [0, 38, 216, 410, 540, 725, 772, 875]):
    scene.frame_set(index+1)
    scene.render.filepath = str(out/f'{k}-{index:04d}.png')
    bpy.ops.render.render(write_still=True)

bpy.ops.sound.mixdown(filepath=str(out/f'{k}-preview.wav'), container='WAV', codec='PCM', format='F32')
