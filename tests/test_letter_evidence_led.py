"""Correction of bfcf8cb (the user, 2026-11-29, after the Chandler Macleod v11 documents): the Summary names the
employer the work is for (and the client when an agency recruits), and the letter is built from the ad's needs with
2-4 evidence-backed arguments. Its hard limit is one legible page, not a word count; length alone only warns."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from hcb import engine, naturalness, util
from tests.test_cv_engine_v2 import content

RULE = {"summary_breadth_first": True, "summary_names_employer": True}
BUILD = util.ROOT / "engine" / "build"

AGENCY_SUMMARY = ("Industrial Engineer with experience in business process improvement, systems change and reporting "
                  "across logistics, retail and Australian site operations. Brings this practical approach to "
                  "Chandler Macleod's Business Analyst Specialist assignment at Rio Tinto Bell Bay.")
DIRECT_SUMMARY = ("Industrial Engineer with experience in asset data, process improvement and reporting across "
                  "logistics, retail and Australian site operations. Ready to support TasNetworks' asset "
                  "information team with clear processes and reliable data.")

# a backed, specialist letter of ~330 words (seven paragraphs), more than the old 250-300 target
ARGS = [
    "I bring practical business improvement and project delivery experience to this Business Analyst role. My "
    "Industrial Engineering background is supported by logistics project management, operational systems work in "
    "Tasmania and onsite mine-services experience under strict safety rules.",
    "Identifying inefficiencies starts with the numbers. At a logistics business I noticed the nightly pricing tool "
    "missed dynamic prices, presented a written business case for an existing data service and saved approximately "
    "A$10,000 of allocated programming budget. I then managed the project end to end with the lead programmer.",
    "Clear process documentation connects the work with the people doing it. I defined team roles, gathered and "
    "documented their processes and used UML with the lead programmer on a centralised logistics database. I ran "
    "short daily stand-ups with five engineering interns so the work stayed visible and on track.",
    "Systems change only works when people use it. At a hotel I connected the management and payment systems and "
    "tested the integration before staff used it. Removing manual amount entry reduced point of sale typing errors "
    "to zero, and I trained around fifteen people in daily operations, five of them on the management system. "
    "On an active mine site I organised my own tasks with BPMN and introduced a signed daily log.",
    "Reporting has to return figures people can act on. I reworked product data so the hotel's reports returned "
    "usable numbers, and I built a weekly Excel report on sales, stock, costs, orders and margins for a business "
    "owner. I also designed an AI-enabled automation with human review that cut repetitive manual work.",
    "Safety and site discipline come with the work. On an active mine site I followed strict WHS, PPE and isolation "
    "protocols during twelve-hour shifts, organised my own tasks with BPMN and introduced a signed daily log and an "
    "onboarding guide for new starters.",
    "Based in Tasmania, I would welcome the opportunity to support practical improvements across your operational "
    "processes, systems and reporting. Thank you for considering my application.",
]


def words(paras):
    return sum(len(p.split()) for p in paras)


class SummaryNamesEmployer(unittest.TestCase):
    def probs(self, summary, T):
        return engine.positioning_problems(content(professional_summary=summary), T, RULE)

    def test_agency_with_client_passes(self):
        self.assertEqual(self.probs(AGENCY_SUMMARY, {"employer": "Rio Tinto", "agency": "Chandler Macleod"}), [])

    def test_agency_summary_must_name_the_client(self):
        only_agency = AGENCY_SUMMARY.replace(" at Rio Tinto Bell Bay", "")
        p = self.probs(only_agency, {"employer": "Rio Tinto", "agency": "Chandler Macleod"})
        self.assertTrue(any("Rio Tinto" in x for x in p), p)

    def test_direct_employer_passes_and_generic_fails(self):
        T = {"employer": "TasNetworks"}
        self.assertEqual(self.probs(DIRECT_SUMMARY, T), [])
        generic = DIRECT_SUMMARY.replace("TasNetworks' asset information team", "an asset information team")
        self.assertTrue(any("TasNetworks" in x for x in self.probs(generic, T)))

    def test_curly_apostrophe_and_case(self):
        s = DIRECT_SUMMARY.replace("TasNetworks'", "TASNETWORKS’")
        self.assertEqual(self.probs(s, {"employer": "TasNetworks"}), [])

    def test_employer_must_be_declared_or_undisclosed(self):
        self.assertTrue(any("employer" in x for x in self.probs(DIRECT_SUMMARY, {})))
        generic = DIRECT_SUMMARY.replace("TasNetworks' asset information team", "an asset information team")
        self.assertEqual(self.probs(generic, {"employer": "undisclosed"}), [])

    def test_breadth_first_still_applies(self):
        narrow = "Industrial Engineer from a Chilean logistics business. Brings this to TasNetworks."
        self.assertTrue(any("primera frase" in x for x in self.probs(narrow, {"employer": "TasNetworks"})))


class LetterLength(unittest.TestCase):
    def analyse(self, paras):
        return naturalness.analyse(content(letter={"paragraphs": [{"text": p} for p in paras]}))

    def test_backed_letter_over_300_words_passes(self):
        self.assertGreater(words(ARGS), 300)
        r = self.analyse(ARGS)
        self.assertEqual(r["fails"], [], r["fails"])
        self.assertFalse([w for w in r["warns"] if "words" in w], r["warns"])

    def test_long_letter_only_warns(self):
        long = ARGS[:-1] + ARGS[1:3] + ARGS[-1:]
        self.assertGreater(words(long), naturalness.LETTER_SOFT_MAX_WORDS)
        r = self.analyse(long)
        self.assertTrue(any("words" in w for w in r["warns"]), r["warns"])
        self.assertFalse([f for f in r["fails"] if "words" in f])

    def test_old_bans_survive(self):
        for p in ("I am ready to learn your approach to requirements workshops.",
                  "The role needs a clear connection between operational stakeholders and delivery teams.",
                  "I lack direct experience in requirements workshops."):
            self.assertTrue(self.analyse(ARGS[:-1] + [p] + ARGS[-1:])["fails"], p)


def _chrome():
    for c in (os.environ.get("HCB_CHROME"), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              shutil.which("chromium"), shutil.which("google-chrome")):
        if c and Path(c).exists():
            return c
    return None


MEASURE = r"""
import json, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import fit
p = fit.measure(Path(sys.argv[2]))
print(json.dumps({"pages": len(p), "used": p[0]["used"], "limit": fit.A4_PX - fit.SAFETY_PX}))
"""


@unittest.skipUnless(shutil.which("node") and (BUILD / "node_modules" / "js-yaml").exists() and _chrome(),
                     "letter render needs node and Chrome")
class LetterFitsOnePage(unittest.TestCase):
    """The page is the hard limit (fit.py fails a letter over one A4 page; the template's fonts and margins are
    fixed, so a long letter cannot be squeezed in)."""

    def measure(self, paras):
        env = dict(os.environ, HCB_PRIVATE_DIR=str((util.ROOT / "examples" / "candidate").resolve()))
        with tempfile.TemporaryDirectory() as tmp:
            C = json.loads((util.ROOT / "tests" / "golden" / "cv-demo-content.json").read_text(encoding="utf-8"))
            C["letter"] = {"date": "29 November 2026", "addressee": ["Recruitment Team", "Example Pty Ltd"],
                           "salutation": "Dear Recruitment Team,", "subject": "Business Analyst | REF-1",
                           "signoff": "Kind regards,", "signature": C.get("name", "Demo"),
                           "paragraphs": [{"text": p} for p in paras]}
            cpath = Path(tmp) / "content.json"
            cpath.write_text(json.dumps(C), encoding="utf-8")
            subprocess.run(["node", str(BUILD / "make-html.js"), str(cpath)], check=True, capture_output=True,
                           cwd=BUILD.parent, env=env)
            out = subprocess.run([engine.ENGINE_PY, "-c", MEASURE, str(BUILD), str(Path(tmp) / "cover-letter.html")],
                                 check=True, capture_output=True, text=True, cwd=BUILD.parent, env=env)
            return json.loads(out.stdout.strip().splitlines()[-1])

    def test_330_word_letter_fits(self):
        m = self.measure(ARGS)
        self.assertLessEqual(m["used"], m["limit"], m)

    def test_two_page_letter_fails_the_page_limit(self):
        m = self.measure(ARGS[:-1] * 3 + ARGS[-1:])
        self.assertGreater(m["used"], m["limit"], m)


if __name__ == "__main__":
    unittest.main()
