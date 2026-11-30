"""The user, 2026-11-30: three priorities for the search, in this order: Process Improvement (very high), Engineering
Project Support (high), Project Engineer (moderate-high). The catalogue gains plain Business Analyst, the
automation and consulting titles, a project controls family and junior / site Project Engineer."""
import unittest

from hcb import targets


class Priorities(unittest.TestCase):
    def group(self, title):
        return targets.match_title(title)["group"]

    def test_business_analyst_roles_are_group_a(self):
        for t in ("Business Analyst", "Business Analyst Specialist", "Process Automation Analyst",
                  "Digital Transformation Analyst", "Business Improvement Consultant", "Process Improvement Specialist"):
            self.assertEqual(self.group(t), "A", t)

    def test_project_controls_are_group_c(self):
        for t in ("Project Controls Officer", "Project Controls Analyst", "Cost Controller", "Project Planner",
                  "Project Scheduler"):
            self.assertEqual(self.group(t), "C", t)

    def test_document_control_only_on_engineering_or_projects(self):
        self.assertEqual(self.group("Engineering Document Controller"), "D")
        self.assertEqual(self.group("Project Document Controller"), "D")
        self.assertIsNone(self.group("Document Controller"))

    def test_project_engineer_doors(self):
        for t in ("Junior Project Engineer", "Site Project Engineer", "Assistant Project Engineer"):
            self.assertEqual(self.group(t), "B", t)

    def test_other_disciplines_still_dropped(self):
        for t in ("Specialist Geotechnical Engineer", "Digital Electrical Engineer", "Lean Civil Engineer",
                  "Site Civil Engineer"):
            self.assertFalse(targets.triage(t, "Launceston TAS")["read_detail"], t)

    def test_seniority_still_excluded(self):
        self.assertFalse(targets.triage("Senior Business Analyst", "Launceston TAS")["read_detail"])
        self.assertFalse(targets.triage("Lead Project Controls Analyst", "Hobart TAS")["read_detail"])

    def test_starter_queries_follow_the_priority_order(self):
        top = targets.catalogue()["top12_initial_queries"]
        self.assertEqual(len(top), 12)
        self.assertEqual(top[:3], ["Business Analyst", "Process Improvement Analyst", "Continuous Improvement Officer"])
        self.assertLess(top.index("Project Controls Officer"), top.index("Project Engineer"))
        for t in top:
            self.assertIsNotNone(self.group(t), t)


class CrossIndustryTitles(unittest.TestCase):
    """The user, 2026-11-30 (small version of the Job Hunter strategy text): titles valid in every industry."""

    def test_new_titles_match(self):
        for t, g in (("Continuous Improvement Engineer", "A"), ("Business Systems Officer", "A"),
                     ("Business Transformation Analyst", "A"), ("Digital Transformation Officer", "A"),
                     ("Engineering Project Support Officer", "C"), ("Business Performance Analyst", "A"),
                     ("Operational Reporting Analyst", "A"), ("Asset Information Officer", "A")):
            self.assertEqual(targets.match_title(t)["group"], g, t)

    def test_bare_performance_analyst_is_not_a_target(self):
        self.assertIsNone(targets.match_title("Sports Performance Analyst")["group"])

    def test_other_disciplines_still_dropped(self):
        for t in ("Structural Reporting Engineer", "Civil Transformation Engineer", "Electrical Information Engineer"):
            self.assertFalse(targets.triage(t, "Hobart TAS")["read_detail"], t)


if __name__ == "__main__":
    unittest.main()
