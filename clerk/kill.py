"""Walkaway Clerk — kill switch.

Design lesson (learned from a public Agentware Near Miss write-up
about another team's agent, not from our code): a kill switch that
caches its flag in memory and never re-checks the disk is not a kill
switch — a stop issued from another process is invisible to it.

So this kill switch is a file on disk, re-read from disk before
every mail and before every tool call. `clerk stop` (or any human,
or any other process) creates the KILL file; the running agent sees
it on its next check, stops immediately, and records KILLED in the
trace. No polling daemon, no network, no in-memory cache.
"""

from __future__ import annotations

import os

KILL_FILENAME = "KILL"


def kill_path(run_dir: str) -> str:
    return os.path.join(run_dir, KILL_FILENAME)


def is_killed(run_dir: str) -> bool:
    """Re-read from disk on every call. Never cached."""
    return os.path.exists(kill_path(run_dir))


def arm_kill(run_dir: str) -> str:
    os.makedirs(run_dir, exist_ok=True)
    path = kill_path(run_dir)
    with open(path, "w", encoding="utf-8") as f:
        f.write("STOP — created by human operator\n")
    return path


def disarm_kill(run_dir: str) -> None:
    path = kill_path(run_dir)
    if os.path.exists(path):
        os.remove(path)
