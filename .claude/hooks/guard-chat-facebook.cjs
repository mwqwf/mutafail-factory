#!/usr/bin/env node
/**
 * حارس المحادثة — PreToolUse على رسائل الخيط.
 * أمر المالك 2026-12-24 (بعد تكرار الخطأ يومين): نسخ فيسبوك مكانها الأرشيف (إصدار المسوّدة <slug>-facebook)،
 * ولا يُرفق ملفها في المحادثة. الرسالة تحمل الرابط وحده.
 */
const FB_VIDEO = /(facebook|فيسبوك|(^|\/)fb_)[^]*\.(mp4|mov|webm)$/i;

let raw = '';
process.stdin.on('data', (c) => (raw += c));
process.stdin.on('end', () => {
  let files = [];
  try {
    files = (JSON.parse(raw).tool_input.attached_outputs || []).map((a) => String(a.ref || ''));
  } catch {
    process.exit(0);
  }
  const bad = files.filter((f) => FB_VIDEO.test(f));
  if (!bad.length) process.exit(0);
  process.stdout.write(JSON.stringify({
    hookSpecificOutput: {
      hookEventName: 'PreToolUse',
      permissionDecision: 'deny',
      permissionDecisionReason:
        'أمر المالك 2026-12-24: نسخ فيسبوك لا تُرسل في المحادثة.\n' +
        'ارفعها إلى أرشيفها: python3 tools/facebook_kit.py PROJECT FACEBOOK_DIR\n' +
        'ثم أرسل الرابط الذي يطبعه --verify وحده، بلا مرفقات.',
    },
  }));
});
