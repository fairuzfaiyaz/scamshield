"""Saved reports and the list of known bad sites, kept in PostgreSQL.

Everything here is optional: with no DATABASE_URL, or if the database is down,
checking messages still works. Messages themselves are never stored.
"""

import os
import threading
import time

import psycopg

KEEP_REPORTS_DAYS = 180
KEEP_BAD_SITES_DAYS = 30
SHOW_SITE_AFTER = 2  # reports needed before a site is named publicly

_SETUP = """
CREATE TABLE IF NOT EXISTS reports (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    kind text NOT NULL,
    site text,
    created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS reports_created_at ON reports (created_at);
CREATE TABLE IF NOT EXISTS bad_sites (
    host text PRIMARY KEY,
    last_seen timestamptz NOT NULL DEFAULT now()
);
"""

_lock = threading.Lock()
_ready_for = None  # the database address whose tables we have already created
_bad: tuple[float, frozenset[str]] = (0.0, frozenset())


def _url() -> str:
    return os.environ.get("DATABASE_URL", "").strip().strip("\"'")


def enabled() -> bool:
    return bool(_url())


def _connect() -> psycopg.Connection:
    global _ready_for
    # prepare_threshold=None keeps this working through Neon's connection pooler.
    conn = psycopg.connect(_url(), connect_timeout=8, prepare_threshold=None)
    if _ready_for != _url():
        with _lock:
            conn.execute("SELECT pg_advisory_xact_lock(724001)")
            conn.execute(_SETUP)
            conn.commit()
            _ready_for = _url()
    return conn


def save_report(kind: str, site: str | None) -> None:
    with _connect() as conn:
        conn.execute("INSERT INTO reports (kind, site) VALUES (%s, %s)", (kind, site))
        conn.execute("DELETE FROM reports WHERE created_at < now() - make_interval(days => %s)", (KEEP_REPORTS_DAYS,))


def summary(days: int) -> dict:
    with _connect() as conn:
        kinds = conn.execute(
            "SELECT kind, count(*) FROM reports WHERE created_at > now() - make_interval(days => %s) "
            "GROUP BY kind ORDER BY 2 DESC, 1", (days,)).fetchall()
        sites = conn.execute(
            "SELECT site, count(*) FROM reports WHERE site IS NOT NULL "
            "AND created_at > now() - make_interval(days => %s) "
            "GROUP BY site HAVING count(*) >= %s ORDER BY 2 DESC, 1 LIMIT 20", (days, SHOW_SITE_AFTER)).fetchall()
    return {
        "days": days,
        "total": sum(n for _, n in kinds),
        "kinds": [{"name": k, "count": n} for k, n in kinds],
        "sites": [{"name": s, "count": n} for s, n in sites],
    }


def save_bad_sites(hosts: set[str]) -> int:
    global _bad
    with _connect() as conn:
        conn.execute(
            "INSERT INTO bad_sites (host) SELECT unnest(%s::text[]) "
            "ON CONFLICT (host) DO UPDATE SET last_seen = now()", (sorted(hosts),))
        conn.execute("DELETE FROM bad_sites WHERE last_seen < now() - make_interval(days => %s)", (KEEP_BAD_SITES_DAYS,))
        total = conn.execute("SELECT count(*) FROM bad_sites").fetchone()[0]
    _bad = (0.0, frozenset())
    return total


def bad_sites() -> frozenset[str]:
    """The known bad sites, reread every ten minutes. Never fails: a check must work without the database."""
    global _bad
    if not enabled():
        return frozenset()
    expires, hosts = _bad
    if time.monotonic() < expires:
        return hosts
    try:
        with _connect() as conn:
            hosts = frozenset(h for (h,) in conn.execute("SELECT host FROM bad_sites"))
        _bad = (time.monotonic() + 600, hosts)
    except psycopg.Error as e:
        print(f"Database problem: {type(e).__name__}", flush=True)
        _bad = (time.monotonic() + 60, hosts)
    return hosts
