import math
import sqlite3
import secrets
from contextlib import contextmanager
from werkzeug.security import generate_password_hash, check_password_hash

DB_PATH = "prints.db"

SCHEMA_VERSION = "5"


@contextmanager
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def _column_exists(db, table, column):
    cols = db.execute(f"PRAGMA table_info({table})").fetchall()
    return any(c["name"] == column for c in cols)


def _table_exists(db, table):
    row = db.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table,)
    ).fetchone()
    return row is not None


def init_db():
    with get_db() as db:
        # Original tables
        db.execute("""
            CREATE TABLE IF NOT EXISTS prints (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                model_name  TEXT    NOT NULL,
                material    TEXT    NOT NULL DEFAULT '',
                grams       REAL,
                status      TEXT    NOT NULL DEFAULT 'in_progress',
                notes       TEXT    DEFAULT '',
                started_at  TEXT    NOT NULL,
                finished_at TEXT
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                username      TEXT    UNIQUE NOT NULL,
                email         TEXT    NOT NULL DEFAULT '',
                role          TEXT    NOT NULL DEFAULT '',
                password_hash TEXT    NOT NULL,
                is_admin      INTEGER NOT NULL DEFAULT 0,
                created_at    TEXT    NOT NULL
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key   TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
        """)

        # ── New tables (v2) ─────────────────────────────────────────
        db.execute("""
            CREATE TABLE IF NOT EXISTS printers (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                name          TEXT    NOT NULL UNIQUE,
                moonraker_url TEXT    NOT NULL DEFAULT '',
                is_active     INTEGER NOT NULL DEFAULT 1,
                created_at    TEXT    NOT NULL,
                last_seen_at  TEXT
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id   TEXT    NOT NULL UNIQUE,
                order_name TEXT    NOT NULL DEFAULT '',
                status     TEXT    NOT NULL DEFAULT 'open',
                notes      TEXT    DEFAULT '',
                created_at TEXT    NOT NULL,
                updated_at TEXT
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS parts (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                order_pk        INTEGER NOT NULL,
                part_name       TEXT    NOT NULL,
                quantity_needed INTEGER NOT NULL DEFAULT 1,
                notes           TEXT    DEFAULT '',
                created_at      TEXT    NOT NULL,
                FOREIGN KEY (order_pk) REFERENCES orders(id) ON DELETE CASCADE
            )
        """)

        # ── New table (v3): print ↔ parts junction ───────────────────
        if not _table_exists(db, "print_parts"):
            db.execute("""
                CREATE TABLE print_parts (
                    print_id  INTEGER NOT NULL REFERENCES prints(id)  ON DELETE CASCADE,
                    part_id   INTEGER NOT NULL REFERENCES parts(id)   ON DELETE CASCADE,
                    PRIMARY KEY (print_id, part_id)
                )
            """)

        # ── New table (v4): spool/material inventory ──────────────────
        db.execute("""
            CREATE TABLE IF NOT EXISTS spools (
                id                  INTEGER PRIMARY KEY AUTOINCREMENT,
                name                TEXT    NOT NULL,
                brand               TEXT    DEFAULT '',
                material            TEXT    NOT NULL,
                color               TEXT    DEFAULT '',
                diameter_mm         REAL    NOT NULL DEFAULT 1.75,
                density_g_per_cm3   REAL    NOT NULL DEFAULT 1.24,
                initial_weight_g    REAL    NOT NULL,
                spool_weight_g      REAL    NOT NULL DEFAULT 0,
                remaining_weight_g  REAL    NOT NULL,
                is_active           INTEGER NOT NULL DEFAULT 1,
                notes               TEXT    DEFAULT '',
                created_at          TEXT    NOT NULL
            )
        """)

        # ── Migrate prints table if needed ──────────────────────────
        for col, definition in [
            ("print_duration",    "INTEGER"),
            ("total_duration",    "INTEGER"),
            ("printer_id",        "INTEGER"),
            ("part_id",           "INTEGER"),   # legacy — kept for compat, no longer used
            ("estimated_duration","INTEGER"),
            ("order_id",          "INTEGER"),   # v3: direct FK to orders
            ("spool_id",          "INTEGER REFERENCES spools(id)"),  # v4: material spool
            ("planned_start",     "TEXT"),      # v5: schedule calendar start
            ("planned_duration",  "INTEGER"),   # v5: manual length override (seconds)
            ("color",             "TEXT"),      # v5: user colour mark (#rrggbb)
        ]:
            if not _column_exists(db, "prints", col):
                db.execute(f"ALTER TABLE prints ADD COLUMN {col} {definition}")

        # Store schema version
        db.execute(
            "INSERT INTO settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = ?",
            ("schema_version", SCHEMA_VERSION, SCHEMA_VERSION),
        )


