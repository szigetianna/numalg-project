"""Dynamic social network: homophily, triadic closure, reinforcement and decay."""

import numpy as np
from library.graph import Graph


class SocialModel:
    def __init__(self, N=500, N_Traits=8, levels=2,
                 Alpha=2.0, BaseP=None, RandomMeetP=0.1,
                 PTriad=0.3, Amount=1.0, W_Max=5.0,
                 Decay=0.62, Threshold=0.05, Seed=None):
        # One round consists of N events. Decay is applied once per round.
        if N < 1 or N_Traits < 1 or levels < 1:
            raise ValueError("N, N_Traits and levels must be positive.")
        if not np.isfinite(Alpha) or Alpha < 0:
            raise ValueError("Alpha must be finite and non-negative.")
        if not (0 <= RandomMeetP <= 1 and 0 <= PTriad <= 1):
            raise ValueError("Meeting probabilities must be between 0 and 1.")
        if not (np.isfinite(W_Max) and W_Max >= 1.5 and 0 <= Amount <= W_Max):
            raise ValueError("Require W_Max >= 1.5 and 0 <= Amount <= W_Max.")
        if not (0 <= Decay <= 1 and 0 < Threshold <= W_Max):
            raise ValueError("Require 0 <= Decay <= 1 and 0 < Threshold <= W_Max.")

        self.N = N
        self.Alpha = Alpha
        # Keep the expected initial mean degree close to 6, even if Alpha
        # or the number of trait levels changes. Small graphs may saturate.
        if BaseP is None:
            self.BaseP = min(1.0, 6 / (max(N - 1, 1) * (1 + Alpha / levels)))
        else:
            self.BaseP = BaseP
        if not 0 <= self.BaseP <= 1:
            raise ValueError("BaseP must be between 0 and 1.")

        self.RandomMeetP = RandomMeetP
        self.PTriad = PTriad
        self.Amount = Amount
        self.W_Max = W_Max
        self.Decay = Decay
        self.Threshold = Threshold
        self.Time = 0  # number of completed events

        # A single random generator makes the simulation reproducible.
        self.rng = np.random.default_rng(Seed)
        self.Traits = self.rng.integers(0, levels, size=(N, N_Traits))

        # Matrix[i, j] counts the traits shared by people i and j.
        # Use uint8 for up to 255 traits and a larger type if necessary.
        dtype = np.min_scalar_type(N_Traits)
        Matrix = np.zeros((N, N), dtype=dtype)
        for t in range(N_Traits):
            Column = self.Traits[:, t]
            Matrix += Column[:, None] == Column[None, :]
        self.Sim = Matrix.astype(np.float32) / N_Traits
        del Matrix

        self.G = Graph(N)
        self.CreateInitialLinks()

    # INITIALIZATION

    def CreateInitialLinks(self):
        """Generate initial friendships; examine each unordered pair once."""
        for i in range(self.N - 1):
            # Calculate probabilities for all people j > i at once.
            probabilities = self.LinkProbability(i, slice(i + 1, self.N))
            draws = self.rng.random(self.N - i - 1)
            for offset in np.flatnonzero(draws < probabilities):
                j = i + 1 + int(offset)
                self.G.AddEdge(i, j, self.NewWeight())

    # HELPER FUNCTIONS

    def LinkProbability(self, i, j):
        """Probability of friendship based on trait similarity."""
        p = self.BaseP * (1 + self.Alpha * self.Sim[i, j])
        return np.clip(p, 0.0, 1.0)

    def NewWeight(self):
        """Give a new friendship a weight between 0.5 and 1.5."""
        return self.rng.uniform(0.5, 1.5)

    def Strengthen(self, a, b):
        """Strengthen an existing friendship, approaching W_Max."""
        w = self.G.adj[a][b]
        w = w + self.Amount * (1 - w / self.W_Max)
        self.G.AddEdge(a, b, w)

    def PickWeightedFriend(self, i):
        """Select an existing friend using weight and similarity."""
        friends = self.G.Neighbours(i)
        if not friends:
            return None

        weights = np.array([self.G.adj[i][x] for x in friends])
        Simmys = self.Sim[i, friends]
        Score = weights * (1 + self.Alpha * Simmys)
        if Score.sum() <= 0:
            return None

        return friends[self.rng.choice(len(friends), p=Score / Score.sum())]

    def AddOrStrengthen(self, a, b, p):
        """Strengthen an existing edge, or create one with probability p."""
        if a == b:
            return
        if self.G.HasEdge(a, b):
            self.Strengthen(a, b)
        elif self.rng.random() < p:
            self.G.AddEdge(a, b, self.NewWeight())

    # THE MODEL'S EVOLUTION FUNCTIONS

    def RandomMeeting(self):
        """Attempt a meeting, preferring people with similar traits."""
        if self.N < 2 or self.rng.random() >= self.RandomMeetP:
            return

        i = int(self.rng.integers(self.N))
        # The exponentiation creates a new array; do not modify self.Sim.
        # float64 makes probability normalization more accurate.
        sims = self.Sim[i].astype(np.float64) ** self.Alpha
        sims[i] = 0  # exclude self-meetings, including when Alpha = 0
        if sims.sum() <= 0:
            return

        j = int(self.rng.choice(self.N, p=sims / sims.sum()))
        self.AddOrStrengthen(i, j, self.LinkProbability(i, j))

    def TriadicClosure(self):
        """Interact along i--j--k and possibly close the triangle i--k."""
        i = int(self.rng.integers(self.N))
        j = self.PickWeightedFriend(i)
        if j is None:
            return
        k = self.PickWeightedFriend(j)
        if k is None or k == i:
            return

        self.Strengthen(i, j)
        self.Strengthen(j, k)
        # A mutual friend gives a separate probability of forming an edge.
        self.AddOrStrengthen(i, k, self.PTriad)

    def ApplyDecay(self):
        """Weaken every friendship; remove edges below the threshold."""
        # Edges() returns a list of unique edges, so deletion is safe here.
        for u, v, w in self.G.Edges():
            new_w = w * self.Decay
            if new_w < self.Threshold:
                self.G.RemoveEdge(u, v)
            else:
                self.G.AddEdge(u, v, new_w)

    # SIMULATION CONTROL

    def Step(self):
        """Perform one event. Apply decay after every N events."""
        self.RandomMeeting()
        self.TriadicClosure()
        self.Time += 1

        if self.Time % self.N == 0:
            self.ApplyDecay()

    def Run(self, num_events=None):
        """Evolve the network for num_events (default: 20 rounds)."""
        if num_events is None:
            num_events = 20 * self.N
        if num_events < 0:
            raise ValueError("num_events must be non-negative.")
        for _ in range(num_events):
            self.Step()
        return self.G
