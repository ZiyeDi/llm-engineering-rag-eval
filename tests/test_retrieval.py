from pathlib import Path
import unittest

from chiprag.agent import EngineeringRagAgent


ROOT = Path(__file__).resolve().parents[1]


class RetrievalTests(unittest.TestCase):
    def test_qnc_query_retrieves_qnc_source(self) -> None:
        agent = EngineeringRagAgent(ROOT / "corpus")
        trace = agent.answer("Which project produces theta-gamma rhythm generation?")
        self.assertTrue(trace.citations)
        self.assertEqual(trace.citations[0].split("#")[0], "qnc.md")

    def test_ai_chip_query_retrieves_skill_source(self) -> None:
        agent = EngineeringRagAgent(ROOT / "corpus")
        trace = agent.answer("What shows AI chip software-hardware co-design experience?")
        cited_sources = {citation.split("#")[0] for citation in trace.citations}
        self.assertIn("ai-chip-skills.md", cited_sources)
        self.assertIn("SPICE", trace.answer)


if __name__ == "__main__":
    unittest.main()

