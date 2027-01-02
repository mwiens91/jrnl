"""Grep wrapper for jrnl."""

import subprocess


def grep_wrapper(grep_args: list[str], journal_root: str) -> int:
    """Implements a grep search for jrnl.

    Args:
        grep_args: A list of strings containing the arguments (options
            and pattern) to pass to grep.
        journal_root: A string containing the journal root's path.

    Returns:
        An integer containing grep's exit status.
    """
    # Grep recursively and ignoring binary files
    try:
        return subprocess.run(
            ["grep", "-r", "-I"] + grep_args + [journal_root]
        ).returncode
    except KeyboardInterrupt:
        # Conventional exit status for an interrupted program
        return 130
