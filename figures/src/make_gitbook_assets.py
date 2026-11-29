"""Build GitBook assets: copy figure PNGs and make 16:9 card covers."""
import os, shutil
from PIL import Image

SRC = '/home/claude/yuxi-encoder-docs/figures/out/png'
SHOTS = '/home/claude/yuxi-encoder-docs/images/printing'
DST = '/home/claude/yuxi-encoder-gitbook/encoder/.gitbook/assets'
os.makedirs(DST, exist_ok=True)

USED = ['ov_hero', 'ov_exploded', 'ov_cutaway', 'ov_signal_chain', 'bom_plate',
        'as_magnet_principle', 'as_block_diagram', 'as_chip_pinout', 'as_breakout_top', 'as_output_curve',
        'pr_plate', 'pr_pause_lower', 'pr_pause_gear24', 'pr_pause_gear12_magnet', 'pr_pause_gear12_bearing',
        'asm_e1_remove_r4', 'asm_e2_dir_gnd', 'asm_e2_dir_gnd_bottom', 'asm_e3_wires', 'asm_mcu_pinout',
        'asm_m1_pcb_nuts', 'asm_m2_pcb', 'asm_m3_connector', 'asm_m4_axle', 'asm_m5_gear12', 'asm_m6_spacers', 'asm_m7_upper', 'asm_m8_done',
        'app_pod', 'app_robot_layout', 'app_wiring', 'spec_dimensions', 'spec_max_rpm',
        'icon_lower_part', 'icon_upper_part', 'icon_gear24', 'icon_gear12']

for n in USED:
    shutil.copy(f'{SRC}/{n}.png', f'{DST}/{n}.png')
for n in ('enc_low_exmpl', 'driving_exmpl', 'driven_exmpl1', 'driven_exmpl2'):
    shutil.copy(f'{SHOTS}/{n}.png', f'{DST}/{n}.png')


def trim(im, bg=(255, 255, 255), pad=6):
    from PIL import ImageChops
    rgb = im.convert('RGB')
    diff = ImageChops.difference(rgb, Image.new('RGB', rgb.size, bg))
    box = diff.point(lambda v: 255 if v > 8 else 0).getbbox()
    if not box:
        return im
    x0, y0, x1, y1 = box
    return im.crop((max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad), min(im.height, y1 + pad)))


def cover(src, name, fill=0.80, crop=None, W=1600, H=900, bg=(255, 255, 255)):
    im = Image.open(src).convert('RGB')
    if crop:
        w, h = im.size
        im = im.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
    im = trim(im)
    s = min(W * fill / im.width, H * fill / im.height)
    im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    c = Image.new('RGB', (W, H), bg)
    c.paste(im, ((W - im.width) // 2, (H - im.height) // 2))
    c.save(f'{DST}/{name}.png', optimize=True)


P = lambda n: f'{SRC}/{n}.png'
# section covers (crop away titles / parts boxes where it helps)
cover(P('bom_plate'), 'cover-bom', 0.92, crop=(0, 0.075, 1, 1))
cover(P('icon_as5600_kit'), 'cover-as5600', 0.78)
cover(P('cover_printing'), 'cover-printing', 0.90)
cover(P('cover_assembly'), 'cover-assembly', 0.86)
cover(P('cover_applications'), 'cover-applications', 0.88)
cover(P('spec_dimensions'), 'cover-specs', 0.92, crop=(0, 0.05, 1, 1))
cover(P('cover_electronics'), 'cover-electronics', 0.80)
cover(P('cover_mechanical'), 'cover-mechanical', 0.86)
# part covers
for n, ic, f in [('as5600', 'icon_as5600_kit', 0.74), ('bearing', 'icon_mr106zz', 0.62), ('nut', 'icon_square_nut', 0.52),
                 ('csk', 'icon_m3x20_csk', 0.82), ('bh', 'icon_m3x12_bh', 0.74), ('xh', 'icon_xh_female', 0.80),
                 ('wires', 'icon_wires', 0.80), ('shrink', 'icon_heatshrink', 0.66)]:
    cover(P(ic), 'cover-part-' + n, f)

print(len(os.listdir(DST)), 'assets')