# ── Print operations ──────────────────────────────────────────────────

def add_print(model_name, material, grams, notes, started_at,
              printer_id=None, part_ids=None, order_id=None, estimated_duration=None,
              spool_id=None):
    with get_db() as db:
        cur = db.execute(
            """INSERT INTO prints
               (model_name, material, grams, notes, started_at, status,
                printer_id, order_id, estimated_duration, spool_id)
               VALUES (?, ?, ?, ?, ?, 'in_progress', ?, ?, ?, ?)""",
            (model_name, material, grams or None, notes, started_at,
             printer_id, order_id, estimated_duration, spool_id),
        )
        print_id = cur.lastrowid
        for pid in (part_ids or []):
            db.execute(
                "INSERT OR IGNORE INTO print_parts (print_id, part_id) VALUES (?, ?)",
                (print_id, pid),
            )
        return print_id


def get_all_prints():
    with get_db() as db:
        return db.execute(
            """SELECT p.*, pr.name AS printer_name,
                      o.id AS order_pk, o.order_id, o.order_name,
                      GROUP_CONCAT(pt.part_name, ', ') AS part_names
               FROM prints p
               LEFT JOIN printers    pr ON p.printer_id = pr.id
               LEFT JOIN orders       o ON p.order_id   = o.id
               LEFT JOIN print_parts pp ON p.id = pp.print_id
               LEFT JOIN parts       pt ON pp.part_id   = pt.id
               GROUP BY p.id
               ORDER BY p.started_at DESC"""
        ).fetchall()


def get_print(print_id):
    with get_db() as db:
        return db.execute(
            """SELECT p.*, pr.name AS printer_name,
                      o.id AS order_pk, o.order_id, o.order_name,
                      GROUP_CONCAT(pt.part_name, ', ') AS part_names
               FROM prints p
               LEFT JOIN printers    pr ON p.printer_id = pr.id
               LEFT JOIN orders       o ON p.order_id   = o.id
               LEFT JOIN print_parts pp ON p.id = pp.print_id
               LEFT JOIN parts       pt ON pp.part_id   = pt.id
               WHERE p.id = ?
               GROUP BY p.id""",
            (print_id,),
        ).fetchone()


def get_part_ids_for_print(print_id):
    with get_db() as db:
        rows = db.execute(
            "SELECT part_id FROM print_parts WHERE print_id = ?", (print_id,)
        ).fetchall()
        return [r["part_id"] for r in rows]


_TERMINAL_STATUSES = {"done", "failed", "cancelled"}


