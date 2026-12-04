import unittest

from pipeline.assemble_s1e01 import (
    AssemblyError, format_timestamp, offset_srt, parse_srt, parse_timestamp,
)


class SubtitleTimecodeTests(unittest.TestCase):
    def test_timestamp_round_trip(self):
        value = 3723.456
        self.assertAlmostEqual(parse_timestamp(format_timestamp(value)), value, places=3)

    def test_parse_srt_multiple_lines(self):
        cues = parse_srt(
            "1\n00:00:00,000 --> 00:00:01,250\nFirst line\nSecond line\n\n"
            "2\n00:00:01,300 --> 00:00:02,000\nNext cue\n"
        )
        self.assertEqual(len(cues), 2)
        self.assertEqual(cues[0][2], "First line\nSecond line")
        self.assertEqual(cues[1][0], 1.3)

    def test_offset_preserves_cue_text_and_moves_time(self):
        cues = [(0.5, 1.25, "Evidence first.")]
        result = offset_srt(cues, 120.0, 3.0)
        self.assertIn("00:02:00,500 --> 00:02:01,250", result[0])
        self.assertTrue(result[0].endswith("Evidence first."))

    def test_subtitle_beyond_clip_fails_closed(self):
        with self.assertRaises(AssemblyError):
            offset_srt([(1.0, 4.0, "Too long")], 0, 3.0)

    def test_empty_or_malformed_srt_fails_closed(self):
        with self.assertRaises(AssemblyError):
            parse_srt("")
        with self.assertRaises(AssemblyError):
            parse_srt("1\nnot a timecode\nMissing timing")

    def test_bad_timestamp_fails_closed(self):
        with self.assertRaises(AssemblyError):
            parse_timestamp("00:61:00,000")


if __name__ == "__main__":
    unittest.main()
