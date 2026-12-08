from collections import deque
import gc
import resource
import sys

PAYLOAD_SIZE = 4096  # 4 KB per cycle
WINDOW_SIZE = 2500  # Max live cycles at any moment (~4 MB live data)
ITERATIONS = 150_000


class Node:
    def __init__(self, idx: int):
        self.idx = idx
        self.payload = bytearray(PAYLOAD_SIZE)
        # Create a self-referential cycle so refcounting alone cannot free it
        self.self_ref = self


def get_rss_mb() -> float:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024


def main():
    print(f"Python version : {sys.version}")
    print(f"GC thresholds  : {gc.get_threshold()}")

    live_window = deque(maxlen=WINDOW_SIZE)
    collections = 0
    reclaimed_total = 0

    def gc_callback(phase, info):
        nonlocal collections, reclaimed_total
        if phase == "stop":
            collections += 1
            reclaimed_total += info.get("collected", 0)

    gc.callbacks.append(gc_callback)

    for i in range(ITERATIONS):
        live_window.append(Node(i))

        if (i + 1) % 10_000 == 0:
            print(
                f"Iter {i + 1:>6} | "
                f"Tracked objs: {len(gc.get_objects()):>7} | "
                f"GC runs: {collections:>3} | "
                f"Reclaimed: {reclaimed_total:>6} | "
                f"Peak RSS: {get_rss_mb():>6.1f} MB"
            )

    print(f"Final GC stats : {gc.get_stats()}")


if __name__ == "__main__":
    main()
