#!/usr/bin/env python3
"""pulse — minimal systems status for the terminal."""

from __future__ import annotations

import argparse
import json
import os
import platform
import sys
import time
from dataclasses import asdict, dataclass


@dataclass
class Pulse:
    hostname: str
    system: str
    load_1m: float | None
    load_5m: float | None
    load_15m: float | None
    mem_used_mb: int | None
    mem_total_mb: int | None
    uptime_s: int | None
    processes: int | None


def _read_load() -> tuple[float | None, float | None, float | None]:
    try:
        with open("/proc/loadavg", encoding="utf-8") as f:
            a, b, c, *_ = f.read().split()
            return float(a), float(b), float(c)
    except OSError:
        try:
            load = os.getloadavg()
            return float(load[0]), float(load[1]), float(load[2])
        except (OSError, AttributeError):
            return None, None, None


def _read_mem() -> tuple[int | None, int | None]:
    try:
        data = {}
        with open("/proc/meminfo", encoding="utf-8") as f:
            for line in f:
                key, value, *_ = line.replace(":", " ").split()
                data[key] = int(value)
        total = data.get("MemTotal")
        available = data.get("MemAvailable") or data.get("MemFree")
        if total is None or available is None:
            return None, None
        used = total - available
        return used // 1024, total // 1024
    except OSError:
        return None, None


def _read_uptime() -> int | None:
    try:
        with open("/proc/uptime", encoding="utf-8") as f:
            return int(float(f.read().split()[0]))
    except OSError:
        return None


def _read_processes() -> int | None:
    try:
        return sum(1 for name in os.listdir("/proc") if name.isdigit())
    except OSError:
        return None


def collect() -> Pulse:
    load = _read_load()
    mem = _read_mem()
    return Pulse(
        hostname=platform.node() or "unknown",
        system=f"{platform.system()} {platform.release()}",
        load_1m=load[0],
        load_5m=load[1],
        load_15m=load[2],
        mem_used_mb=mem[0],
        mem_total_mb=mem[1],
        uptime_s=_read_uptime(),
        processes=_read_processes(),
    )


def _fmt_uptime(seconds: int | None) -> str:
    if seconds is None:
        return "n/a"
    days, rem = divmod(seconds, 86400)
    hours, rem = divmod(rem, 3600)
    mins, _ = divmod(rem, 60)
    parts = []
    if days:
        parts.append(f"{days}d")
    if hours or days:
        parts.append(f"{hours}h")
    parts.append(f"{mins}m")
    return " ".join(parts)


def render(p: Pulse) -> str:
    load = (
        f"{p.load_1m:.2f} {p.load_5m:.2f} {p.load_15m:.2f}"
        if p.load_1m is not None
        else "n/a"
    )
    if p.mem_used_mb is not None and p.mem_total_mb is not None:
        pct = 100 * p.mem_used_mb / max(p.mem_total_mb, 1)
        mem = f"{p.mem_used_mb} / {p.mem_total_mb} MB ({pct:.0f}%)"
    else:
        mem = "n/a"
    lines = [
        f"host      {p.hostname}",
        f"system    {p.system}",
        f"load      {load}",
        f"memory    {mem}",
        f"uptime    {_fmt_uptime(p.uptime_s)}",
        f"procs     {p.processes if p.processes is not None else 'n/a'}",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Minimal systems pulse")
    parser.add_argument("--json", action="store_true", help="print JSON")
    parser.add_argument("--watch", action="store_true", help="refresh every 2s")
    args = parser.parse_args(argv)

    def once() -> None:
        p = collect()
        if args.json:
            print(json.dumps(asdict(p), indent=2))
        else:
            print(render(p))

    if args.watch:
        try:
            while True:
                if not args.json:
                    print("\033[2J\033[H", end="")
                once()
                time.sleep(2)
        except KeyboardInterrupt:
            return 0
    once()
    return 0


if __name__ == "__main__":
    sys.exit(main())
