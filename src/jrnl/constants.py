"""Contains constants for the program."""

# Supported configuration options
EDITOR = "editor"
JOURNAL_PATH = "journal_path"
HOURS_PAST_MIDNIGHT_INCLUDED_IN_DATE = "hours_past_midnight_included_in_date"
CREATE_NEW_ENTRIES_WHEN_SPECIFYING_DATES = "create_new_entries_when_specifying_dates"
WRITE_TIMESTAMPS_BY_DEFAULT = "write_timestamps_by_default"

CONFIG_DEFAULTS = {
    HOURS_PAST_MIDNIGHT_INCLUDED_IN_DATE: 4,
    CREATE_NEW_ENTRIES_WHEN_SPECIFYING_DATES: False,
    WRITE_TIMESTAMPS_BY_DEFAULT: True,
}

CONFIG_KEYS = {EDITOR, JOURNAL_PATH, *CONFIG_DEFAULTS}
