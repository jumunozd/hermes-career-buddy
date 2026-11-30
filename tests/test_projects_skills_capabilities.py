"""The user, 2026-11-30: projects that help with the role go before Experience; Hermes framed as an AI-enabled
process improvement system in one line of at most 25 words (the bullet cap now covers project lines); Skills name
engineering capabilities, never AI products (Claude, Claude Code, Hermes Agent)."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from hcb import engine
from tests.test_cv_engine_v2 import content, fit

HERMES_LINE = ("Redesigned a repetitive administrative workflow with standardised processes, centralised data and "
               "human-supervised AI automation, cutting estimated manual time by 74%, over 10 hours per week.")
HERMES = {"name": "Hermes | AI-Enabled Process Improvement System", "tag": "Independent Project",
          "dates": "Nov 2026", "line": HERMES_LINE, "evidence": ["hermes_case"]}
CAPABILITY_SKILLS = [
    {"label": "Process & Operational Improvement",
     "terms": "Business process analysis | Process mapping (BPMN, UML) | Process standardisation"},
    {"label": "Data & Digital Capabilities", "terms": "Data analysis | Excel | AI-enabled process automation"}]


def probs(C, T, **rule):
    return engine.positioning_problems(C, T, rule)


class ProjectLineCap(unittest.TestCase):
    def test_hermes_line_fits_the_bullet_cap(self):
        self.assertLessEqual(len(HERMES_LINE.split()), fit.BULLET_MAX_WORDS)
        errs, _ = fit.check_scan(content(projects=[HERMES]))
        self.assertFalse([e for e in errs if "proyecto" in e], errs)

    def test_long_project_line_fails(self):
        long = dict(HERMES, line="Analysed and redesigned a repetitive administrative workflow, integrating process "
                                 "standardisation, centralised data management and AI-enabled automation with human "
                                 "oversight. Reduced estimated manual processing time by 74%, saving over 10 hours per week.")
        errs, _ = fit.check_scan(content(projects=[long]))
        self.assertTrue(any("proyecto" in e and "25" in e for e in errs), errs)


class SkillsAreCapabilities(unittest.TestCase):
    def test_ai_products_in_skills_fail(self):
        for terms in ("Claude | Claude Code | Hermes Agent", "Process mapping | ChatGPT", "Codex | Excel"):
            C = content(skills=[{"label": "AI tools", "terms": terms}])
            self.assertTrue(any("producto" in p for p in probs(C, {"ai_emphasis": "high"}, skills_no_products=True)),
                            terms)

    def test_capability_groups_pass(self):
        C = content(skills=CAPABILITY_SKILLS)
        self.assertEqual(probs(C, {"ai_emphasis": "high"}, skills_no_products=True, ai_emphasis_required=True), [])

    def test_low_emphasis_has_no_ai_term_in_any_skills_line(self):
        C = content(skills=CAPABILITY_SKILLS)
        p = probs(C, {"ai_emphasis": "low"}, ai_emphasis_required=True)
        self.assertTrue(any("ai_emphasis low" in x and "Data & Digital" in x for x in p), p)


class ProjectsBeforeExperience(unittest.TestCase):
    RULE = {"projects_first_when_relevant": True}

    def test_relevant_projects_after_experience_need_a_reason(self):
        C = content(projects=[HERMES], projects_position="after_experience")
        self.assertTrue(any("before_experience" in p for p in probs(C, {"ai_emphasis": "medium"}, **self.RULE)))
        self.assertEqual(probs(C, {"ai_emphasis": "medium", "projects_position_reason": "no project fits this ad"},
                               **self.RULE), [])

    def test_before_experience_passes_and_low_may_stay_after(self):
        before = content(projects=[HERMES], projects_position="before_experience")
        self.assertEqual(probs(before, {"ai_emphasis": "high"}, **self.RULE), [])
        after = content(projects=[HERMES], projects_position="after_experience")
        self.assertEqual(probs(after, {"ai_emphasis": "low"}, **self.RULE), [])


class HermesLineFromFacts(unittest.TestCase):
    """The approved Hermes name, tag and line are copied exactly from facts (evidence.yaml display fields)."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        (Path(self.tmp.name) / "facts").mkdir()
        (Path(self.tmp.name) / "facts" / "evidence.yaml").write_text(
            "evidence:\n  - id: hermes_case\n    role: null\n    status: verified\n"
            f"    project_name_display: \"{HERMES['name']}\"\n    project_tag_display: \"{HERMES['tag']}\"\n"
            f"    project_line_display: \"{HERMES_LINE}\"\n", encoding="utf-8")
        self.env = mock.patch.dict(os.environ, {"HCB_PRIVATE_DIR": self.tmp.name})
        self.env.start()

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def test_exact_copy_passes(self):
        C = content(projects=[dict(HERMES, line="**Redesigned** " + HERMES_LINE.split(" ", 1)[1])])
        self.assertEqual(probs(C, {}, project_lines_from_facts=True), [])

    def test_reworded_line_or_old_name_fails(self):
        for change in ({"line": HERMES_LINE.replace("human-supervised", "AI-powered")},
                       {"name": "Hermes | Intelligent Process Automation System"},
                       {"tag": "Personal project, in real use"}):
            C = content(projects=[dict(HERMES, **change)])
            self.assertTrue(any("Hermes" in p or "hermes_case" in p for p in probs(C, {}, project_lines_from_facts=True)),
                            change)


if __name__ == "__main__":
    unittest.main()
