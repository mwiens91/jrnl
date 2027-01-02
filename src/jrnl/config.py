"""Contains functions relating to the config file."""

import os
import yaml
from .constants import CONFIG_KEYS, JOURNAL_PATH


class ConfigNotFoundException(Exception):
    """An exception used specified config doesn't exist."""

    pass


class ConfigInvalidException(Exception):
    """An exception used specified config is invalid."""

    pass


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
