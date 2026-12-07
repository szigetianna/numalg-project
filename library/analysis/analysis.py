#for now, we treat graphs as undirected and unweighted

import numpy as np
from collections import deque
from library.graph import Graph

## DEGREE DISTRIBUTIONS
#The degree distribution tells us the probability that 
# a randomly selected node has exactly k neighbours.
def DegreeDistribution(G: Graph):
    Distribution = {}
    N = G.NumberOfNodes()

    for u in G.Nodes():
        k = G.Degree(u)

        # Count how many nodes have degree k
        Distribution[k] = Distribution.get(k, 0) + 1

    # Convert frequencies into probabilities
    for k in Distribution:
        Distribution[k] /= N

    return dict(sorted(Distribution.items()))

##AVERAGE PATH LENGTH
#since the average path length is the average of the shortest paths between all pairs of nodes, 
# we need a shortest path algorithm to find the shortest paths from each node to all other nodes.

# For unweighted graphs, we use breadth-first search (BFS):
# This means that for a source node, we explore its neighbours, then their neighbours, 
# and so on, until we reach all nodes that are reachable from the source.

# SHORTEST PATHS
def BFS(G: Graph, Source):
    Distance = {Source: 0}    
    Sigma = {u: 0 for u in G.Nodes()} # Number of shortest paths from Source to each node
    Sigma[Source] = 1
    Parents = {u: [] for u in G.Nodes()} # Previous nodes along shortest paths
    Order = [] # Order of nodes visited
    Queue = deque([Source])
    while Queue:
        u = Queue.popleft()
        Order.append(u)
        for v in G.Neighbours(u):
            if v not in Distance: # Discover a new node
                Distance[v] = Distance[u] + 1
                Queue.append(v)
            if Distance[v] == Distance[u] + 1: # Found a shortest path through u
                Sigma[v] += Sigma[u]
                Parents[v].append(u)
    return Distance, Sigma, Parents, Order

#now we can use the BFS function to compute the average path length of the graph:
def PathStatistics(G: Graph):
    TotalDistance = 0
    ReachablePairs = 0

    N = G.NumberOfNodes()
    TotalPairs = N * (N - 1)

    for u in G.Nodes():
        Distance, Sigma, Parents, Order = BFS(G, u)
        for v, d in Distance.items():
            if u != v:
                TotalDistance += d
                ReachablePairs += 1

    if ReachablePairs > 0:
        ReachableAverage = TotalDistance / ReachablePairs
    else:
        ReachableAverage = None

    if TotalPairs == 0:
        Average = None
        ReachableFraction = None

    elif ReachablePairs == TotalPairs:
        Average = ReachableAverage
        ReachableFraction = 1.0

    else:
        Average = float("inf")
        ReachableFraction = ReachablePairs / TotalPairs

    return {
        "average_path_length": Average,
        "reachable_average": ReachableAverage,
        #we need reachable average because if the graph is disconnected, 
        # the average path length is infinite, but we can still compute 
        # the average of the reachable pairs
        "reachable_fraction": ReachableFraction
    }

##CLUSTERING COEFFICIENT
#this measures how interconnected a node's neighbours are.
#the formula is C(u) = 2 * E(u) / (k(u) * (k(u) - 1))
#where E(u) is the number of edges between the neighbours of u, 
# and k(u) is the degree of u.
def ClusteringCoefficient(G: Graph):
    Clustering = {}
    for u in G.Nodes():
        Neighbours = G.Neighbours(u)
        k = len(Neighbours)        
        if k < 2:    # A node needs at least two neighbours to participate in a triangle
            Clustering[u] = 0.0
            continue
        Links = 0
        for i in range(k):  # Check every pair of neighbours once
            for j in range(i + 1, k):
                if G.HasEdge(Neighbours[i], Neighbours[j]):
                    Links += 1
        PossibleLinks = k * (k - 1) / 2
        Clustering[u] = Links / PossibleLinks
    return Clustering

##CENTRALITY MEASURES
#Centrality measures describe how important individual nodes are within a network. 
# Importance can have different mathematical definitions.

#Degree centrality: how many direct connections a node has, aka degree of the node.
def DegreeCentrality(G: Graph):
    Centrality = {}
    N = G.NumberOfNodes()
    for u in G.Nodes():
        if N > 1:
            Centrality[u] = G.Degree(u) / (N - 1)
        else:
            Centrality[u] = 0.0
    return Centrality

#Betweenness centrality: how many groups of nodes a node connects, aka how many shortest paths pass through the node.
def BetweennessCentrality(G: Graph):
    Nodes = G.Nodes()
    N = len(Nodes)
    Centrality = {u: 0.0 for u in Nodes}
    if N <= 2:
        return Centrality
    for s in Nodes:
        Distance, Sigma, Parents, Order = BFS(G, s)
        Dependency = {u: 0.0 for u in Order}
        for w in reversed(Order):  # process nodes in reverse BFS order
            for v in Parents[w]:
                Dependency[v] += (Sigma[v] / Sigma[w]) * (1 + Dependency[w])
            if w != s:
                Centrality[w] += Dependency[w]
    # Normalize the accumulated scores:
    Scale = 1 / ((N - 1) * (N - 2))
    for u in Nodes:
        Centrality[u] *= Scale
    return Centrality

#Eigenvector centrality: how many important nodes are neighbours of the node.
#this is a complicated problem, explanation is in readme.md

def EigenvectorCentrality(G: Graph, Tol=1e-8, MaxIter=1000):
    Nodes = G.Nodes()
    N = len(Nodes)
    if N == 0:
        return {}

    # Associate each node with a vector index
    Index = {u: i for i, u in enumerate(Nodes)}

    NeighbourIndices = [
        [Index[v] for v in G.Neighbours(u)]
        for u in Nodes
    ]

    # Initial normalized vector
    X = np.ones(N) / np.sqrt(N)

    for _ in range(MaxIter):
        NewX = X.copy() # Copying X implements the identity term      
        for i in range(N):  # Calculate (A + I)X
            NewX[i] += sum(X[j] for j in NeighbourIndices[i])

        # Normalize the vector
        NewX /= np.linalg.norm(NewX)

        # Check convergence
        if np.linalg.norm(NewX - X) < Tol:
            return {
                u: float(NewX[i])
                for i, u in enumerate(Nodes)
            }
        X = NewX
    raise RuntimeError("Eigenvector centrality did not converge")

#################################
##FINAL FUNCTION TO COMPUTE ALL STATISTICS
def AnalyzeGraph(G: Graph):
    Clustering = ClusteringCoefficient(G)
    Results = {
        "nodes": G.NumberOfNodes(),
        "edges": G.NumberOfEdges(),
        "mean_degree": G.MeanDegree(),

        "degree_distribution": DegreeDistribution(G),

        "clustering": Clustering,
        "average_clustering": AverageClustering(
            G, Clustering
        ),

        "degree_centrality": DegreeCentrality(G),
        "betweenness_centrality": BetweennessCentrality(G),
        "eigenvector_centrality": EigenvectorCentrality(G)
    }
    Results.update(PathStatistics(G))
    return Results