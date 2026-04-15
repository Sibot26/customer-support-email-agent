#!/usr/bin/env python
"""Generate a bcrypt password hash for the admin user.

Usage:
    python scripts/create_admin.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.core.auth import hash_password


def main():
    print("=" * 50)
    print("Admin Password Setup")
    print("=" * 50)
    password = input("Enter admin password: ").strip()
    if not password:
        print("Password cannot be empty.")
        sys.exit(1)

    hashed = hash_password(password)
    print("\nAdd these to your .env file:\n")
    print(f"ADMIN_USERNAME=admin")
    print(f"ADMIN_PASSWORD_HASH={hashed}")
    print("\nDone!")


if __name__ == "__main__":
    main()
