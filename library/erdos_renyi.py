"""Erdos-Renyi G(N, p) random graph generators."""

import operator
import numpy as np
from library.graph import Graph


def ErdosRenyi(N=500, p=None, Seed=None, method="skip"):
    """Return an undirected G(N, p) graph using our own Graph class.

    If p is omitted, target an expected mean degree of 6 (or the
    largest possible degree for smaller populations).
    method="naive" tests every pair; method="skip" skips absent edges.
    """
    N = operator.index(N)
    if N < 0:
        raise ValueError("N must be non-negative.")
    if p is None:
        p = min(1.0, 6 / (N - 1)) if N > 1 else 0.0
    if not 0 <= p <= 1:
        raise ValueError("p must be between 0 and 1.")
    if method not in ("naive", "skip"):
        raise ValueError("method must be 'naive' or 'skip'.")

    rng = np.random.default_rng(Seed)
    G = Graph(N)

    if method == "naive":
        # Examine every unordered pair exactly once.
        for i in range(N):
            for j in range(i + 1, N):
                if rng.random() < p:
                    G.AddEdge(i, j)

    elif p > 0:
        # The geometric distribution gives the number of trials until
        # the next success, including that successful trial.
        for i in range(N - 1):
            j = i
            while True:
                # Jump directly to the next neighbour of i.
                j += int(rng.geometric(p))
                if j >= N:
                    break
                G.AddEdge(i, j)

    return G
