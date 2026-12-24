# فهرس المشروع الآليّ — `mutafail-factory`

> ⛔ مولَّد آلياً بـ`tools/agents/gen_project_index.py` (سير عمل `project-index` عند الدفع إلى الفرع الرئيسيّ). لا تعدّله يدوياً.
> الحالة والخطة والعمل المفتوح في `docs/PROJECT_STATE.md` (يحدّثها الوكلاء في كل تغيير).

## البنية (عدد الملفات المتتبَّعة)
| المجلد | الملفات |
|---|---|
| `"ops/` | 1 |
| `.agents/` | 39 |
| `.github/` | 48 |
| `assets/` | 61 |
| `docs/` | 7 |
| `ops/` | 1022 |
| `payload/` | 9 |
| `skill/` | 19 |
| `thumbnails/` | 36 |
| `tools/` | 239 |

## سير العمل (45)
| الملف | الاسم | المحفّزات | الجدول (cron UTC) | المشغّل |
|---|---|---|---|---|
| `admin.yml` | مصنع المتفائل — تعديلاتُ ما بعد النشر | push, workflow_dispatch | — | ubuntu |
| `appeal-publish.yml` | مصنع المتفائل — رفع فيديو طلب إعادة النظر غير مدرج | push | — | ubuntu |
| `artifact-roundtrip.yml` | تحقق تشفير المخرجات السحابية | workflow_dispatch | — | ubuntu |
| `audit.yml` | مصنع المتفائل — تشريحُ الشوط بعد النشر | workflow_run | — | ubuntu |
| `badr-reels-listen.yml` | إصغاء ريلز بدر | push, workflow_dispatch | — | ubuntu |
| `cancel-run.yml` | مصنع المتفائل — إلغاء شوط خاطئ | workflow_dispatch, issues | — | ubuntu |
| `cancel-stuck.yml` | إيقاف شوطٍ عالق | push | — | ubuntu |
| `channel-branding.yml` | المتفائل — تطبيق الهوية المعتمدة | workflow_dispatch | — | ubuntu |
| `channel-stats.yml` | إحصاءات القناة — أضعف الريلزات بالأرقام | push, schedule, workflow_dispatch | 17 7 * * * | ubuntu |
| `daily-production.yml` | مصنع المتفائل — مشغّل الإنتاج اليومي | workflow_dispatch | — | ubuntu |
| `desc-admin.yml` | أوصاف القناة — قراءة واستبدال محروس | push | — | ubuntu |
| `export-amal4-prompts.yml` | Export amal-4 image prompts securely | push | — | ubuntu |
| `film.yml` | مصنع المتفائل — إنتاج حلقة | push, workflow_dispatch | — | ubuntu |
| `finalize-amal4.yml` | Finalize and dispatch amal-4 | push, workflow_dispatch | — | ubuntu |
| `finish.yml` | مصنع المتفائل — إتمامُ نشرٍ ناقص | push, workflow_dispatch | — | ubuntu |
| `inspect-amal4-layout.yml` | Inspect amal-4 encrypted checkpoint layout | push, workflow_dispatch | — | ubuntu |
| `inspect-listen-probe.yml` | مصنع المتفائل — تصنيف نتيجة مسبار الفحص | push, workflow_dispatch | — | ubuntu |
| `listen-model-probe.yml` | مصنع المتفائل — مسبار نموذج الفحص | push, workflow_dispatch | — | ubuntu |
| `logo.yml` | مصنع المتفائل — جلبُ شعار القناة | push, workflow_dispatch | — | ubuntu |
| `models-probe.yml` | فحص حصص النماذج | push, workflow_dispatch | — | ubuntu |
| `mushafak-gemini-sync.yml` | mushafak-gemini-sync | push, schedule, workflow_dispatch | 41 4 * * * | ubuntu |
| `oauth-migrate.yml` | ترحيل تفويض يوتيوب — إعادة تسمية الخانة القديمة إلى خانة الح | push, workflow_dispatch | — | ubuntu |
| `owner-dispatch.yml` | مصنع المتفائل — صوت مبكر موثّق | workflow_dispatch, issues | — | ubuntu |
| `policy-check.yml` | 🛡️ بوّابة المخالفات (إصدار) | workflow_dispatch | — | ubuntu |
| `policy-watch.yml` | 📜 مراقبة سياسات يوتيوب | workflow_dispatch | — | ubuntu |
| `prepublish-gates.yml` | بوّابات ما قبل النشر — فحصٌ بلا نشر | push | — | ubuntu |
| `project-index.yml` | project-index | push, workflow_dispatch | — | ubuntu |
| `pulse.yml` | مصنع المتفائل — نبضةُ اليقظة | workflow_dispatch | — | ubuntu |
| `quality-tests.yml` | اختبارات حراس الجودة والاستئناف | push, pull_request | — | ubuntu |
| `quota-probe.yml` | فحص حصّة الصوت — بلا توليدٍ يُذكر | push, workflow_dispatch | — | ubuntu |
| `resume-listen.yml` | مصنع المتفائل — استئناف الفحص والنشر | push, workflow_dispatch | — | ubuntu |
| `retry.yml` | مصنع المتفائل — حارسُ الإعادة | workflow_run | — | ubuntu |
| `sealed-publish.yml` | مصنع المتفائل — نشرُ حمولةٍ مختومةٍ من إصدار | push, workflow_dispatch | — | ubuntu |
| `selftest.yml` | فحصُ المحرّك — بلا رصيدٍ ولا حصّة | push | — | ubuntu |
| `series-promo-repair.yml` | فحص وإصلاح نهاية ريلز السلسلة | workflow_dispatch | — | ubuntu |
| `set-privacy.yml` | مصنع المتفائل — تغيير خصوصية فيديو منشور (بلا حذف) | push | — | ubuntu |
| `set-thumbs.yml` | مصنع المتفائل — استبدالُ مصغّراتِ أفلامٍ منشورة | push | — | ubuntu |
| `thumbnails-batch.yml` | رفع دفعة مصغرات القناة | workflow_dispatch | — | ubuntu |
| `unseal-fb.yml` | مصنع المتفائل — فضُّ ختمٍ لمسار فيسبوك | workflow_dispatch | — | ubuntu |
| `unseal-video.yml` | مصنع المتفائل — فضُّ ختمِ فيديو حلقة | workflow_dispatch | — | ubuntu |
| `voice-lab.yml` | مختبر الأصوات — اختيار أقوى صوتٍ وأجوده آلياً | push | — | ubuntu |
| `voice-sample.yml` | عيّنة الصوت — مقارنة بالأذن قبل توليد صوت الفيلم | push | — | ubuntu |
| `weekly-film.yml` | مصنع المتفائل — الفيلم الأسبوعي (سحابيّ كلّه) | push, workflow_dispatch | — | ubuntu |
| `x.yml` | اكس — الربط والنشر والمراقبة والتنظيف | push, workflow_dispatch | — | ubuntu |
| `yt-oauth.yml` | تجديد تفويض يوتيوب من الهاتف | push | — | ubuntu |

## المهارات (5) — `.agents/skills/` (و`.claude/skills/` روابط لها)
`arabic-digest-and-x` (مركزية) · `arabic-text-integrity` (مركزية) · `engineering-discipline` (مركزية) · `mutafail-factory` (مركزية) · `mwqwf-workflow` (مركزية)

## وثائق `docs/`
[`ASSET_UNIQUENESS.md`](ASSET_UNIQUENESS.md) · [`NOW.md`](NOW.md) · [`OWNER_AUDIT_2026-10-02.md`](OWNER_AUDIT_2026-10-02.md) · [`PROJECT_STATE.md`](PROJECT_STATE.md)
