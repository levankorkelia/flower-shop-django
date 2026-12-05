"""
One-time helper, run by setup.bat.

1. Asks for the MySQL user and password (the password is not shown while typing).
2. Checks that it can connect to MySQL.
3. Creates the database "flower_shop" (if it does not exist yet).
4. Writes the .env file that settings.py reads.
"""

import getpass
import secrets
import sys
from pathlib import Path

import MySQLdb

BASE_DIR = Path(__file__).resolve().parent
ENV_FILE = BASE_DIR / ".env"
DB_NAME = "flower_shop"


def main():
    if ENV_FILE.exists():
        answer = input(".env already exists. Create it again? (y/N): ").strip().lower()
        if answer != "y":
            print("Keeping the existing .env file.")
            return

    print("\n=== MySQL connection ===")
    user = input("MySQL user [root]: ").strip() or "root"
    password = getpass.getpass(f"MySQL password for '{user}' (hidden while typing): ")

    try:
        connection = MySQLdb.connect(host="localhost", port=3306, user=user, passwd=password)
    except MySQLdb.OperationalError as error:
        print(f"\nCould not connect to MySQL: {error}")
        print("Check that MySQL is running and the password is correct, then run setup.bat again.")
        sys.exit(1)

    cursor = connection.cursor()
    cursor.execute(
        f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` "
        "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
    )
    connection.close()
    print(f"Database '{DB_NAME}' is ready.")

    # Quotes keep special characters (#, spaces) in the password safe
    quoted_password = '"' + password.replace("\\", "\\\\").replace('"', '\\"') + '"'

    ENV_FILE.write_text(
        "\n".join([
            f"SECRET_KEY={secrets.token_urlsafe(50)}",
            "DEBUG=True",
            f"DB_NAME={DB_NAME}",
            f"DB_USER={user}",
            f"DB_PASSWORD={quoted_password}",
            "DB_HOST=localhost",
            "DB_PORT=3306",
        ]) + "\n",
        encoding="utf-8",
    )
    print(".env file was created.")


if __name__ == "__main__":
    main()
