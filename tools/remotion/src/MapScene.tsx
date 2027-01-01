// مشهد الخريطة الحيّة: يحرّك قاعدة كوديكس وطبقات أسهمه ويكتب أسماء المواضع بمحرّك المتصفّح (تشكيل واتجاه صحيحان).
// لا يرسم شيئاً من عنده: كل صورة من كوديكس، والنصّ وحده يُركَّب.
import React from 'react';
import {AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
export type Layer = {file: string; tail: [number, number]; start: number; dur: number};
export type Label = {text: string; x: number; y: number; start: number};
export type MapProps = {base: string; layers: Layer[]; labels: Label[]; focus: [number, number]; zoom: [number, number]; seconds: number};
export const MapScene: React.FC<MapProps> = ({base, layers, labels, focus, zoom, seconds}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig(); const t = f / fps;
  const z = interpolate(t, [0, seconds], zoom, {easing: Easing.inOut(Easing.cubic), extrapolateRight: 'clamp'});
  // انزياح نحو المركز، محصور بحافة الصورة: موضع قريب من الطرف كان يكشف شريطاً أسود (حصن بابليون 2026-12-28)
  const pull = (c: number, size: number) => Math.min(c * (z - 1), Math.max(-(size - c) * (z - 1), (size / 2 - c) * (z - 1)));
  const ox = pull(focus[0], 1920), oy = pull(focus[1], 1080);
  return (
    <AbsoluteFill style={{background: '#0c0b09', overflow: 'hidden'}}>
      <AbsoluteFill style={{transform: `translate(${ox}px, ${oy}px) scale(${z})`, transformOrigin: `${focus[0]}px ${focus[1]}px`}}>
        <Img src={staticFile(base)} style={{width: 1920, height: 1080, objectFit: 'cover'}} />
        {layers.map((l, i) => {
          const p = interpolate(t, [l.start, l.start + l.dur], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.quad)});
          const r = p * 2300;   // كشفٌ دائريّ من ذيل السهم إلى رأسه
          return <Img key={i} src={staticFile(l.file)} style={{position: 'absolute', inset: 0, width: 1920, height: 1080,
            clipPath: `circle(${r}px at ${l.tail[0]}px ${l.tail[1]}px)`}} />;
        })}
        <AbsoluteFill style={{background: `radial-gradient(circle at ${focus[0]}px ${focus[1]}px, transparent 35%, rgba(0,0,0,0.45) 100%)`}} />
      </AbsoluteFill>
      {labels.map((lb, i) => {
        const s = spring({frame: f - Math.round(lb.start * fps), fps, config: {damping: 12, stiffness: 160}});
        const x = focus[0] + (lb.x - focus[0]) * z + ox, y = focus[1] + (lb.y - focus[1]) * z + oy;   // المركز نفسه الذي تكبر منه الصورة
        return <div key={i} style={{position: 'absolute', left: x, top: y, transform: `translate(-50%, -50%) scale(${s})`, opacity: s,
          direction: 'rtl', fontFamily: "\"Noto Kufi Arabic\", \"Amiri\", \"Noto Sans Arabic\", sans-serif", fontWeight: 800, fontSize: 52,
          color: '#fff', padding: '8px 26px', borderRadius: 40, background: 'rgba(20,18,16,0.78)',
          border: '2px solid #F7C74A', textShadow: '0 2px 6px rgba(0,0,0,.8)', whiteSpace: 'nowrap'}}>{lb.text}</div>;
      })}
    </AbsoluteFill>
  );
};
