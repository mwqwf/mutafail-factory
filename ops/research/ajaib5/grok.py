# -*- coding: utf-8 -*-
"""أمر جروك لخمسة مقاطع فقط (حقل WHY في build.py يذكر سبب كل واحد). بأداة ops/research/qisar/grok.py نفسها.

    python3 ops/research/ajaib5/grok.py <مجلد ajaib5 في مستودع الصور> <مجلد العمل وفيه audio/>
الصور من images/ (منقّحة ومكبّرة) لا من raw/.
"""
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("qisar_grok", HERE.parent / "qisar" / "grok.py")
g = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(g)

g.HERE, g.SLUG = HERE, "ajaib5"
BACK = "every man keeps his back to the camera from first to last frame and never turns his head"
LION = "the lion keeps one head, four legs and a closed mouth, stays gentle and never bites or paws"
g.P = {
 "e01k": f"triumphant; the ship surges forward away from the camera through the open gate, the sail swells and strains, white spray bursts on both sides of the hull, the men on the walls wave their raised arms; the sail stays one plain blank sail, the towers and gates stay still; {BACK}",
 "e02a": f"breathtaking and very slow; the lion moves its nose along the man's shoulder and sleeve sniffing him, its nostrils and whiskers twitch, its mane stirs with each breath, its tail sways once; the man sits perfectly still and unhurt; dust floats in the sunbeam; {LION}; {BACK}",
 "e02f": f"tense; the lion walks slowly and steadily toward the seated man with heavy natural steps, shoulders rolling, dust rising around its paws, and stops a few steps before it reaches him; torches flicker; the man does not move at all; {LION}; {BACK}",
 "e03a": "majestic; the lioness walks straight toward the camera with calm natural steps, the living cub hangs relaxed and safe from her mouth and swings gently, the maned lion walks beside her, the two lions behind follow; dust glows; every lion keeps four legs and one head, the cub is never dropped or hurt; nobody appears",
 "e03j": "the wolf trots forward out of the reeds with natural steps, the living pup hangs relaxed and safe from its mouth and swings gently, dew sprays from the grass, mist drifts; the wolf keeps four legs, the pup is never dropped or hurt; nobody appears",
}
g.RULES = (g.RULES.replace("qisar/", "ajaib5/").replace("في raw/", "في images/").replace("كل 4 مقاطع", "بعد كل مقطع")
           .replace("أو كتابة،", "أو كتابة، أو حيوان بقوائم أو رأس زائد أو يعض أو يؤذي أو يسقط صغيره، أو حركة ضعيفة تكاد الصورة معها تثبت،"))

if __name__ == "__main__":
    media = Path(sys.argv[1])
    g.main(*sys.argv[1:3])
    p = media / "grok_job.json"
    job = json.loads(p.read_text(encoding="utf-8"))
    for i in job["items"]:
        i["image"] = i["image"].replace("raw/", "images/")
        assert (media / i["image"]).exists(), i["image"]
    p.write_text(json.dumps(job, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
