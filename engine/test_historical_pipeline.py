"""Synthetic source files only. Exercise real landscape PDF parsing and ATG normalization."""
import copy
import csv
import sqlite3
import subprocess
import tempfile
import unittest
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import patch

import fitz

import historical_pipeline as pipeline
from historical_sources import decode, digest, encode, prepare_results
from parse_program import MONTHS
from program_index import CDN, SPORTAPP, Index, file_id, read_index, scan
from test_pdf_atg_backtest import fixture


def write(root, name, raw):
    (root / name).write_bytes(raw)
    return dict(file=name, sha256=digest(raw))


def make_card(when, track, races, extra_history=False):
    with fitz.open() as pdf:
        for n in races:
            page = pdf.new_page(width=842, height=595)
            header = f"{track} måndag den {when.day} {MONTHS[when.month-1]} {when.year}."
            rows = [(8, 0, header), (22, 10, str(n)), (2, 58, "2140 m Auto")]
            for i in range(1, 4):
                y = 79 + (i-1)*65
                rows.extend([(10, y, f"H{i}"), (138, y, f"2140:{i}"), (366, y, "100.000"),
                             (9, y+19, str(i)), (32, y+46, "Kusk"), (167, y+19, "Test"),
                             (222, y+19, "Hd"), (241, y+19, "1/"), (250, y+19, "1-1"),
                             (278, y+19, "2140"), (313, y+19, "2"), (321, y+19, "15,0 a"),
                             (385, y+19, "35'")])
                if extra_history:
                    rows.extend([(167,y+28,"Test"),(222,y+28,"Hd"),(241,y+28,"2/"),
                                 (250,y+28,"1-2"),(278,y+28,"2140"),(313,y+28,str(i)),
                                 (321,y+28,"15,2 a"),(385,y+28,"35'")])
            for x, y, text in rows:
                page.insert_text((x, y+4.3), text, fontsize=4)
        return pdf.tobytes()


