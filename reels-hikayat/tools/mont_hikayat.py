#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مونتاج ريلي الحكايات محلياً: بلا صوت GenerateVideo، تعليق + SFX، علامة فانوس الحكايات، نداء آخر 4 ث."""
from __future__ import annotations
import json, os, subprocess, sys, tempfile, shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FF = os.environ.get('FFMPEG', 'ffmpeg')
FACTORY = Path('/workspace/mutafail-factory-voice-hikayat')
ROOT = Path('/workspace/reels-hikayat')
OUT = ROOT / 'out'
LOGO_SRC = FACTORY / 'ops/branding/2026-11-27-v2/hikayat/hikayat_mark_transparent_800.png'
FONT = FACTORY / 'assets' / 'Amiri-Bold.ttf'
W, H, FPS = 1080, 1920, 24
LOGO_SIZE, LOGO_Y_OFF = 118, 158
CTA_SECS = 4.0
CTA = ['الْحِكَايَةُ كَامِلَةً بِمَصَادِرِهَا', 'فِي فِيلْمِ أَبِي مِحْجَنٍ عَلَى الْقَنَاةِ']

REELS = {
    'r1-qayd': {
        'voice': ROOT / 'voice' / 'reels-hikayat-abu-mihjan-2026-12-01-voice-qayd.mp3',
        'shots': [
            ('s01', ['r_001']),
            ('s02', ['r_002']),
            ('s03', ['r_003', 'r_004']),
            ('s04', ['r_005']),
            ('s05', ['r_006']),
        ],
        'splits': {},
    },
    'r2-malak': {
        'voice': ROOT / 'voice' / 'reels-hikayat-abu-mihjan-2026-12-01-voice-malak.mp3',
        'shots': [
            ('s01', ['r_001']),
            ('s02', ['r_002']),
            ('s03', ['r_003', 'r_004']),
            ('s04', ['r_005']),
            ('s05', ['r_006']),
        ],
        'splits': {},
    },
}


def run(cmd, **kw):
    subprocess.run(cmd, check=True, **kw)


