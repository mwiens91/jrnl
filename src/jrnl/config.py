"""Contains functions relating to the config file."""

import os
import yaml
from .constants import (
    CONFIG_KEYS,
    CREATE_NEW_ENTRIES_WHEN_SPECIFYING_DATES,
    EDITOR,
    HOURS_PAST_MIDNIGHT_INCLUDED_IN_DATE,
    JOURNAL_PATH,
    WRITE_TIMESTAMPS_BY_DEFAULT,
)


class ConfigNotFoundException(Exception):
    """An exception used specified config doesn't exist."""

    pass


class ConfigInvalidException(Exception):
    """An exception used specified config is invalid."""

    pass


def find_config_problems(config_dict: dict) -> list[str]:
    """Find problems with the values in a config dictionary.

    Args:
        config_dict: A dictionary containing all required config options.

    Returns:
        A list of strings describing each invalid value. Empty if all
        values are valid.
    """
    problems = []

    for key in (EDITOR, JOURNAL_PATH):
        value = config_dict[key]

        if not isinstance(value, str) or not value.strip():
            problems.append(f"{key} must be a non-empty string, got {value!r}")

    # Check the exact type here, since bool is a subclass of int
    hours = config_dict[HOURS_PAST_MIDNIGHT_INCLUDED_IN_DATE]

    if type(hours) is not int or not 0 <= hours <= 23:
        problems.append(
            f"{HOURS_PAST_MIDNIGHT_INCLUDED_IN_DATE} must be an integer "
            f"from 0 to 23, got {hours!r}"
        )

    for key in (CREATE_NEW_ENTRIES_WHEN_SPECIFYING_DATES, WRITE_TIMESTAMPS_BY_DEFAULT):
        value = config_dict[key]

        if not isinstance(value, bool):
            problems.append(f"{key} must be true or false, got {value!r}")

    return problems


def get_config() -> dict[str, str | bool | int]:
    """Find and return config settings dictionary.

    Looks for config files located at

    ~/.jrnlrc
    ~/.config/jrnl.conf
    $XDG_CONFIG_HOME/jrnl.conf

    Returns:
        If a valid config file can be found, returns a dictionary
        containing config settings.

    Raises:
        ConfigNotFoundException: A config file could not be found.
        ConfigInvalidException: A config file was found to be invalid.
    """
    # Build list of possible config files
    possible_configs = [
        os.path.expanduser("~/.jrnlrc"),
        os.path.expanduser("~/.config/jrnl.conf"),
    ]

    # Also look in XDG dirs, provided they exist
    if config_home := os.environ.get("XDG_CONFIG_HOME"):
        possible_configs += [config_home + "/jrnl.conf"]

    # Iterate through all possible config files
    for config_path in possible_configs:
        if os.path.isfile(config_path):
            with open(config_path, "r") as config_file:
                # Try loading the config file
                try:
                    config_dict = yaml.safe_load(config_file)
                except yaml.YAMLError as e:
                    # Bad config file
                    raise ConfigInvalidException(
                        f"{config_path} is not valid YAML: {e}"
                    )

                # Verify the config file contains required options. Note
                # that an empty file loads as None, not a dictionary.
                if not isinstance(config_dict, dict):
                    config_dict = {}

                if missing_keys := CONFIG_KEYS.difference(config_dict):
                    raise ConfigInvalidException(
                        f"{config_path} is missing required options: "
                        + ", ".join(sorted(missing_keys))
                    )

                # Verify the values of the options
                if problems := find_config_problems(config_dict):
                    raise ConfigInvalidException(
                        f"{config_path} has invalid options:\n  "
                        + "\n  ".join(problems)
                    )

                # Expand path and ensure it's absolute
                config_dict[JOURNAL_PATH] = os.path.expanduser(
                    os.path.expandvars(config_dict[JOURNAL_PATH])
                )

                if not os.path.isabs(config_dict[JOURNAL_PATH]):
                    raise ConfigInvalidException(
                        f"{JOURNAL_PATH} in {config_path} must be an absolute "
                        f"path, got '{config_dict[JOURNAL_PATH]}'"
                    )

                return config_dict

    # None of earlier config files checked out
    raise ConfigNotFoundException
