from dataclasses import dataclass
from collections import deque


@dataclass
class Process:
    pid: str
    arrival: int
    burst: int
    remaining: int = 0
    start: int = -1
    finish: int = 0

    def __post_init__(self):
        self.remaining = self.burst


def fcfs(procs):
    t, gantt = 0, []
    for p in sorted(procs, key=lambda x: x.arrival):
        t = max(t, p.arrival)
        p.start, t = t, t + p.burst
        p.finish = t
        gantt.append((p.pid, p.start, p.finish))
    return gantt


def sjf(procs):
    t, gantt, left = 0, [], list(procs)
    while left:
        ready = [p for p in left if p.arrival <= t]
        if not ready:
            t = min(p.arrival for p in left)
            continue
        p = min(ready, key=lambda x: (x.burst, x.arrival))
        left.remove(p)
        p.start, t = t, t + p.burst
        p.finish = t
        gantt.append((p.pid, p.start, p.finish))
    return gantt


def round_robin(procs, quantum=3):
    t, gantt = 0, []
    pending = sorted(procs, key=lambda x: x.arrival)
    q, i = deque(), 0
    while i < len(pending) or q:
        if not q:
            t = max(t, pending[i].arrival)
        while i < len(pending) and pending[i].arrival <= t:
            q.append(pending[i]); i += 1
        p = q.popleft()
        if p.start < 0:
            p.start = t
        run = min(quantum, p.remaining)
        gantt.append((p.pid, t, t + run))
        t += run
        p.remaining -= run
        while i < len(pending) and pending[i].arrival <= t:
            q.append(pending[i]); i += 1
        if p.remaining > 0:
            q.append(p)
        else:
            p.finish = t
    return gantt


def print_gantt(gantt):
    bar, axis = "|", f"{gantt[0][1]:<3}"
    for pid, s, e in gantt:
        w = (e - s) * 2
        bar += pid.center(w) + "|"
        axis += " " * (w + 1 - len(str(e))) + str(e)
    print(bar)
    print(axis)


def report(name, procs, gantt):
    print(f"\n=== {name} ===")
    print_gantt(gantt)
    print(f"{'PID':<5}{'Varis':<7}{'Burst':<7}{'Bitis':<7}{'TAT':<6}{'WT':<6}")
    tw = tt = 0
    for p in sorted(procs, key=lambda x: x.pid):
        tat = p.finish - p.arrival
        wt = tat - p.burst
        tw += wt; tt += tat
        print(f"{p.pid:<5}{p.arrival:<7}{p.burst:<7}{p.finish:<7}{tat:<6}{wt:<6}")
    n = len(procs)
    print(f"Ortalama Bekleme: {tw/n:.2f} | Ortalama Donus: {tt/n:.2f}")
    return tw / n


def main():
    data = [("P1", 0, 8), ("P2", 1, 4), ("P3", 2, 9), ("P4", 3, 5), ("P5", 4, 2)]
    results = {}
    for name, algo in [("FCFS", fcfs), ("SJF", sjf),
                       ("Round Robin (q=3)", lambda p: round_robin(p, 3))]:
        procs = [Process(*d) for d in data]
        g = algo(procs)
        results[name] = report(name, procs, g)
    best = min(results, key=results.get)
    print(f"\nEn dusuk ortalama bekleme suresi: {best} ({results[best]:.2f})")


if __name__ == "__main__":
    main()
