#!/usr/bin/env python3
"""Emergency recovery script: re-enable password login in AgentWorkbench.

Run on the server as the dashboard user (to preserve WAL file ownership):
    sudo -u dashboard AGENTWORKBENCH_DB=/var/lib/dashboard/dashboard.db \
        /opt/dashboard/venv/bin/python /opt/dashboard/scripts/enable_password_login.py
"""
import os
import sqlite3
import sys
from pathlib import Path


def main() -> int:
    db_path = sys.argv[1] if len(sys.argv) > 1 else os.environ.get(
        "AGENTWORKBENCH_DB", "/var/lib/dashboard/dashboard.db"
    )
    if not Path(db_path).exists():
        print(f"Database not found: {db_path}", file=sys.stderr)
        return 1
    con = sqlite3.connect(db_path)
    try:
        con.execute(
            "INSERT INTO settings(key,value) VALUES('password_login_disabled','0') "
            "ON CONFLICT(key) DO UPDATE SET value='0'"
        )
        con.commit()
    finally:
        con.close()
    print(f"Password login re-enabled in {db_path} (effective within 5 s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
