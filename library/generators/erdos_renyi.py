# unlike in the social model, the probability of
# forming a connection is the same for every pair of nodes

# each edge is created independently of all other edges

import numpy as np
from library.graph import Graph 

# H E L P E R   F U N C T I O N S

def ValidateParameters(N, p):
    # N has to be a non-negative integer
    # because it represents the number of nodes

    if not isinstance(N, (int, np.integer)) or N < 0:
        raise ValueError("N must be a non-negative integer")

    # p represents a probability, therefore
    # it has to be between 0 and 1

    if not 0 <= p <= 1:
        raise ValueError("p must be between 0 and 1")

# G R A P H   G E N E R A T I O N

def ErdosRenyi(N, p, Seed=None):
    # N = number of nodes
    # p = probability of an edge forming
    # Seed makes the graph generation reproducible

    ValidateParameters(N, p)

    rng = np.random.default_rng(Seed)
    # creating our random number generator,
    # just like in the social model

    G = Graph(N)
    # creating a graph with N nodes and no edges

    for i in range(N):
        # go through every node i

        for j in range(i+1, N):
            # go through every node after i
            # this way we only check each pair once
            # and we avoid self-loops

            if rng.random() < p:
                # rng.random() generates a random
                # number uniformly between 0 and 1
                # the probability of it being smaller
                # than p is exactly p

                G.AddEdge(i, j)
                # creating an edge between i and j
                # the default weight is 1.0,
                # as defined in our graph class

    return G
    # returning an instance of our Graph class
    # which can later be analysed and visualized

def ErdosRenyiFast(N, p, Seed=None):

    ValidateParameters(N, p)

    rng = np.random.default_rng(Seed)

    G = Graph(N) # creating an empty graph with N nodes

    if p == 0:
        return G
        # if p is 0, no edges can form
        # geometric distribution also requires p > 0

    for i in range(N):

        j = i
        # starting position for checking neighbours
        # the first possible neighbour is i+1

        while True:

            Skip = int(rng.geometric(p))
            # generates a random integer from the
            # geometric distribution
            # tells us how many positions we have
            # to move until the next successful edge
            # the minimum value is 1

            j = j + Skip
            # jumping directly to the next neighbour
            # instead of checking every node

            if j >= N:
                break
                # we have reached the end of the nodes
                # continue with the next i

            G.AddEdge(i, j)
            # creating the successful connection

    return G