def update_print(print_id, model_name, material, grams, notes, status, finished_at,
                 print_duration=None, total_duration=None, printer_id=None,
                 part_ids=None, order_id=None, estimated_duration=None, spool_id=None):
    with get_db() as db:
        old = db.execute("SELECT status, spool_id, grams FROM prints WHERE id=?", (print_id,)).fetchone()
        effective_spool_id = spool_id if spool_id is not None else (old["spool_id"] if old else None)
        db.execute(
            """UPDATE prints
               SET model_name=?, material=?, grams=?, notes=?, status=?, finished_at=?,
                   print_duration=?, total_duration=?, printer_id=?, order_id=?,
                   estimated_duration=?, spool_id=?
               WHERE id=?""",
            (model_name, material, grams or None, notes, status, finished_at or None,
             print_duration, total_duration, printer_id, order_id,
             estimated_duration, effective_spool_id, print_id),
        )
        db.execute("DELETE FROM print_parts WHERE print_id = ?", (print_id,))
        for pid in (part_ids or []):
            db.execute(
                "INSERT OR IGNORE INTO print_parts (print_id, part_id) VALUES (?, ?)",
                (print_id, pid),
            )
        # Auto-deduct from spool on terminal status transition
        if (old and old["status"] == "in_progress" and status in _TERMINAL_STATUSES
                and effective_spool_id and grams):
            db.execute(
                "UPDATE spools SET remaining_weight_g = MAX(0, remaining_weight_g - ?) WHERE id=?",
                (grams, effective_spool_id),
            )


def update_print_from_moonraker(print_id, status, finished_at, grams, print_duration, total_duration):
    with get_db() as db:
        old = db.execute("SELECT status, spool_id FROM prints WHERE id=?", (print_id,)).fetchone()
        db.execute(
            """UPDATE prints
               SET status=?, finished_at=?, grams=?, print_duration=?, total_duration=?
               WHERE id=?""",
            (status, finished_at, grams, print_duration, total_duration, print_id),
        )
        # Auto-deduct from spool on terminal status transition
        if (old and old["status"] == "in_progress" and status in _TERMINAL_STATUSES
                and old["spool_id"] and grams):
            db.execute(
                "UPDATE spools SET remaining_weight_g = MAX(0, remaining_weight_g - ?) WHERE id=?",
                (grams, old["spool_id"]),
            )


def find_inprogress_by_name(model_name):
    with get_db() as db:
        return db.execute(
            """SELECT * FROM prints
               WHERE status = 'in_progress' AND model_name = ?
               ORDER BY started_at DESC LIMIT 1""",
            (model_name,),
        ).fetchone()


def get_unassigned_prints():
    with get_db() as db:
        return db.execute(
            """SELECT p.*, pr.name AS printer_name
               FROM prints p
               LEFT JOIN printers pr ON p.printer_id = pr.id
               WHERE NOT EXISTS (
                   SELECT 1 FROM print_parts pp WHERE pp.print_id = p.id
               )
               ORDER BY p.started_at DESC"""
        ).fetchall()


def get_prints_for_part(part_id):
    with get_db() as db:
        return db.execute(
            """SELECT p.*, pr.name AS printer_name
               FROM prints p
               LEFT JOIN printers pr ON p.printer_id = pr.id
               JOIN print_parts pp ON p.id = pp.print_id
               WHERE pp.part_id = ?
               ORDER BY p.started_at DESC""",
            (part_id,),
        ).fetchall()


def assign_print(print_id, part_ids, order_id):
    with get_db() as db:
        db.execute("UPDATE prints SET order_id = ? WHERE id = ?", (order_id, print_id))
        for pid in part_ids:
            db.execute(
                "INSERT OR IGNORE INTO print_parts (print_id, part_id) VALUES (?, ?)",
                (print_id, pid),
            )


_SCHEDULE_FIELDS = ("printer_id", "planned_start", "planned_duration", "color")


def update_print_schedule(print_id, **fields):
    """Update only the given schedule-related columns of a print."""
    cols = [k for k in fields if k in _SCHEDULE_FIELDS]
    if not cols:
        return
    with get_db() as db:
        db.execute(
            f"UPDATE prints SET {', '.join(c + '=?' for c in cols)} WHERE id=?",
            [fields[c] for c in cols] + [print_id],
        )


def delete_print(print_id):
    with get_db() as db:
        db.execute("DELETE FROM prints WHERE id = ?", (print_id,))


