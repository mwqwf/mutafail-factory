import re
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import state_from_master as S

WF = HERE.parent / ".github" / "workflows"


class StateFromMaster(unittest.TestCase):
    def test_master_wins_and_branch_only_film_is_kept(self):
        master = {"v": 2, "films": [{"video_id": "a", "title": "جديد"}]}
        branch = {"v": 1, "films": [{"video_id": "a", "title": "قديم"}, {"video_id": "b"}]}
        self.assertEqual(S.union(master, branch), {"v": 2, "films": [{"video_id": "a", "title": "جديد"}, {"video_id": "b"}]})

    def test_both_stages_read_the_same_state_then_accept_or_rerun_the_gate(self):
        for name in ("weekly-film.yml", "sealed-publish.yml"):
            text = (WF / name).read_text(encoding="utf-8")
            state = text.index("python tools/state_from_master.py")
            gate = re.search(r"preproduction_gate\.py --require proj \|\| python tools/preproduction_gate\.py proj", text)
            self.assertIsNotNone(gate, name)
            self.assertLess(state, gate.start(), name)
            self.assertNotIn("git checkout origin/master -- ops/state/", text, name)


if __name__ == "__main__":
    unittest.main()
