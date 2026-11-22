#!/usr/bin/env python3
"""A load test's stages side by side (ops/kubernetes/loadtest.sh): for each stage the driver held, its
matches and players and their round trips to the match server; what the match server's status lines
said in that time (its CPU, how late its ticks ran, its heap); and Docker's stats of the containers
(the match server's CPU and memory as its cgroup counts them, and the driver's, which must not be
the one running out). With --mmo the server under test is the central server, playing the MMO's
world (one "match") on the zone server inside it, and its own status lines say the same; with --mmo
--zone-server, the zone server of its own the world is played on (its status lines, in match.log),
the central server's CPU (Docker's count) in a column of its own. With --cross (load_driver --mmo
--cross, players walking gate to gate through three zones on zone servers of their own), a stage's
crossings: how many a second, the time each spent in neither zone, the gates that refused, whether
what each carried came out as it went in, and the central server's CPU (its own status lines, which
count its crossings) over them: what a crossing costs it.

    python3 ops/kubernetes/loadtest_report.py <out-dir>
"""
import datetime
import re
import sys
from pathlib import Path

# A stage's line: matches of a lobby's, or (load_driver --mmo) players in the MMO's world
STAGE = re.compile(r"STAGE (?P<stage>\d+): (?:(?P<matches>\d+) matches|(?P<world>the world)), (?P<players>\d+) players, "
                   r"rtt p50 (?P<p50>-?\d+)ms p90 (?P<p90>-?\d+)ms p99 (?P<p99>-?\d+)ms max (?P<max>-?\d+)ms "
                   r"\((?P<samples>\d+) samples\), (?P<out>\d+) players out of (?:their match|the world); "
                   r"hold (?P<a>\d+)-(?P<b>\d+)")
# A status line: a match server's (with its slots), or the central server's (--status-seconds); either
# says its zones of the MMO since 2026-11-22
STATUS = re.compile(r"status: (\d+) match\(es\) playing(?:, (\d+) of (\d+) slots)?(?:, \d+ zone\(s\))?, (\d+) players; ticks (.*?); "
                    r"CPU ([\d.]+) of (\d+) core\(s\); GC (\d+) collection\(s\), (\d+)ms; heap (\d+)MB of (\d+)MB; "
                    r"(\d+) threads")
TICKS = re.compile(r"p50 (\S+), p99 (\S+), p99\.9 (\S+), worst ([\d.]+)ms late")
# A stage of players crossing (load_driver --mmo --cross)
CROSS = re.compile(r"STAGE (?P<stage>\d+): crossing, (?P<players>\d+) players, (?P<n>\d+) crossings in the hold "
                   r"\((?P<rate>[\d.]+) a second\), in neither zone p50 (?P<p50>-?\d+)ms p99 (?P<p99>-?\d+)ms max (?P<max>-?\d+)ms; "
                   r"refused: (?P<refused>[^;]*); health the same (?P<hs>\d+), more by regeneration (?P<hr>\d+), off (?P<ho>\d+); "
                   r"items the same (?P<is>\d+), off (?P<io>\d+); tally the same (?P<ts>\d+), off (?P<to>\d+); "
                   r"tallies shown right (?P<sr>\d+), wrong (?P<sw>\d+); rtt p50 (?P<r50>-?\d+)ms p99 (?P<r99>-?\d+)ms; "
                   r"(?P<out>\d+) players out of the world; hold (?P<a>\d+)-(?P<b>\d+)")
CROSSINGS = re.compile(r"; (\d+) crossing\(s\)")


def stamp(line):
    """The epoch ms of a `docker logs -t` line, and the rest of it."""
    ts, _, rest = line.partition(" ")
    ts = ts.rstrip("Z")
    if "." in ts:
        head, frac = ts.split(".")
        ts = head + "." + frac[:6]
        when = datetime.datetime.strptime(ts, "%Y-%m-%dT%H:%M:%S.%f")
    else:
        when = datetime.datetime.strptime(ts, "%Y-%m-%dT%H:%M:%S")
    return int(when.replace(tzinfo=datetime.timezone.utc).timestamp() * 1000), rest


def bound_ms(s):
    """'<=2ms' -> 2, '>100ms' -> 1000."""
    m = re.match(r"(<=|>)(\d+)ms", s)
    if not m:
        return 0
    return int(m.group(2)) if m.group(1) == "<=" else 1000


def mib(s):
    """'312.4MiB' / '1.2GiB' -> MiB."""
    m = re.match(r"([\d.]+)([KMG]i?B)", s.strip())
    if not m:
        return 0.0
    n, unit = float(m.group(1)), m.group(2)
    return n / 1024 if unit.startswith("K") else n * 1024 if unit.startswith("G") else n


