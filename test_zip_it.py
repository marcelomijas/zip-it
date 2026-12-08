import io
import os
import sys
import tempfile
import unittest
import zipfile
from contextlib import redirect_stdout
from unittest import mock

import zip_it


def make_tree(root: str, folders=(), files=()) -> None:
    for folder in folders:
        os.makedirs(os.path.join(root, folder, "sub"))
        with open(os.path.join(root, folder, "a.txt"), "w", encoding="utf-8") as f:
            f.write("content")
    for file in files:
        with open(os.path.join(root, file), "w", encoding="utf-8") as f:
            f.write("content")


class TempDirTestCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = tmp.name


class NameKeyTests(unittest.TestCase):
    def test_ignores_case_and_accent_encoding(self):
        nfc = "Caf\u00e9"
        nfd = "cafe\u0301"
        self.assertEqual(zip_it.name_key(nfc), zip_it.name_key(nfd))
        self.assertEqual(zip_it.name_key("ABC"), zip_it.name_key("abc"))


class ReadExceptionsTests(TempDirTestCase):
    def test_parsing(self):
        content = (
            "\ufeff  Skip One  \r\n"
            "\r\n"
            "# a comment\r\n"
            "UPPER\r\n"
            "backslash\\\r\n"
            "slash/\r\n"
        )
        file = os.path.join(self.root, "exceptions.txt")
        with open(file, "w", encoding="utf-8", newline="") as f:
            f.write(content)
        self.assertEqual(
            zip_it.read_exceptions(file),
            {"skip one", "upper", "backslash", "slash"},
        )


class FindFoldersTests(TempDirTestCase):
    def setUp(self):
        super().setUp()
        make_tree(self.root, folders=["keep", ".hidden", "Skip"], files=["file.txt"])

    def test_includes_hidden_and_skips_files_and_exceptions(self):
        found = zip_it.find_folders(self.root, {"skip"})
        self.assertEqual(found, [".hidden", "keep"])

    def test_results_are_sorted_ignoring_case(self):
        make_tree(self.root, folders=["banana", "Cherry", "apple"])
        found = zip_it.find_folders(self.root, set())
        self.assertEqual(
            found, [".hidden", "apple", "banana", "Cherry", "keep", "Skip"]
        )

    def test_excluded_lists_only_real_matching_folders(self):
        excluded = zip_it.find_excluded(self.root, {"skip", "file.txt", "missing"})
        self.assertEqual(excluded, ["Skip"])

    def test_skips_symlinks(self):
        link = os.path.join(self.root, "link")
        try:
            os.symlink(os.path.join(self.root, "keep"), link, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("cannot create symlinks here")
        self.assertNotIn("link", zip_it.find_folders(self.root, set()))


class CompressFoldersTests(TempDirTestCase):
    def compress(self, folders):
        with redirect_stdout(io.StringIO()):
            return zip_it.compress_folders(self.root, folders)

    def test_creates_zip_and_overwrites_existing_one(self):
        make_tree(self.root, folders=["keep"])
        zip_path = os.path.join(self.root, "keep.zip")
        with open(zip_path, "wb") as f:
            f.write(b"old")

        self.assertEqual(self.compress(["keep"]), [])

        with zipfile.ZipFile(zip_path) as z:
            self.assertIn("keep/a.txt", z.namelist())
        self.assertEqual(sorted(os.listdir(self.root)), ["keep", "keep.zip"])

    def test_failure_keeps_old_zip_and_leaves_no_temporary_file(self):
        make_tree(self.root, folders=["keep"])
        zip_path = os.path.join(self.root, "keep.zip")
        with open(zip_path, "wb") as f:
            f.write(b"old")

        with mock.patch.object(zip_it, "replace", side_effect=OSError("locked")):
            failed = self.compress(["keep"])

        self.assertEqual(failed, ["keep"])
        with open(zip_path, "rb") as f:
            self.assertEqual(f.read(), b"old")
        self.assertEqual(sorted(os.listdir(self.root)), ["keep", "keep.zip"])

    def test_one_failure_does_not_stop_the_others(self):
        make_tree(self.root, folders=["a", "b"])
        real_replace = os.replace

        def fail_for_a(src, dst):
            if os.path.basename(dst) == "a.zip":
                raise OSError("locked")
            real_replace(src, dst)

        with mock.patch.object(zip_it, "replace", side_effect=fail_for_a):
            failed = self.compress(["a", "b"])

        self.assertEqual(failed, ["a"])
        self.assertTrue(os.path.exists(os.path.join(self.root, "b.zip")))


class MainTests(unittest.TestCase):
    def run_main(self, run_effect, input_effect=None):
        with mock.patch.object(zip_it, "run", side_effect=run_effect):
            with mock.patch("builtins.input", side_effect=input_effect) as fake_input:
                out = io.StringIO()
                with redirect_stdout(out):
                    zip_it.main()
        return out.getvalue(), fake_input.call_count

    def test_cancel_exits_without_final_prompt(self):
        for error in (KeyboardInterrupt, EOFError):
            with self.subTest(error=error.__name__):
                out, input_calls = self.run_main(error)
                self.assertIn("Cancelled.", out)
                self.assertEqual(input_calls, 0)

    def test_unexpected_error_is_shown_and_waits_for_enter(self):
        out, input_calls = self.run_main(ValueError("boom"), [""])
        self.assertIn("Unexpected error: ValueError: boom", out)
        self.assertEqual(input_calls, 1)

    def test_ctrl_c_at_final_prompt_does_not_crash(self):
        _, input_calls = self.run_main(None, KeyboardInterrupt)
        self.assertEqual(input_calls, 1)

    def test_unencodable_names_are_escaped_not_fatal(self):
        raw = io.BytesIO()
        stream = io.TextIOWrapper(raw, encoding="ascii")
        with mock.patch.object(
            zip_it, "run", side_effect=lambda: print("-> \u65e5\u672c")
        ):
            with mock.patch("builtins.input", return_value=""):
                with mock.patch.object(sys, "stdout", stream):
                    zip_it.main()
        stream.flush()
        output = raw.getvalue().decode("ascii")
        self.assertIn("-> \\u65e5\\u672c", output)
        self.assertNotIn("Unexpected error", output)


class ConfirmTests(unittest.TestCase):
    def ask(self, answers):
        with mock.patch("builtins.input", side_effect=answers) as fake_input:
            with redirect_stdout(io.StringIO()):
                return zip_it.confirm("Proceed?"), fake_input.call_count

    def test_yes_answers(self):
        for answer in ("", "y", "YES", " y "):
            with self.subTest(answer=answer):
                self.assertEqual(self.ask([answer]), (True, 1))

    def test_no_answers(self):
        for answer in ("n", "NO", " no "):
            with self.subTest(answer=answer):
                self.assertEqual(self.ask([answer]), (False, 1))

    def test_typo_asks_again(self):
        self.assertEqual(self.ask(["nope", "x", "n"]), (False, 3))


if __name__ == "__main__":
    unittest.main()
