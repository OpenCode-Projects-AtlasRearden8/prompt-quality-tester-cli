"""Run the prompt-quality-tester CLI as a package: python3 -m prompt_tester."""

import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())