def probe_dur(p):
    out = subprocess.check_output(
        ['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)],
        text=True).strip()
    return float(out)


def logo_round(path: Path, size=LOGO_SIZE, opacity=0.82) -> Path:
    im = Image.open(LOGO_SRC).convert('RGBA').resize((size, size), Image.Resampling.LANCZOS)
    m = Image.new('L', (size * 4, size * 4), 0)
    ImageDraw.Draw(m).ellipse([4, 4, size * 4 - 5, size * 4 - 5], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(3)).resize((size, size), Image.Resampling.LANCZOS)
    out = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    out.paste(im, (0, 0), im)
    # keep original transparency, also apply circular feather and opacity
    a = out.split()[3]
    a = ImageChops_multiply(a, m, opacity)
    out.putalpha(a)
    out.save(path)
    return path


def ImageChops_multiply(alpha, mask, opacity):
    import numpy as np
    a = np.asarray(alpha, dtype=np.float32)
    m = np.asarray(mask, dtype=np.float32)
    out = (a * m / 255.0 * opacity).clip(0, 255).astype(np.uint8)
    return Image.fromarray(out, mode='L')


def render_cta(path: Path):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    fonts = [ImageFont.truetype(str(FONT), 58), ImageFont.truetype(str(FONT), 50)]
    sizes = []
    for i, raw in enumerate(CTA):
        f = fonts[i]
        bbox = draw.textbbox((0, 0), raw, font=f, language='ar', direction='rtl')
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        sizes.append((raw, f, tw, th))
    y_bottom = H - LOGO_Y_OFF - 36
    gap = 16
    total_h = sum(s[3] for s in sizes) + gap
    y = y_bottom - total_h
    band = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(band).rectangle([0, y - 28, W, y_bottom + 12], fill=(0, 0, 0, 120))
    img = Image.alpha_composite(img, band)
    draw = ImageDraw.Draw(img)
    for raw, f, tw, th in sizes:
        draw.text((W // 2 + 2, y + 2), raw, font=f, fill=(0, 0, 0, 200),
                  language='ar', direction='rtl', anchor='mt')
        draw.text((W // 2, y), raw, font=f, fill=(255, 255, 255, 255),
                  language='ar', direction='rtl', anchor='mt')
        y += th + gap
    img.save(path)
    return path


def prepare_clip(src: Path, dst: Path, need: float):
    src_d = probe_dur(src)
    vf = f'scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},fps={FPS}'
    if src_d + 0.02 >= need:
        run([FF, '-y', '-loglevel', 'error', '-i', str(src), '-an',
             '-vf', vf, '-t', f'{need:.4f}',
             '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
             '-pix_fmt', 'yuv420p', '-r', str(FPS), str(dst)])
        live, freeze = need, 0.0
    else:
        ratio = need / src_d
        vf2 = vf + f',setpts=PTS*{ratio:.6f}'
        run([FF, '-y', '-loglevel', 'error', '-i', str(src), '-an',
             '-vf', vf2,
             '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
             '-pix_fmt', 'yuv420p', '-r', str(FPS), str(dst)])
        live, freeze = need, 0.0
    # pad one frame if short
    got = probe_dur(dst)
    if got + 0.04 < need:
        pad = need - got
        tmp = dst.with_suffix('.pad.mp4')
        run([FF, '-y', '-loglevel', 'error', '-i', str(dst),
             '-vf', f'tpad=stop_mode=clone:stop_duration={pad:.4f}',
             '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
             '-pix_fmt', 'yuv420p', '-t', f'{need:.4f}', str(tmp)])
        tmp.replace(dst)
        freeze += pad
        live = max(0.0, need - freeze)
    return live, freeze


def shot_spans(times, shots, splits, audio_end):
    # times: {id: [start, end]}
    spans = []
    for sid, ids in shots:
        start = times[ids[0]][0]
        last = ids[-1]
        end = times[last][1]
        # include following pad up to next shot / audio end for last
        spans.append((sid, float(start), float(end)))
    # extend last span to audio_end; stitch gaps so video is continuous
    fixed = []
    for i, (sid, start, end) in enumerate(spans):
        if i == 0:
            start = 0.0
        if i + 1 < len(spans):
            end = spans[i + 1][1]
        else:
            end = audio_end
        if end <= start:
            end = start + 0.04
        fixed.append((sid, start, end))
    return fixed


def concat(clips, dst):
    lst = dst.with_suffix('.txt')
    lst.write_text(''.join(f"file '{c}'\n" for c in clips), encoding='utf-8')
    run([FF, '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', str(lst),
         '-c', 'copy', str(dst)])


def mix_av(video, audio, dst):
    run([FF, '-y', '-loglevel', 'error', '-i', str(video), '-i', str(audio),
         '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
         '-ar', '48000', '-ac', '2', '-shortest', str(dst)])


def loudnorm(src, dst):
    p = subprocess.run(
        [FF, '-y', '-hide_banner', '-i', str(src),
         '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json',
         '-f', 'null', '-'], capture_output=True, text=True)
    txt = (p.stderr or '') + (p.stdout or '')
    i0, i1 = txt.rfind('{'), txt.rfind('}')
    if i0 < 0:
        raise RuntimeError('loudnorm pass1 failed: ' + txt[-500:])
    m = json.loads(txt[i0:i1 + 1])
    filt = (
        'loudnorm=I=-14:TP=-1.5:LRA=11:'
        f"measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
        f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:"
        f"offset={m['target_offset']}:linear=true"
    )
    run([FF, '-y', '-loglevel', 'error', '-i', str(src), '-af', filt,
         '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2', str(dst)])


def overlay_logo_cta(video, logo, cta, audio_end, dst):
    x = (W - LOGO_SIZE) // 2
    y = H - LOGO_Y_OFF
    t0 = max(0.0, audio_end - CTA_SECS)
    flt = (
        f"[1:v]format=rgba[lg];"
        f"[2:v]format=rgba[ct];"
        f"[0:v][lg]overlay={x}:{y}:format=auto[v1];"
        f"[v1][ct]overlay=0:0:format=auto:enable='gte(t,{t0:.4f})'[v]"
    )
    run([FF, '-y', '-loglevel', 'error',
         '-i', str(video), '-i', str(logo), '-i', str(cta),
         '-filter_complex', flt, '-map', '[v]',
         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
         '-pix_fmt', 'yuv420p', '-r', str(FPS), str(dst)])


def transparent_layer(path: Path):
    Image.new('RGBA', (W, H), (0, 0, 0, 0)).save(path)


def measure_live(video):
    tmp = tempfile.mkdtemp(prefix='live_')
    pattern = str(Path(tmp) / 'f_%05d.png')
    run([FF, '-y', '-loglevel', 'error', '-i', str(video), '-vf', 'fps=12,scale=270:480',
         pattern])
    frames = sorted(Path(tmp).glob('f_*.png'))
    if len(frames) < 2:
        shutil.rmtree(tmp, ignore_errors=True)
        return 0.0, 0.0, 0
    prev = np.asarray(Image.open(frames[0]).convert('L'), dtype=np.float32)
    live = still = 0
    TH = 1.6
    for f in frames[1:]:
        im = np.asarray(Image.open(f).convert('L'), dtype=np.float32)
        mad = np.mean(np.abs(im - prev))
        if mad >= TH:
            live += 1
        else:
            still += 1
        prev = im
    n = live + still
    shutil.rmtree(tmp, ignore_errors=True)
    ratio = live / n if n else 0.0
    return ratio, still / 12.0, n


def mont_one(name, cfg):
    proj = ROOT / name
    work = proj / '_mont'
    if work.exists():
        shutil.rmtree(work)
    work.mkdir()
    voice_mp3 = cfg['voice']
    audio_end = probe_dur(voice_mp3)
    voice_wav = work / 'voice.wav'
    run([FF, '-y', '-loglevel', 'error', '-i', str(voice_mp3),
         '-ac', '1', '-ar', '48000', str(voice_wav)])
    times = json.loads((proj / 'times.json').read_text(encoding='utf-8'))
    spans = shot_spans(times, cfg['shots'], cfg['splits'], audio_end)
    print(name, 'audio', audio_end, 'spans', [(s, round(b - a, 3)) for s, a, b in spans],
          'sum', round(sum(b - a for _, a, b in spans), 3))

    sfx_wav = work / 'sfx.wav'
    r = subprocess.run(
        [sys.executable, str(FACTORY / 'tools' / 'sfx_cues.py'), 'render',
         str(proj), str(voice_wav), str(sfx_wav)],
        cwd=str(FACTORY))
    if r.returncode != 0:
        raise SystemExit(f'sfx render failed for {name}')
    r = subprocess.run(
        [sys.executable, str(FACTORY / 'tools' / 'sfx_cues.py'), 'gate',
         str(proj), str(voice_wav), str(sfx_wav)],
        cwd=str(FACTORY))
    if r.returncode != 0:
        raise SystemExit(f'sfx mix_gate failed for {name}')

    mixed = work / 'mix.wav'
    run([FF, '-y', '-loglevel', 'error', '-i', str(voice_wav), '-i', str(sfx_wav),
         '-filter_complex', '[0:a][1:a]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,alimiter=limit=0.95',
         '-ar', '48000', '-ac', '1', str(mixed)])

    clips_out = []
    live_total = freeze_total = 0.0
    timeline = {}
    for sid, start, end in spans:
        need = end - start
        src = proj / 'clips' / f'{sid}.mp4'
        dst = work / f'{sid}.mp4'
        live, frz = prepare_clip(src, dst, need)
        live_total += live
        freeze_total += frz
        clips_out.append(dst)
        timeline[sid] = [round(start, 4), round(need, 4)]
    silent = work / 'silent.mp4'
    concat(clips_out, silent)
    sd = probe_dur(silent)
    if abs(sd - audio_end) > 0.05:
        fixed = work / 'silent_fit.mp4'
        if sd > audio_end:
            run([FF, '-y', '-loglevel', 'error', '-i', str(silent), '-t', f'{audio_end:.4f}',
                 '-c', 'copy', str(fixed)])
        else:
            run([FF, '-y', '-loglevel', 'error', '-i', str(silent),
                 '-vf', f'tpad=stop_mode=clone:stop_duration={audio_end - sd:.4f}',
                 '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
                 '-pix_fmt', 'yuv420p', '-t', f'{audio_end:.4f}', str(fixed)])
            freeze_total += (audio_end - sd)
        silent = fixed

    logo = work / 'logo_round.png'
    logo_round(logo)
    cta = work / 'cta.png'
    render_cta(cta)
    baseline_pre = work / 'baseline_pre.mp4'
    mix_av(silent, mixed, baseline_pre)
    baseline = work / 'baseline.mp4'
    loudnorm(baseline_pre, baseline)

    branded_v = work / 'branded_v.mp4'
    overlay_logo_cta(silent, logo, cta, audio_end, branded_v)
    branded_pre = work / 'branded_pre.mp4'
    mix_av(branded_v, mixed, branded_pre)
    final = OUT / f'{name}.mp4'
    loudnorm(branded_pre, final)

    (proj / 'timeline.json').write_text(json.dumps(timeline, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    trans = work / 'reel_layer.png'
    transparent_layer(trans)

    meas_ratio, still_s, n = measure_live(final)
    planned_ratio = live_total / audio_end if audio_end else 0
    stats = {
        'name': name,
        'final': str(final),
        'duration': probe_dur(final),
        'planned_live': live_total,
        'planned_freeze': freeze_total,
        'planned_live_ratio': planned_ratio,
        'measured_live_ratio': meas_ratio,
        'measured_still_s': still_s,
        'measured_frames': n,
        'baseline': str(baseline),
        'trans': str(trans),
        'logo': str(logo),
        'sample_rate': 48000,
    }
    (work / 'stats.json').write_text(json.dumps(stats, indent=2) + '\n')
    print('wrote', final, 'dur', stats['duration'], 'measured_live', round(meas_ratio, 4))
    return stats


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    names = sys.argv[1:] or list(REELS)
    all_stats = []
    for n in names:
        all_stats.append(mont_one(n, REELS[n]))
    print(json.dumps(all_stats, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
