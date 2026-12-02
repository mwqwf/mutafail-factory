#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مونتاج الريلات الثلاثة محلياً: بلا صوت GenerateVideo، تعليق + SFX، علامة v2، نداء آخر 5 ث."""
from __future__ import annotations
import json, os, subprocess, sys, tempfile, shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display

FF = os.environ.get('FFMPEG', 'ffmpeg')
FACTORY = Path('/workspace/mutafail-factory')
ROOT = Path('/workspace/reels-prep')
OUT = ROOT / 'out'
LOGO_SRC = FACTORY / 'assets' / 'logo.png'
FONT = FACTORY / 'assets' / 'Amiri-Bold.ttf'
W, H, FPS = 1080, 1920, 24
LOGO_SIZE, LOGO_Y_OFF = 118, 158  # logocheck reel
CTA = ['الْقِصَّةُ كَامِلَةً فِي الْفِيلْمِ', 'اضْغَطِ الرَّابِطَ تَحْتَ اسْمِ الْقَنَاةِ']

REELS = {
    'r1-ukaydir': {
        'voice': ROOT / 'voice' / 'reels-battles-2026-12-01-voice-ukaydir.mp3',
        'shots': [
            ('s01', ['r_001']), ('s02', ['r_002']), ('s03', ['r_003']), ('s04', ['r_004']),
            ('s05', ['r_005']), ('s06', ['r_006']), ('s07', ['r_007', 'r_008']), ('s08', ['r_009']),
        ],
        # s07 covers two blocks; no split needed
        'splits': {},
    },
    'r2-salasil': {
        'voice': ROOT / 'voice' / 'reels-battles-2026-12-01-voice-salasil.mp3',
        'shots': [
            ('s01', ['r_001']), ('s02', ['r_002']), ('s03', ['r_003']), ('s04', ['r_004']),
            ('s05', ['r_005']), ('s06', ['r_006', 'r_007']),
            ('s07', ['r_008']),  # walk portion; end cut in split
            ('s08', ['r_008', 'r_009']),
            ('s09', ['r_010']),
        ],
        # r_008: first 6.00s -> s07, remainder + r_009 -> s08
        'splits': {'r_008': [('s07', 6.00), ('s08', None)]},
    },
    'r3-mafaza': {
        'voice': ROOT / 'voice' / 'reels-battles-2026-12-01-voice-mafaza.mp3',
        'shots': [
            ('s01', ['r_001', 'r_002']), ('s02', ['r_003', 'r_004']), ('s03', ['r_005']),
            ('s04', ['r_006']), ('s05', ['r_007']), ('s06', ['r_008']), ('s07', ['r_009']),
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


def logo_round(path: Path, size=LOGO_SIZE, opacity=0.72) -> Path:
    im = Image.open(LOGO_SRC).convert('RGBA').resize((size, size), Image.LANCZOS)
    m = Image.new('L', (size * 4, size * 4), 0)
    ImageDraw.Draw(m).ellipse([4, 4, size * 4 - 5, size * 4 - 5], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(3)).resize((size, size), Image.LANCZOS)
    out = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    out.paste(im, (0, 0), m)
    a = out.split()[3].point(lambda v: int(v * opacity))
    out.putalpha(a)
    out.save(path)
    return path


def render_cta(path: Path):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    fonts = [ImageFont.truetype(str(FONT), 64), ImageFont.truetype(str(FONT), 52)]
    sizes = []
    for i, raw in enumerate(CTA):
        f = fonts[i]
        bbox = draw.textbbox((0, 0), raw, font=f, language='ar', direction='rtl')
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        sizes.append((raw, f, tw, th))
    y_bottom = H - LOGO_Y_OFF - 36
    gap = 18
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
        # trim, no freeze
        run([FF, '-y', '-loglevel', 'error', '-i', str(src), '-an',
             '-vf', vf, '-t', f'{need:.4f}',
             '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
             '-pix_fmt', 'yuv420p', '-r', str(FPS), str(dst)])
        live = need
        freeze = 0.0
    else:
        ratio = need / src_d
        # slight slow-mo counts as live animation
        vf2 = vf + f',setpts=PTS*{ratio:.6f}'
        run([FF, '-y', '-loglevel', 'error', '-i', str(src), '-an',
             '-vf', vf2, '-t', f'{need:.4f}',
             '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
             '-pix_fmt', 'yuv420p', '-r', str(FPS), str(dst)])
        live = need
        freeze = 0.0
    # correct duration with tpad if encoder shorted a frame
    got = probe_dur(dst)
    if got + 0.04 < need:
        pad = need - got
        tmp = dst.with_suffix('.pad.mp4')
        run([FF, '-y', '-loglevel', 'error', '-i', str(dst),
             '-vf', f'tpad=stop_mode=clone:stop_duration={pad:.4f}',
             '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
             '-pix_fmt', 'yuv420p', '-r', str(FPS), '-t', f'{need:.4f}', str(tmp)])
        tmp.replace(dst)
        freeze += pad
        live = max(0.0, need - freeze)
    return live, freeze


def shot_spans(times, shots, splits, audio_end):
    """Return list of (sid, start, end) covering [0, audio_end]."""
    # Default: start of first block to end of last block + following pad (until next block or audio_end)
    ids = list(times)
    # map block -> (start, end_speech)
    out = []
    if splits:
        # special r2 r_008 split
        used = set()
        t_cursor = 0.0
        for sid, bids in shots:
            if sid == 's07' and 'r_008' in bids:
                a, _ = times['r_008']
                # include pad after r_007 already ended before r_008 start
                start = times['r_007'][1]  # end of previous speech; pad is between
                # actually s06 includes r_006 and r_007, ending at r_007 end + pad = r_008 start
                start = times['r_008'][0]
                end = start + splits['r_008'][0][1]  # 6.00
                out.append((sid, start, end))
                used.add(sid)
            elif sid == 's08' and 'r_008' in bids:
                start = times['r_008'][0] + splits['r_008'][0][1]
                end = times['r_009'][1]
                # plus pad after r_009 until r_010
                end = times['r_010'][0]
                out.append((sid, start, end))
                used.add(sid)
        # fill the rest in order
        filled = {s for s, _, _ in out}
        rest = []
        for sid, bids in shots:
            if sid in filled:
                continue
            start = times[bids[0]][0]
            last = bids[-1]
            # extend through trailing pad to next block or audio_end
            idx = ids.index(last)
            if idx + 1 < len(ids):
                end = times[ids[idx + 1]][0]
            else:
                end = audio_end
            rest.append((sid, start, end))
        # keep chronological
        alls = rest + out
        alls.sort(key=lambda x: x[1])
        # first shot starts at 0
        if alls and alls[0][1] > 0:
            s, a, b = alls[0]
            alls[0] = (s, 0.0, b)
        return alls

    spans = []
    for i, (sid, bids) in enumerate(shots):
        start = times[bids[0]][0]
        last = bids[-1]
        idx = ids.index(last)
        if idx + 1 < len(ids):
            end = times[ids[idx + 1]][0]
        else:
            end = audio_end
        if i == 0:
            start = 0.0
        spans.append((sid, start, end))
    return spans


def concat(clips, dst):
    lst = dst.with_suffix('.txt')
    lst.write_text(''.join(f"file '{c}'\n" for c in clips), encoding='utf-8')
    run([FF, '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', str(lst),
         '-c', 'copy', str(dst)])


def mix_av(video, audio, dst):
    run([FF, '-y', '-loglevel', 'error', '-i', str(video), '-i', str(audio),
         '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
         '-shortest', str(dst)])


def loudnorm(src, dst):
    # pass 1
    p = subprocess.run(
        [FF, '-y', '-hide_banner', '-i', str(src),
         '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json',
         '-f', 'null', '-'], capture_output=True, text=True)
    # ffmpeg prints json on stderr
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
         '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', str(dst)])


def overlay_logo_cta(video, logo, cta, audio_end, dst, also_baseline):
    x = (W - LOGO_SIZE) // 2
    y = H - LOGO_Y_OFF
    t0 = max(0.0, audio_end - 5.0)
    # baseline: video only (no logo, no cta) — already `video`
    shutil.copy(video, also_baseline) if False else None
    # we will add logo always + cta last 5s, keep same video encode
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
    # baseline without logo/cta is `video`
    return video


def transparent_layer(path: Path):
    Image.new('RGBA', (W, H), (0, 0, 0, 0)).save(path)


def measure_live(video, freeze_budget=0.0):
    """Fraction of frames with meaningful motion vs previous (not a freeze)."""
    tmp = tempfile.mkdtemp(prefix='live_')
    # 12 fps is enough
    pattern = str(Path(tmp) / 'f_%05d.png')
    run([FF, '-y', '-loglevel', 'error', '-i', str(video), '-vf', 'fps=12,scale=270:480',
         pattern])
    frames = sorted(Path(tmp).glob('f_*.png'))
    if len(frames) < 2:
        shutil.rmtree(tmp, ignore_errors=True)
        return 0.0, 0.0, 0
    prev = np.asarray(Image.open(frames[0]).convert('L'), dtype=np.float32)
    live = 0
    still = 0
    # threshold: mean abs diff; 1.2 is tiny (compression), real camera motion is much higher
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
    return ratio, still / 12.0, n  # still seconds approx at 12fps


def stills_1080(proj: Path):
    dest = proj / 'images' / '1080'
    dest.mkdir(parents=True, exist_ok=True)
    for p in sorted((proj / 'images').glob('s*.jpg')):
        if p.name.startswith('s') and p.stem[1:].isdigit():
            out = dest / p.name
            run([FF, '-y', '-loglevel', 'error', '-i', str(p),
                 '-vf', f'scale={W}:{H}:flags=lanczos', str(out)])
    # thumb
    th = proj / 'images' / 'thumb.jpg'
    if th.exists():
        run([FF, '-y', '-loglevel', 'error', '-i', str(th),
             '-vf', f'scale={W}:{H}:flags=lanczos', str(dest / 'thumb.jpg')])


def mont_one(name, cfg):
    proj = ROOT / name
    work = proj / '_mont'
    if work.exists():
        shutil.rmtree(work)
    work.mkdir()
    stills_1080(proj)
    voice_mp3 = cfg['voice']
    audio_end = probe_dur(voice_mp3)
    voice_wav = work / 'voice.wav'
    run([FF, '-y', '-loglevel', 'error', '-i', str(voice_mp3),
         '-ac', '1', '-ar', '48000', str(voice_wav)])
    times = json.loads((proj / 'times.json').read_text(encoding='utf-8'))
    spans = shot_spans(times, cfg['shots'], cfg['splits'], audio_end)
    print(name, 'audio', audio_end, 'spans', [(s, round(b - a, 3)) for s, a, b in spans],
          'sum', round(sum(b - a for _, a, b in spans), 3))

    # sfx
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
    # voice + sfx, sfx already leveled under voice by the renderer
    run([FF, '-y', '-loglevel', 'error', '-i', str(voice_wav), '-i', str(sfx_wav),
         '-filter_complex', '[0:a][1:a]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,alimiter=limit=0.95',
         '-ar', '48000', '-ac', '1', str(mixed)])

    clips_out = []
    live_total = freeze_total = 0.0
    timeline = {}
    shots_json = []
    for sid, start, end in spans:
        need = end - start
        src = proj / 'clips' / f'{sid}.mp4'
        dst = work / f'{sid}.mp4'
        live, frz = prepare_clip(src, dst, need)
        live_total += live
        freeze_total += frz
        clips_out.append(dst)
        timeline[sid] = [round(start, 4), round(need, 4)]
        shots_json.append({'id': sid, 'file': f'{sid}.jpg'})
    silent = work / 'silent.mp4'
    concat(clips_out, silent)
    # trim/pad silent to audio_end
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
    # baseline = silent picture + mixed audio, no logo/cta
    baseline_pre = work / 'baseline_pre.mp4'
    mix_av(silent, mixed, baseline_pre)
    baseline = work / 'baseline.mp4'
    loudnorm(baseline_pre, baseline)

    branded_v = work / 'branded_v.mp4'
    overlay_logo_cta(silent, logo, cta, audio_end, branded_v, also_baseline=None)
    branded_pre = work / 'branded_pre.mp4'
    mix_av(branded_v, mixed, branded_pre)
    final = OUT / f'{name}.mp4'
    loudnorm(branded_pre, final)

    (proj / 'timeline.json').write_text(json.dumps(timeline, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    (proj / 'shots.json').write_text(json.dumps(shots_json, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    # transparent layer for logocheck reel argv[4]
    trans = work / 'reel_layer.png'
    transparent_layer(trans)

    stats = {
        'name': name,
        'final': str(final),
        'duration': probe_dur(final),
        'planned_live': live_total,
        'planned_freeze': freeze_total,
        'baseline': str(baseline),
        'trans': str(trans),
        'logo': str(logo),
    }
    (work / 'stats.json').write_text(json.dumps(stats, indent=2) + '\n')
    print('wrote', final, 'dur', stats['duration'])
    return stats


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    names = sys.argv[1:] or list(REELS)
    all_stats = []
    for n in names:
        all_stats.append(mont_one(n, REELS[n]))
    (OUT / '_mont_stats.json').write_text(json.dumps(all_stats, indent=2) + '\n')


if __name__ == '__main__':
    main()