class Tests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.db = self.root / "private.sqlite"
        self.path = self.root / "manifest.json"
        self.events = []
        self.rows = []
        self.authority = None
        self.add_event(1)

    def add_event(self, pid, races=(4,)):
        when = date(2024, 3, 1) + timedelta(days=pid)
        track = "Test"
        card = write(self.root, f"{pid}.pdf", make_card(when, track, races))
        day = when.isoformat()
        self.rows.append([day, track, SPORTAPP + f"ts{pid}/results/all", card["sha256"]])
        game = fixture()[2]
        game["id"] = f"V64_{day}_1_4"
        race = game["races"][0]
        game["races"] = [dict(copy.deepcopy(race), date=day, number=n, id=f"r{pid}_{n}")
                         for n in races]
        result = write(self.root, f"{pid}.json", encode(game))
        for spec in (card, result):
            spec.update(source="synthetic", permission_reference="self-created",
                        retrieved_at="2025-01-01T10:00:00Z")
        self.events.append(dict(id=str(pid), date=day, track=track, races=list(races),
                                as_of=(when-timedelta(days=1)).isoformat(), program=card, atg=result))

    def sign(self, e, captured, **overrides):
        if not self.authority:
            self.authority = self.root / "public.pem"
            subprocess.run(["openssl", "genrsa", "-out", "private.pem", "2048"],
                           cwd=self.root, capture_output=True, check=True)
            subprocess.run(["openssl", "rsa", "-in", "private.pem", "-pubout", "-out", "public.pem"],
                           cwd=self.root, capture_output=True, check=True)
        receipt = dict(kind="trav-program-capture-v1", url=CDN + e["program"]["file"],
                       sha256=e["program"]["sha256"], captured_at=captured)
        raw = encode(dict(receipt, **overrides))
        signature = subprocess.run(["openssl", "dgst", "-sha256", "-sign", "private.pem"],
                                   cwd=self.root, input=raw, capture_output=True, check=True).stdout
        proof = write(self.root, e["id"]+".receipt", raw)
        sig = write(self.root, e["id"]+".sig", signature)
        e["capture"] = dict(proof, signature=sig["file"], signature_sha256=sig["sha256"])

    def execute(self):
        index = self.root / "links.csv"
        with index.open("w", newline="", encoding="utf-8") as file:
            csv.writer(file).writerows([["date", "track", "url", "sha256"], *self.rows])
        self.path.write_bytes(encode(dict(index=dict(file=index.name, sha256=digest(index.read_bytes())),
                                          events=self.events)))
        return pipeline.run(self.path, self.db, self.authority)

    def query(self, sql):
        with closing(sqlite3.connect(self.db)) as db:
            return db.execute(sql).fetchall()

    def test_isolation(self):
        self.events.append(self.events[0])
        r = self.execute()
        self.assertEqual((r["duplicates"], r["matched_result_races"], r["remaining"]), (1, 1, 500))
        p = decode(self.query("SELECT payload FROM programs")[0][0])
        self.assertNotIn("winner", str(p))
        self.assertNotIn("statistics", str(p))
        self.assertEqual(p["timing"]["status"], "unverified")
        self.assertEqual(len(p["model_input"]["races"][0]["entrants"]), 3)
        result = decode(self.query("SELECT payload FROM results")[0][0])
        self.assertEqual(result["outcomes"]["races"][0]["actual_starters"], 2)

    def test_scan(self):
        (self.root / "2.pdf").write_bytes(b"bad")
        target = self.root / "index.csv"
        r = scan(self.root, target)
        self.assertEqual((r["indexed"], len(r["errors"])), (1, 1))
        self.assertEqual(read_index(target).lookup("2024-03-02", " TEST ")["file_id"], "1")

    def test_directory_lookup_without_manual_file_id(self):
        spec = self.events[0]["program"]
        del spec["sha256"], spec["file"]
        spec["directory"] = "."
        self.assertEqual(self.execute()["matched_result_races"], 1)
        with closing(sqlite3.connect(self.db)) as db:
            db.execute("UPDATE programs SET payload=?", (b"damaged",))
            db.commit()
        self.assertEqual(self.execute()["failed_events"], 1)

    def test_bad_index_checksum(self):
        self.execute()
        (self.root / "links.csv").write_bytes(b"edited")
        with self.assertRaisesRegex(ValueError, "checksum"):
            pipeline.run(self.path, self.db)

    def test_null_index_checksum_and_duplicate_json_fields(self):
        self.execute()
        doc = decode(self.path.read_bytes())
        doc["index"]["sha256"] = None
        self.path.write_bytes(encode(doc))
        with self.assertRaisesRegex(ValueError, "checksum"):
            pipeline.run(self.path, self.db)
        with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
            decode(b'{"id":1,"id":2}')

    def test_tampered_result_and_no_trusted_key(self):
        self.add_event(2)
        self.sign(self.events[1], "2024-02-01T10:00:00Z")
        self.authority = None
        (self.root / "1.json").write_bytes(b"edited")
        self.assertEqual(self.execute()["failed_events"], 2)
        self.assertEqual(self.query("SELECT stage, error FROM failures ORDER BY id"),
                         [("atg", "checksum mismatch"), ("capture", "capture needs external trust key")])

    def test_links(self):
        self.assertEqual(file_id(SPORTAPP + "ts123/startlist/5"), "123")
        self.assertEqual(file_id(CDN + "123.pdf#page=1"), "123")
        for bad in (CDN+"../1.pdf", CDN+"1.pdf.exe", CDN.replace("startlists", "racecards")+"2.pdf",
                    "https://cdn.travsport.se.example.com/startlists/trot/sport/1.pdf"):
            with self.assertRaises(ValueError):
                file_id(bad)
        row = dict(date="2024-05-01", track="Åby", url=CDN+"1.pdf")
        self.assertEqual(Index([row]).lookup(row["date"], "A\u030aby")["file_id"], "1")
        for change in (dict(url=CDN+"2.pdf"), dict(track="Aby")):
            with self.assertRaises(ValueError):
                Index([row, dict(row, **change)])

    def test_cutoff_and_signed_proof(self):
        self.add_event(2)
        self.sign(self.events[0], "2024-03-01T22:59:59Z")
        self.sign(self.events[1], "2024-03-02T23:00:00Z")
        r = self.execute()
        self.assertEqual((r["attested_with_results"], r["remaining"]), (1, 499))
        self.assertEqual(self.execute()["resumed_events"], 2)

    def test_untrusted_or_misbound_capture(self):
        for i in range(2, 5):
            self.add_event(i)
        for e, change in zip(self.events, [dict(sha256="0"*64), dict(url=CDN+"9.pdf"),
                                            dict(captured_at="2024-01-01T01:00:00"), {}]):
            self.sign(e, "2024-01-01T01:00:00Z", **change)
        p = self.events[-1]["capture"]
        p["signature_sha256"] = write(self.root, p["signature"], b"invalid")["sha256"]
        self.assertEqual(self.execute()["failed_events"], 4)
        self.assertEqual(self.query("SELECT DISTINCT stage FROM failures"), [("capture",)])

    def test_no_result(self):
        del self.events[0]["atg"]
        self.assertEqual(self.execute()["program_races"], 1)
        self.assertEqual(self.query("SELECT * FROM results"), [])

    def test_corruption_and_repair(self):
        self.add_event(2)
        pdf = self.root / "1.pdf"
        original = pdf.read_bytes()
        pdf.write_bytes(b"changed")
        self.assertEqual(self.execute()["failed_events"], 1)
        pdf.write_bytes(original)
        self.assertEqual(self.execute()["resumed_events"], 1)
        pdf.write_bytes(b"changed again")
        self.assertEqual(self.execute()["matched_result_races"], 1)
        self.assertEqual(self.query("SELECT state FROM batch"), [("incomplete",)])

    def test_interrupt_resume(self):
        self.add_event(2)
        original = pipeline.prepare_results
        def stop(raw, event, card):
            if event["id"] == "2":
                raise KeyboardInterrupt
            return original(raw, event, card)
        with patch.object(pipeline, "prepare_results", stop), self.assertRaises(KeyboardInterrupt):
            self.execute()
        self.assertEqual(self.query("SELECT state FROM batch"), [("running",)])
        self.assertEqual(self.query("SELECT id FROM programs"), [("1",)])
        r = self.execute()
        self.assertEqual((r["resumed_events"], r["matched_result_races"]), (1, 2))

    def test_conflicts_and_manifest_change(self):
        self.execute()
        self.events[0]["as_of"] = "2024-02-28"
        with self.assertRaises(ValueError):
            self.execute()
        self.events.append(dict(self.events[0], id="other"))
        with self.assertRaises(ValueError):
            self.execute()

    def test_atg_identity_and_rollback(self):
        self.add_event(2)
        self.add_event(3)
        for i in (2, 3):
            spec = self.events[i-1]["atg"]
            game = decode((self.root / spec["file"]).read_bytes())
            if i == 2:
                game["races"][0]["id"] = "r1_4"
            else:
                game["races"][0]["starts"][0]["horse"]["name"] = "Other"
            spec.update(write(self.root, spec["file"], encode(game)))
        self.assertEqual(self.execute()["failed_events"], 2)
        self.assertEqual(self.query("SELECT id FROM programs"), [("1",)])
        self.assertEqual(self.query("SELECT id FROM results"), [("1",)])

    def test_wrong_header_or_permission(self):
        self.add_event(2)
        self.rows[0][1] = self.events[0]["track"] = "Other"
        self.events[1]["program"]["permission_reference"] = " "
        self.assertEqual(self.execute()["failed_events"], 2)

    def test_500_synthetic_races(self):
        # 64 separate cards, no implied licence, population or accuracy claim.
        for i in range(2, 64):
            self.add_event(i, range(1, 9))
        self.add_event(64, (1, 2, 3))
        for event in self.events:
            self.sign(event, event["as_of"] + "T12:00:00Z")
        report = self.execute()
        self.assertEqual(report["failed_events"], 0)
        self.assertEqual(report["attested_with_results"], 500)
        self.assertEqual(report["remaining"], 0)
        self.assertEqual(self.query("SELECT COUNT(*) FROM races"), [(500,)])
        self.assertFalse(report["eligible_for_calibration"])
        again = self.execute()
        self.assertEqual(again["resumed_events"], 64)
        self.assertEqual(again["attested_with_results"], 500)

    def test_country_suffix_shared_matcher(self):
        day0=self.events[0]["date"]
        card,_,game=fixture()
        event=self.events[0]
        card["races"][0]["entrants"][0]["name"]="H1* (US)"
        game["id"]="V64_"+day0+"_1_4"
        race=game["races"][0]
        race["date"]=day0
        horse=race["starts"][0]["horse"]
        horse["nationality"]="US"
        raw=encode(game)
        event["atg"]["sha256"]=digest(raw)
        self.assertEqual(len(prepare_results(raw,event,card)["outcomes"]["races"]),1)
        horse["nationality"]="FR"
        raw=encode(game)
        event["atg"]["sha256"]=digest(raw)
        with self.assertRaisesRegex(ValueError,"field mismatch"):
            prepare_results(raw,event,card)
