"""Contains functions relating to the config file."""

import os
import yaml
from .constants import CONFIG_DEFAULTS, EDITOR, JOURNAL_PATH
from .helpers import get_user_editor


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
                except yaml.YAMLError:
                    # Bad config file
                    raise ConfigInvalidException

                if not isinstance(config_dict, dict):
                    raise ConfigInvalidException
                path = config_dict.get(JOURNAL_PATH)
                if not isinstance(path, str) or not path.strip():
                    raise ConfigInvalidException

                # Expand path
                # TODO: you should probably validate the path too and
                # ensure it's a valid absolute path
                return {
                    **CONFIG_DEFAULTS,
                    EDITOR: get_user_editor(default="sensible-editor"),
                    **config_dict,
                    JOURNAL_PATH: os.path.expanduser(os.path.expandvars(path)),
                }

    # None of earlier config files checked out
    raise ConfigNotFoundException