def get_stats():
    with get_db() as db:
        total      = db.execute("SELECT COUNT(*) FROM prints").fetchone()[0]
        done       = db.execute("SELECT COUNT(*) FROM prints WHERE status='done'").fetchone()[0]
        failed     = db.execute("SELECT COUNT(*) FROM prints WHERE status='failed'").fetchone()[0]
        running    = db.execute("SELECT COUNT(*) FROM prints WHERE status='in_progress'").fetchone()[0]
        unassigned = db.execute(
            """SELECT COUNT(*) FROM prints p
               WHERE NOT EXISTS (SELECT 1 FROM print_parts pp WHERE pp.print_id = p.id)"""
        ).fetchone()[0]
        total_g    = db.execute("SELECT SUM(grams) FROM prints WHERE status='done'").fetchone()[0] or 0
        orders_ct  = db.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
        orders_open = db.execute("SELECT COUNT(*) FROM orders WHERE status='open' OR status='in_progress'").fetchone()[0]
        return {
            "total": total,
            "done": done,
            "failed": failed,
            "running": running,
            "unassigned": unassigned,
            "total_grams": round(total_g, 1),
            "orders": orders_ct,
            "orders_open": orders_open,
        }


# ── Spool / material operations ───────────────────────────────────────

def _calc_length_m(weight_g, density_g_per_cm3, diameter_mm):
    """Return filament length in metres for a given weight."""
    if not weight_g or not density_g_per_cm3 or not diameter_mm:
        return 0.0
    r_cm = (diameter_mm / 2.0) / 10.0
    area_cm2 = math.pi * r_cm ** 2
    return round((weight_g / density_g_per_cm3) / area_cm2 / 100.0, 1)


def _enrich_spool(row):
    """Convert a sqlite3.Row for spools into a plain dict with computed fields."""
    d = dict(row)
    d["initial_length_m"] = _calc_length_m(
        d["initial_weight_g"], d["density_g_per_cm3"], d["diameter_mm"]
    )
    d["remaining_length_m"] = _calc_length_m(
        d["remaining_weight_g"], d["density_g_per_cm3"], d["diameter_mm"]
    )
    d["used_weight_g"] = round(d["initial_weight_g"] - d["remaining_weight_g"], 1)
    if d["initial_weight_g"] > 0:
        d["pct_remaining"] = round(d["remaining_weight_g"] / d["initial_weight_g"] * 100, 1)
    else:
        d["pct_remaining"] = 0.0
    return d


