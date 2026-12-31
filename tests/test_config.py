"""Configuration loading and defaults, without reading a real journal."""

import os
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import yaml

from jrnl.config import ConfigInvalidException, ConfigNotFoundException, get_config
from jrnl.main import main


class ConfigTests(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.config = self.home / ".jrnlrc"
        env = patch.dict(
            os.environ,
            HOME=temp.name,
            USERPROFILE=temp.name,
            XDG_CONFIG_HOME=str(self.home / "xdg"),
            EDITOR="my-editor",
        )
        env.start()
        self.addCleanup(env.stop)

    def test_only_journal_path_required(self):
        self.config.write_text("journal_path: ~/notes\n")
        config = get_config()
        self.assertEqual(Path(config["journal_path"]), self.home / "notes")
        self.assertEqual(config["editor"], "my-editor")
        self.assertEqual(config["hours_past_midnight_included_in_date"], 4)
        self.assertIs(config["create_new_entries_when_specifying_dates"], False)
        self.assertIs(config["write_timestamps_by_default"], True)

    def test_explicit_values_override_defaults(self):
        values = {
            "journal_path": str(self.home),
            "editor": "other",
            "hours_past_midnight_included_in_date": 0,
            "create_new_entries_when_specifying_dates": True,
            "write_timestamps_by_default": False,
        }
        self.config.write_text(yaml.safe_dump(values))
        self.assertEqual(get_config(), values)

    def test_no_editor_variable(self):
        del os.environ["EDITOR"]
        self.config.write_text("journal_path: ~/notes\n")
        self.assertEqual(get_config()["editor"], "sensible-editor")

    def test_cli_editor_override(self):
        self.config.write_text("journal_path: ~/\n")
        with (
            patch("sys.argv", ["jrnl", "-e", "custom", "--no-timestamp"]),
            patch("jrnl.main.open_entry") as open_entry,
            self.assertRaises(SystemExit) as exit,
        ):
            main()
        self.assertEqual(exit.exception.code, 0)
        self.assertEqual(open_entry.call_args.args[1], "custom")
        self.assertIs(open_entry.call_args.args[3], False)

    def test_unavailable_editor_falls_back(self):
        self.config.write_text("journal_path: ~/\n")
        with (
            patch("sys.argv", ["jrnl"]),
            patch("shutil.which", side_effect=[None, "/bin/sensible-editor"]),
            patch("jrnl.main.open_entry") as open_entry,
            self.assertRaises(SystemExit) as exit,
        ):
            main()
        self.assertEqual(exit.exception.code, 0)
        self.assertEqual(open_entry.call_args.args[1], "sensible-editor")

    def test_xdg_config_expands_variables(self):
        xdg = self.home / "xdg"
        xdg.mkdir()
        (xdg / "jrnl.conf").write_text("journal_path: $HOME/notes\n")
        self.assertEqual(Path(get_config()["journal_path"]), self.home / "notes")

    def test_missing_config_is_still_an_error(self):
        with self.assertRaises(ConfigNotFoundException):
            get_config()

    def test_invalid_config(self):
        for text in [
            "",
            "[]",
            "{}",
            "journal_path: null",
            "journal_path: ' '",
            "journal_path: 0",
            "editor: vim",
            "bad: [",
        ]:
            with self.subTest(text=text):
                self.config.write_text(text)
                with self.assertRaises(ConfigInvalidException):
                    get_config()

    def test_setup_and_runtime_defaults_agree(self):
        output = StringIO()
        with (
            patch("sys.argv", ["jrnl", "--setup"]),
            redirect_stdout(output),
            self.assertRaises(SystemExit) as exit,
        ):
            main()
        self.assertEqual(exit.exception.code, 0)
        template = yaml.safe_load(output.getvalue())
        self.assertEqual(template.pop("journal_path"), "~/path/to/journal")
        self.config.write_text("journal_path: ~/notes\n")
        loaded = get_config()
        del loaded["journal_path"]
        self.assertEqual(loaded, template)
