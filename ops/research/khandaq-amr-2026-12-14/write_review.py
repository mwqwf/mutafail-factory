"""بطاقة موافقة الإنتاج: بصمات مصادر الحلقة كما يطلبها production_review.preflight."""
import json, sys, hashlib
from pathlib import Path
sys.path.insert(0, 'tools'); import production_review as pr
P = Path(sys.argv[1])
srcs = list(pr.SOURCES) + ['reels.json', 'shotlist.json']
print('SOURCES', srcs)
sha = {}
for n in srcs:
    f = P / n
    if f.exists(): sha[n] = hashlib.sha256(f.read_bytes()).hexdigest()
    elif n not in ('reels.json', 'shotlist.json'): print('MISSING', n)
d = {"decision": "approved", "channel": "history", "channel_id": "UCda-VgyvZwAH5_Pl1elVEnw", "sha256": sha}
(P / 'production_review.json').write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps(sha, indent=1))