def crossing_report(out, crosses):
    """--cross: each stage's crossings, and what they cost the central server."""
    central = []
    for line in (out / "central.log").read_text().splitlines():
        m = STATUS.search(line)
        c = CROSSINGS.search(line)
        if m and c:
            t, _ = stamp(line)
            central.append((t, float(m.group(6)), int(c.group(1))))
    stats = []
    for line in (out / "stats.csv").read_text().splitlines():
        parts = line.split(",")
        if len(parts) == 4:
            try:
                stats.append((int(parts[0]) * 1000, parts[1], float(parts[2].rstrip("%"))))
            except ValueError:
                pass
    print((out / "run.txt").read_text().strip() if (out / "run.txt").exists() else "")
    # Everything the central server did over the hold, over its crossings: an upper bound on what one
    # costs it (its sessions' and heartbeats' share is in it: a run without --cross says how much)
    print(f"{'players':>7} {'cross/s':>7} {'neither p50/p99/max':>20} | {'central':>7} {'<=ms/cross':>10} | "
          f"{'zone servers %':>18} {'driver%':>7} | refused; health same/regen/off; items same/off; tally same/off; shown right/wrong")
    for m in crosses:
        a, b = int(m.group("a")), int(m.group("b"))
        # The central server's status windows (10s each, ending at their line) wholly within the hold
        inside = [(cores, n) for t, cores, n in central if a - 500 <= t - 10000 and t <= b + 500]
        cores = sum(c for c, _ in inside) / len(inside) if inside else 0.0
        crossed = sum(n for _, n in inside)
        seconds = 10.0 * len(inside)
        ms_each = cores * seconds * 1000 / crossed if crossed else 0.0
        zones = sorted({n for _, n, _ in stats if n.startswith("gg-load-match") or n.startswith("gg-load-zone")})
        avg = lambda xs: sum(xs) / len(xs) if xs else 0.0
        zone_cpu = "/".join(f"{avg([c for t, n, c in stats if n == z and a <= t <= b]):.0f}" for z in zones)
        drv = avg([c for t, n, c in stats if n == "gg-load-driver" and a <= t <= b])
        print(f"{int(m.group('players')):>7} {float(m.group('rate')):>7.1f} "
              f"{m.group('p50') + '/' + m.group('p99') + '/' + m.group('max') + 'ms':>20} | {cores:>7.3f} {ms_each:>10.2f} | "
              f"{zone_cpu:>18} {drv:>7.0f} | {m.group('refused')}; {m.group('hs')}/{m.group('hr')}/{m.group('ho')}; "
              f"{m.group('is')}/{m.group('io')}; {m.group('ts')}/{m.group('to')}; {m.group('sr')}/{m.group('sw')}")


def main(out):
    out = Path(out)
    stages = []
    crosses = []
    for line in (out / "driver.log").read_text().splitlines():
        m = STAGE.search(line)
        if m:
            stages.append(m)
        c = CROSS.search(line)
        if c:
            crosses.append(c)
    if crosses:
        crossing_report(out, crosses)
        return
    # The server under test: the match server, or with --mmo the central server playing the world
    run = (out / "run.txt").read_text() if (out / "run.txt").exists() else ""
    mmo = "mmo=1" in run
    zone_server = "zone_server=1" in run
    server_log, server_name = ("central.log", "gg-load-central") if mmo and not zone_server else ("match.log", "gg-load-match")
    statuses = []
    for line in (out / server_log).read_text().splitlines():
        m = STATUS.search(line)
        if m:
            t, _ = stamp(line)
            statuses.append((t, m))
    stats = []
    for line in (out / "stats.csv").read_text().splitlines():
        parts = line.split(",")
        if len(parts) == 4:
            t, name, cpu, mem = parts
            try:
                stats.append((int(t) * 1000, name, float(cpu.rstrip("%")), mib(mem.split("/")[0])))
            except ValueError:
                pass

    print((out / "run.txt").read_text().strip() if (out / "run.txt").exists() else "")
    print(f"{'matches':>7} {'players':>7} {'rtt p50/p99/max':>16} {'out':>4} | {'cores':>5} {'/match':>6} "
          f"{'ticks p99':>9} {'p99.9':>6} {'worst':>7} {'GC ms/n':>9} {'heap':>6} {'thr':>4} | {'cg cpu%':>7} {'cg MiB':>7} | "
          f"{'driver%':>7}" + (f" {'central%':>8}" if zone_server else ""))
    for m in stages:
        a, b = int(m.group("a")), int(m.group("b"))
        matches = 1 if m.group("world") else int(m.group("matches"))
        # Status windows (10s each, ending at their line) wholly within the hold: one running past
        # its end would take in the next stage's matches starting
        inside = [s for t, s in statuses if a - 500 <= t - 10000 and t <= b + 500]
        cores = [float(s.group(6)) for s in inside]
        ticks = [TICKS.search(s.group(5)) for s in inside]
        ticks = [t for t in ticks if t]
        p99 = max((bound_ms(t.group(2)) for t in ticks), default=0)
        p999 = max((bound_ms(t.group(3)) for t in ticks), default=0)
        worst = max((float(t.group(4)) for t in ticks), default=0.0)
        gc_ms = sum(int(s.group(9)) for s in inside)
        gc_n = sum(int(s.group(8)) for s in inside)
        heap = max((int(s.group(10)) for s in inside), default=0)
        threads = max((int(s.group(12)) for s in inside), default=0)
        cg = [(c, mem) for t, n, c, mem in stats if n == server_name and a <= t <= b]
        drv = [c for t, n, c, mem in stats if n == "gg-load-driver" and a <= t <= b]
        central = [c for t, n, c, mem in stats if n == "gg-load-central" and a <= t <= b]
        avg = lambda xs: sum(xs) / len(xs) if xs else 0.0
        core = avg(cores)
        print(f"{matches:>7} {int(m.group('players')):>7} {m.group('p50') + '/' + m.group('p99') + '/' + m.group('max'):>16} "
              f"{int(m.group('out')):>4} | {core:>5.2f} {core / max(1, matches):>6.3f} {p99:>7}ms {p999:>4}ms "
              f"{worst:>5.0f}ms {str(gc_ms) + '/' + str(gc_n):>9} {heap:>4}MB {threads:>4} | {avg([c for c, _ in cg]):>7.0f} "
              f"{max((mem for _, mem in cg), default=0):>7.0f} | {avg(drv):>7.0f}" +
              (f" {avg(central):>8.0f}" if zone_server else ""))


if __name__ == "__main__":
    main(sys.argv[1])