def add_spool(name, brand, material, color, diameter_mm, density_g_per_cm3,
              initial_weight_g, spool_weight_g, notes, created_at):
    with get_db() as db:
        cur = db.execute(
            """INSERT INTO spools
               (name, brand, material, color, diameter_mm, density_g_per_cm3,
                initial_weight_g, spool_weight_g, remaining_weight_g, notes, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (name, brand, material, color, diameter_mm, density_g_per_cm3,
             initial_weight_g, spool_weight_g, initial_weight_g, notes, created_at),
        )
        return cur.lastrowid


def get_spool(spool_id):
    with get_db() as db:
        row = db.execute("SELECT * FROM spools WHERE id=?", (spool_id,)).fetchone()
        return _enrich_spool(row) if row else None


def get_all_spools():
    with get_db() as db:
        rows = db.execute(
            """SELECT s.*,
                      COUNT(p.id) AS print_count
               FROM spools s
               LEFT JOIN prints p ON p.spool_id = s.id
               GROUP BY s.id
               ORDER BY s.is_active DESC, s.name"""
        ).fetchall()
        return [_enrich_spool(r) for r in rows]


def update_spool(spool_id, name, brand, material, color, diameter_mm, density_g_per_cm3,
                 initial_weight_g, spool_weight_g, remaining_weight_g, is_active, notes):
    with get_db() as db:
        db.execute(
            """UPDATE spools
               SET name=?, brand=?, material=?, color=?, diameter_mm=?,
                   density_g_per_cm3=?, initial_weight_g=?, spool_weight_g=?,
                   remaining_weight_g=?, is_active=?, notes=?
               WHERE id=?""",
            (name, brand, material, color, diameter_mm, density_g_per_cm3,
             initial_weight_g, spool_weight_g, remaining_weight_g, int(is_active), notes,
             spool_id),
        )


def delete_spool(spool_id):
    with get_db() as db:
        count = db.execute(
            "SELECT COUNT(*) FROM prints WHERE spool_id=?", (spool_id,)
        ).fetchone()[0]
        if count > 0:
            raise ValueError(f"Cannot delete spool: {count} print(s) reference it.")
        db.execute("DELETE FROM spools WHERE id=?", (spool_id,))


def get_prints_for_spool(spool_id):
    with get_db() as db:
        return db.execute(
            """SELECT p.*, pr.name AS printer_name,
                      o.order_id, o.order_name
               FROM prints p
               LEFT JOIN printers pr ON p.printer_id = pr.id
               LEFT JOIN orders    o  ON p.order_id   = o.id
               WHERE p.spool_id = ?
               ORDER BY p.started_at DESC""",
            (spool_id,),
        ).fetchall()

def add_printer(name, moonraker_url, created_at):
    with get_db() as db:
        cur = db.execute(
            "INSERT INTO printers (name, moonraker_url, created_at) VALUES (?, ?, ?)",
            (name, moonraker_url, created_at),
        )
        return cur.lastrowid


def get_printer(printer_id):
    with get_db() as db:
        return db.execute("SELECT * FROM printers WHERE id = ?", (printer_id,)).fetchone()


def get_printer_by_name(name):
    with get_db() as db:
        return db.execute("SELECT * FROM printers WHERE name = ?", (name,)).fetchone()


def get_all_printers():
    with get_db() as db:
        return db.execute("SELECT * FROM printers ORDER BY name").fetchall()


def update_printer(printer_id, name, moonraker_url, is_active):
    with get_db() as db:
        db.execute(
            "UPDATE printers SET name=?, moonraker_url=?, is_active=? WHERE id=?",
            (name, moonraker_url, int(is_active), printer_id),
        )


def delete_printer(printer_id):
    with get_db() as db:
        db.execute("DELETE FROM printers WHERE id = ?", (printer_id,))


def touch_printer(printer_id, last_seen_at):
    with get_db() as db:
        db.execute("UPDATE printers SET last_seen_at = ? WHERE id = ?", (last_seen_at, printer_id))


# ── Order operations ──────────────────────────────────────────────────

def add_order(order_id, order_name, notes, created_at):
    with get_db() as db:
        cur = db.execute(
            "INSERT INTO orders (order_id, order_name, notes, created_at) VALUES (?, ?, ?, ?)",
            (order_id, order_name, notes, created_at),
        )
        return cur.lastrowid


def get_order(pk):
    with get_db() as db:
        return db.execute("SELECT * FROM orders WHERE id = ?", (pk,)).fetchone()


def get_all_orders():
    with get_db() as db:
        return db.execute(
            """SELECT o.*,
                      COUNT(DISTINCT pt.id) AS part_count,
                      COUNT(DISTINCT pr.id) AS print_count,
                      SUM(CASE WHEN pr.status = 'done' THEN 1 ELSE 0 END) AS done_count
               FROM orders o
               LEFT JOIN parts pt ON pt.order_pk = o.id
               LEFT JOIN print_parts pp ON pp.part_id = pt.id
               LEFT JOIN prints pr ON pr.id = pp.print_id
               GROUP BY o.id
               ORDER BY o.created_at DESC"""
        ).fetchall()


def update_order(pk, order_id, order_name, status, notes, updated_at):
    with get_db() as db:
        db.execute(
            "UPDATE orders SET order_id=?, order_name=?, status=?, notes=?, updated_at=? WHERE id=?",
            (order_id, order_name, status, notes, updated_at, pk),
        )


def delete_order(pk):
    with get_db() as db:
        db.execute("DELETE FROM orders WHERE id = ?", (pk,))


# ── Part operations ───────────────────────────────────────────────────

def add_part(order_pk, part_name, quantity_needed, notes, created_at):
    with get_db() as db:
        cur = db.execute(
            "INSERT INTO parts (order_pk, part_name, quantity_needed, notes, created_at) VALUES (?, ?, ?, ?, ?)",
            (order_pk, part_name, quantity_needed, notes, created_at),
        )
        return cur.lastrowid


def get_part(part_id):
    with get_db() as db:
        return db.execute("SELECT * FROM parts WHERE id = ?", (part_id,)).fetchone()


def get_parts_for_order(order_pk):
    with get_db() as db:
        return db.execute(
            """SELECT pt.*,
                      COUNT(DISTINCT pr.id) AS print_count,
                      SUM(CASE WHEN pr.status = 'done' THEN 1 ELSE 0 END) AS done_count
               FROM parts pt
               LEFT JOIN print_parts pp ON pp.part_id = pt.id
               LEFT JOIN prints pr ON pr.id = pp.print_id
               GROUP BY pt.id
               HAVING pt.order_pk = ?
               ORDER BY pt.id""",
            (order_pk,),
        ).fetchall()


def update_part(part_id, part_name, quantity_needed, notes):
    with get_db() as db:
        db.execute(
            "UPDATE parts SET part_name=?, quantity_needed=?, notes=? WHERE id=?",
            (part_name, quantity_needed, notes, part_id),
        )


def delete_part(part_id):
    with get_db() as db:
        db.execute("DELETE FROM parts WHERE id = ?", (part_id,))


def get_all_parts_grouped():
    """Return all parts with their order info, for checkbox/dropdown population."""
    with get_db() as db:
        return db.execute(
            """SELECT pt.id AS part_id, pt.part_name, pt.order_pk,
                      o.id AS order_id_pk, o.order_id, o.order_name
               FROM parts pt
               JOIN orders o ON pt.order_pk = o.id
               ORDER BY o.order_id, pt.part_name"""
        ).fetchall()


# ── User operations ──────────────────────────────────────────────────

def has_users():
    with get_db() as db:
        return db.execute("SELECT COUNT(*) FROM users").fetchone()[0] > 0


def create_user(username, email, role, password, is_admin=False, created_at=""):
    with get_db() as db:
        db.execute(
            "INSERT INTO users (username, email, role, password_hash, is_admin, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (username, email, role, generate_password_hash(password), int(is_admin), created_at),
        )


def verify_user(username, password):
    with get_db() as db:
        row = db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        if row and check_password_hash(row["password_hash"], password):
            return row
        return None


def get_user_by_id(user_id):
    with get_db() as db:
        return db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()


def get_all_users():
    with get_db() as db:
        return db.execute("SELECT id, username, email, role, is_admin, created_at FROM users ORDER BY id").fetchall()


def delete_user(user_id):
    with get_db() as db:
        db.execute("DELETE FROM users WHERE id = ?", (user_id,))


def update_user(user_id, username, email, role, is_admin, password=None):
    with get_db() as db:
        if password:
            db.execute(
                "UPDATE users SET username=?, email=?, role=?, is_admin=?, password_hash=? WHERE id=?",
                (username, email, role, int(is_admin), generate_password_hash(password), user_id),
            )
        else:
            db.execute(
                "UPDATE users SET username=?, email=?, role=?, is_admin=? WHERE id=?",
                (username, email, role, int(is_admin), user_id),
            )


# ── Audit users ──────────────────────────────────────────────────────

def get_audit_users():
    with get_db() as db:
        return db.execute(
            "SELECT * FROM users WHERE role = 'audit' AND email != ''"
        ).fetchall()


# ── Settings / API key ───────────────────────────────────────────────

def get_setting(key):
    with get_db() as db:
        row = db.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
        return row["value"] if row else None


def set_setting(key, value):
    with get_db() as db:
        db.execute(
            "INSERT INTO settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = ?",
            (key, value, value),
        )


def get_api_key():
    key = get_setting("webhook_api_key")
    if not key:
        key = secrets.token_urlsafe(24)
        set_setting("webhook_api_key", key)
    return key


def regenerate_api_key():
    key = secrets.token_urlsafe(24)
    set_setting("webhook_api_key", key)
    return key
