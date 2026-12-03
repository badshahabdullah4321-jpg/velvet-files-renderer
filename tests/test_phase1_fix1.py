import hashlib
import tempfile
import unittest
from pathlib import Path
import pipeline.factory_line as factory_line
from pipeline.factory_line import assembly_is_valid
from pipeline.preflight_dialogue import dialogue_bodies, repair_text, step9_word_count

class PreflightRepairTests(unittest.TestCase):
    def test_inserts_heading_after_metadata_without_changing_spoken_words(self):
        source = (
            "# Clip 03\n\n**Cast:** Ada, Ben\n\n"
            "**Ada:** The sealed file remains missing.\n"
            "**Ben:** Then preserve the original ledger.\n"
        )
        before_bodies = dialogue_bodies(source)
        before_words = step9_word_count(source)
        repaired, changed = repair_text(source)
        self.assertTrue(changed)
        self.assertIn("**Cast:** Ada, Ben\n\n## Dialogue\n\n**Ada:**", repaired)
        self.assertEqual(before_bodies, dialogue_bodies(repaired))
        self.assertEqual(before_words, step9_word_count(repaired))

    def test_existing_heading_is_idempotent(self):
        source = "# Clip\n\n## Dialogue\n\n**Ada:** Keep the evidence.\n"
        repaired, changed = repair_text(source)
        self.assertFalse(changed)
        self.assertEqual(source, repaired)

    def test_no_turn_fails_closed(self):
        with self.assertRaises(ValueError):
            repair_text("# Clip\n\nNo speaker turns here.\n")

class ReusableEpisodeRoutingTests(unittest.TestCase):
    def test_episode_argument_routes_inputs_and_outputs_by_episode(self):
        original = factory_line.EPISODE_ID
        try:
            factory_line.EPISODE_ID = "S1E06"
            paths = factory_line.clip_paths(4)
            self.assertEqual(paths["source"], Path("scripts/s1e06/clip-04-dialogue.txt"))
            self.assertEqual(paths["root"], Path("output/s1e06/clip-04"))
        finally:
            factory_line.EPISODE_ID = original

class AssemblySchemaTests(unittest.TestCase):
    def test_real_matching_episode_output_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            episode = Path(tmp) / "episode.mp4"
            episode.write_bytes(b"test-mp4-bytes")
            digest = hashlib.sha256(episode.read_bytes()).hexdigest()
            records = [{
                "validation": "PASS_METADATA; FINAL_QC_HOLD",
                "episode_result": {"episode_mp4": str(episode), "sha256": digest}
            }]
            self.assertTrue(assembly_is_valid(records))

    def test_missing_assembled_output_fails_closed(self):
        self.assertFalse(assembly_is_valid([]))
        self.assertFalse(assembly_is_valid([{"validation": "HOLD"}]))
        self.assertFalse(assembly_is_valid([{
            "validation": "PASS_METADATA; FINAL_QC_HOLD",
            "episode_result": {"episode_mp4": "/missing/episode.mp4", "sha256": "bad"}
        }]))

    def test_existing_episode_with_mismatched_sha_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            episode = Path(tmp) / "episode.mp4"
            episode.write_bytes(b"real-file-but-wrong-recorded-hash")
            records = [{
                "validation": "PASS_METADATA; FINAL_QC_HOLD",
                "episode_result": {"episode_mp4": str(episode), "sha256": "0" * 64}
            }]
            self.assertFalse(assembly_is_valid(records))

if __name__ == "__main__":
    unittest.main()
