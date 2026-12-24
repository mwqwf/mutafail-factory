# -*- coding: utf-8 -*-
"""أمر جروك لريلز qisar: مقطع واحد لكل صورة يتحرك فيها جسد أو حدث. لا يُكتب إن غابت صورة واحدة من الطابور كله.

    python3 ops/research/qisar/grok.py <مجلد qisar في مستودع الصور> <مجلد العمل وفيه audio/>
المدة من توقيت الصوت الحقيقي: 6 ثوانٍ أو 10 (ما تتيحه الأداة)، والمجمّع يبطئ المقطع حتى 1.35 لا أكثر.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
import mkreel_short as m  # noqa: E402

SLUG = "qisar"
END = (". One continuous take, natural real-time speed, the action starts in the very first frame. Nobody and nothing new enters, every man keeps "
       "his back to the camera and never turns his head, no face is revealed, clothes and headwear stay the same, hands keep five fingers, "
       "no morphing, no shake, no cut, no text")
P = {
 "r01a": "nearly static camera; the man flinches and hops back half a step holding his foot, the campfire flickers, the scorpion scuttles a little across the sand with its tail raised",
 "r01b": "very slow push-in; the scorpion walks forward over the sand ripples, legs moving in natural sequence, tail held high, the distant campfire flickers",
 "r02a": "slow push-in; the hand presses firmly into the aching shoulder and rubs it once, the shoulder rises and falls with a heavy breath",
 "r03a": "slow push-in; the enormous cloud drifts and rolls slowly above the man, light pulses along its edges, his cloak stirs in the wind, he keeps shading his brow",
 "r03b": "slow forward drift; a wide curtain of heavy rain falls from the whole width of the single cloud, water rushes along the narrow channel toward the camera",
 "r03c": "slow follow; the farmer pulls the wooden spade through the wet soil and opens the way, bright water runs forward past his feet between the young palms",
 "r04b": "very slow push-in; the scale beam sways gently, the two pans rise and fall slightly and settle exactly level, the small smooth stone glows softly",
 "r05a": "slow follow; the bent man climbs the path away from the camera with heavy steps, the sack shifting on his back, the mountain stays still",
 "r05d": "slow push-in; the hands draw the tool along the inside of the wooden bowl and thin curls of wood peel off and fall, the coins stay still",
 "r06a": "slow push-in; the hand lifts the thorny branch off the ground and carries it aside out of the path, thorns stay sharp and unchanged",
 "r06d": "slow push-in; the hand closes around the broken stone, lifts it from the ground and carries it out of the frame",
 "r07a": "energetic; the man finishes the throw, the log flies away from him and splashes into the stormy sea, waves crash on the rocks, spray in the air, the cloak whips in the wind",
 "r07c": "slow push-in; the man in white bends, grips the log with both hands and lifts one end from the sand, small waves run up the shore",
 "r08a": "very slow push-in; the raised open hands tremble slightly, the clouds drift and the opening of light widens a little, sleeves stir in the wind",
 "r08d": "slow follow; the two men walk away side by side toward the sunrise, one hand resting on the other's shoulder, robes swaying with each step",
 "r09a": "slow push-in; the middle man presses his hand on his knee and rises halfway, then pauses, the other two stay seated, the lamp flame trembles",
 "r10a": "slow push-in; the man's hand reaches toward the phone, stops just above it and slowly pulls back, the window light shimmers",
 "r10d": "slow push-in; water keeps pouring from above over the hands and splashes into the stone basin, the hands rub together naturally, the small lamp flickers",
}
RULES = ("كل الصور جاهزة ومقبولة في raw/. حرّك كل صورة بأمرها حرفياً بالمدة المكتوبة في seconds، عمودياً 9:16 بأعلى دقة متاحة، بلا صوت. "
         "احفظ المقطع باسمه في qisar/clips_src/ وادفع إلى main كل 4 مقاطع. لا تلمس أي ملف أو مجلد آخر. افحص 10 إطارات من كل مقطع بعينك، وأعد ما فيه: "
         "وجه ظاهر أو التفات رأس، أو امرأة أو ما يوهمها، أو شخص جديد، أو تبدل لباس، أو تشوه يد أو أداة، أو كتابة، أو صليب، أو دم. "
         "محاولتان لكل مقطع على الأكثر ثم اذكره في التقرير، وإن رفضت الأداة أمراً فخفف لفظه وأعد. حين لا يبقى ناقص غيّر status إلى done، "
         "واكتب في كل الأحوال qisar/_grok_report.txt (ما أُنجز وما أُعيد ولماذا وما تعذر).")


def main(media, work):
    media, load = Path(media), lambda n: json.loads((HERE / n).read_text(encoding="utf-8"))
    queue = load("queue_items.json")
    gone = [q["deliver"] for q in queue if not (media / q["deliver"]).exists()]
    if gone:
        raise SystemExit("⛔ لا يُكتب أمر التحريك قبل حضور كل الصور. الغائب: " + "، ".join(gone))
    assert {Path(q["file"]).stem for q in queue if q["motion"] == "grok"} == set(P)
    blocks, spans = {b["id"]: b for b in load("blocks.json")}, {}
    for r in load("reels.json"):
        for i, s, e in m.timeline(r, blocks, Path(work))[0]["spans"]:
            spans[i] = max(spans.get(i, 0), e - s)
    items = [dict(clip=f"clips_src/{k}.mp4", image=f"raw/{k}.jpg", seconds=6 if spans[k] <= 6 * 1.3 else 10, prompt=v + END) for k, v in P.items()]
    job = dict(status="pending", film=SLUG, tool="Grok GenerateVideo", count=len(items), rules=RULES, items=items)
    (media / "grok_job.json").write_text(json.dumps(job, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(items), "مقطعاً؛ ثوانٍ:", sum(i["seconds"] for i in items), {k: round(spans[k], 1) for k in P})


if __name__ == "__main__":
    main(*sys.argv[1:3])
