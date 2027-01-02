#!/usr/bin/env python3
"""Run the jrnl program."""

import os
import sys

# Let me import jrnl
sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), "src"))

from jrnl.main import main

# Run it
main()
