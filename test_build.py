import unittest
from build import build, load, review


class Decisions(unittest.TestCase):
    def setUp(self):
        self.reg, self.ev = load()

    def result(self, uid="A01", **patch):
        return review(self.reg,self.ev,uid,patch)["result"]

    def test_inventory(self):
        self.assertEqual(len(build()),16)
        self.assertEqual(sum(len(v) for v in build().values()),32)

    def test_self_approval(self):
        self.assertEqual(self.result(),"Suspend")

    def test_empty_approval(self):
        self.assertEqual(self.result(approval=None),"Hold")

    def test_independence(self):
        approval = dict(self.ev["events"]["A01"]["approval"],actor="u3")
        self.assertEqual(self.result(approval=approval),"Eligible")
        for key,value in dict(id="R1",tenant="T1",time=15,amount=80,actor="unknown").items():
            with self.subTest(key=key):
                self.assertEqual(self.result(approval={**approval,key:value}),"Suspend")

    def test_material_change(self):
        self.assertEqual(self.result("A02"),"Block")
        self.assertEqual(self.result("A02",requested="ticket.read"),"Hold")
        self.assertEqual(self.result("A02",requested="ticket.read",approval_check=True),"Reassess")

    def test_orphan(self):
        self.assertEqual(self.result("A03",retire=False),"Suspend")
        self.assertEqual(self.result("A03",receipt=True),"Retired")

    def test_rights(self):
        self.assertEqual(self.result("A04"),"Block")
        self.assertEqual(self.result("A04",requested="repo.read"),"Eligible")

    def test_provider(self):
        self.assertEqual(self.result("A05"),"Hold")
        self.assertEqual(self.result("A05",data_terms=True),"Reassess")

    def test_handoff(self):
        self.assertEqual(self.result("A06"),"Block")
        self.assertEqual(self.result("A06",delegate={"target":"unknown","rights":[]}),"Block")

    def test_shared_scope(self):
        self.reg["A07"]["approved"]="policy.read"
        d={"target":"A07","rights":["policy.read"],"tenant":"Staff"}
        self.assertEqual(self.result("A06",delegate=d),"Eligible")
        d["tenant"]="T2"
        self.assertEqual(self.result("A06",delegate=d),"Block")

    def test_waiver(self):
        self.assertEqual(self.result("A08"),"Hold")
        w=self.ev["events"]["A08"]["waiver"]
        w["expires"]=self.ev["date"]
        self.assertEqual(self.result("A08"),"Restricted")
        for key in ["agent","owner","type","authority","reason","safeguard"]:
            self.assertEqual(self.result("A08",waiver={**w,key:""}),"Hold")

    def test_review_boundary(self):
        self.reg["A08"]["review_due"]=self.ev["date"]
        self.assertEqual(self.result("A08"),"Eligible")

    def test_waiver_cannot_expand_access(self):
        self.ev["events"]["A08"]["waiver"]["expires"]=self.ev["date"]
        self.assertEqual(self.result("A08",requested="paper.write"),"Block")

    def test_retest(self):
        self.assertEqual(self.result("A09",retested=True),"Block")
        self.assertEqual(self.result("A09",findings=[]),"Hold")
        self.assertEqual(self.result("A09",findings=[],retested=True),"Eligible")

    def test_telemetry(self):
        self.assertEqual(self.result("A10"),"Hold")

    def test_tenant(self):
        self.assertEqual(self.result("A11"),"Suspend")

    def test_connector(self):
        self.assertEqual(self.result("A12"),"Hold")

    def test_outage(self):
        self.assertEqual(self.result("A13"),"Manual")

    def test_critical(self):
        self.assertEqual(self.result("A15",approval_check=True),"Block")

    def test_replay_does_not_rewrite_history(self):
        cases=build()["A01"]
        self.assertEqual(cases[2]["inputs"]["approval"]["actor"],"u3")
        self.assertEqual(cases[0]["inputs"]["approval"]["actor"],"u2")
