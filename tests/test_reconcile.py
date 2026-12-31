import unittest

from reconcile import RemoteFile, is_same_or_renamed, match_existing_uploads


def remote(filename: str, size: int = 100) -> RemoteFile:
    return RemoteFile(filename=filename, size=size, url=f"https://example.com/{filename}")


class IsSameOrRenamedTest(unittest.TestCase):
    def test_matches_exact_and_collision_renames(self):
        for remote_name in ["report.pdf", "report_0.pdf", "report_12.pdf", "REPORT.pdf", "report.PDF"]:
            with self.subTest(remote_name=remote_name):
                self.assertTrue(is_same_or_renamed("report.pdf", remote_name))

    def test_rejects_other_names(self):
        for remote_name in ["", "report_.pdf", "report_a.pdf", "report_0_0.pdf", "report2.pdf",
                            "other.pdf", "xreport.pdf", "report.pdf.exe", "report_٣.pdf"]:
            with self.subTest(remote_name=remote_name):
                self.assertFalse(is_same_or_renamed("report.pdf", remote_name))

    def test_regex_characters_in_local_name_are_literal(self):
        self.assertFalse(is_same_or_renamed("a.b.pdf", "aXb.pdf"))
        self.assertTrue(is_same_or_renamed("a.b.pdf", "a.b_1.pdf"))

    def test_name_without_extension(self):
        self.assertFalse(is_same_or_renamed("report", "report"))


class MatchExistingUploadsTest(unittest.TestCase):
    def test_no_remote_files(self):
        self.assertEqual(match_existing_uploads([("a.pdf", 100)], []), {})

    def test_matches_name_and_size(self):
        match = remote("a_0.pdf", 100)
        self.assertEqual(match_existing_uploads([("a.pdf", 100)], [remote("b.pdf"), match]), {"a.pdf": match})

    def test_size_mismatch_is_not_a_match(self):
        self.assertEqual(match_existing_uploads([("a.pdf", 100)], [remote("a.pdf", 101), remote("a_0.pdf", 0)]), {})

    def test_exact_name_has_priority_over_collision_match(self):
        exact = remote("a.pdf")
        self.assertEqual(match_existing_uploads([("a.pdf", 100)], [remote("a_0.pdf"), exact]), {"a.pdf": exact})

    def test_exact_match_of_later_local_file_wins_over_rename(self):
        renamed = remote("A_0.pdf")
        self.assertEqual(match_existing_uploads([("a.pdf", 100), ("a_0.pdf", 100)], [renamed]), {"a_0.pdf": renamed})

    def test_local_name_of_other_size_does_not_block_rename_match(self):
        renamed = remote("x_0.pdf", 10)
        self.assertEqual(match_existing_uploads([("x.pdf", 10), ("x_0.pdf", 20)], [renamed]), {"x.pdf": renamed})


if __name__ == "__main__":
    unittest.main()
