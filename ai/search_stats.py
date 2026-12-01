"""Shared counter so Minimax and Alpha-Beta are compared fairly (no globals)."""
import time


class SearchStats:
    def __init__(self):
        self.nodes_visited = 0
        self.start = time.perf_counter()

    def visit(self):
        self.nodes_visited += 1

    @property
    def elapsed(self):
        return time.perf_counter() - self.start
