# طابور فيلم الخندق — عمرو بن عبد ود وعلي بن أبي طالب (2026-12-14)

**لا يبدأ إلا بأمر المالك.** الحزمة في `proj/` تجتاز `tools/preproduction_gate.py` كاملة، ومنها الحارس الجديد
`tools/queue_contract_guard.py`.

## ما في الحزمة
- `script.md` و`blocks.json`: السيناريو مشكولًا (109 كتلة، نحو 7 دقائق)، وكل كلام مأثور برقم دعوى في `claims.json`.
- `queue_items.json`: 52 صورة، لكل واحدة أمر مفحوص ومقاس نهائي 3344×1882 (الأصل 1672×941 مكبّرًا ×2 بـReal-ESRGAN) وشرط قبول (`accept`): ما يجب أن يظهر، وما يُمنع،
  وبنود المراجعة اليدوية، وثلاث محاولات ثم تُغيَّر اللقطة، وحد حدة 120، والجودة للتلفاز: تكبير ذكي ×2 مسجّل في `upscale`، والتمطيط العادي ممنوع.
- `routed_assets.json`: ثلاث خرائط وبطاقة مقارنة تُرسم بأدوات المصنع لا بمولّد.
- `thumbs.json`: ثلاث مصغرات بأمر ChatGPT لكل واحدة، وصورة مصدرها من الطابور، ودليل نجاحها من وصفة القناة.
- `titles.json`: ثلاثة عناوين.

## الدفع (بعد أمر المالك فقط)
```
UNFREEZE_CODEX=1 python3 tools/codex_queue.py write <مستودع_الصور> khandaq-amr ops/research/khandaq-amr-2026-12-14/proj/queue_items.json --proj ops/research/khandaq-amr-2026-12-14/proj
```
يرفض الأمر أي صورة بلا `accept`، ويرفض الحلقة إن لم تجتز حارس عقد الطابور. وبعد التوليد:
`python3 tools/image_prompts.py gate <proj> images/*.jpg` مع `image_review.json` لكل صورة.
