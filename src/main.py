"""
Guardian - Application Entry Point
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.guardian import Guardian


def main():
    """Application entry point"""
    guardian = Guardian()
    guardian.start()


if __name__ == "__main__":
    main()
