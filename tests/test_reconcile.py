import unittest

from reconcile import RemoteFile, match_existing_uploads, original_name


def remote(filename: str, size: int = 100) -> RemoteFile:
    return RemoteFile(filename=filename, size=size, url=f"https://example.com/{filename}")


class OriginalNameTest(unittest.TestCase):
    def test_strips_one_collision_suffix(self):
        for remote_name, expected in [("report_0.pdf", "report.pdf"), ("report_12.PDF", "report.PDF"),
                                      ("a.b_1.pdf", "a.b.pdf"), ("report_0_1.pdf", "report_0.pdf")]:
            with self.subTest(remote_name=remote_name):
                self.assertEqual(original_name(remote_name), expected)

    def test_other_names_have_no_original(self):
        for remote_name in ["", "report.pdf", "report_.pdf", "report_a.pdf", "report2.pdf", "report_0",
                            "report_0.pdf.exe", "_0.pdf", "report_٣.pdf"]:
            with self.subTest(remote_name=remote_name):
                self.assertIsNone(original_name(remote_name))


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

    def test_names_match_case_insensitively(self):
        for remote_name in ["REPORT.pdf", "Report_0.PDF"]:
            with self.subTest(remote_name=remote_name):
                match = remote(remote_name)
                self.assertEqual(match_existing_uploads([("report.pdf", 100)], [match]), {"report.pdf": match})

    def test_each_attachment_is_used_once(self):
        first, second = remote("x_0.pdf"), remote("x_0.pdf")
        self.assertEqual(match_existing_uploads([("X.pdf", 100), ("x.pdf", 100), ("x_0.pdf", 100)], [first, second]),
                         {"x_0.pdf": first, "X.pdf": second})


if __name__ == "__main__":
    unittest.main()
