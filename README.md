# numalg-project
Our chosen topic is graph exploration and analysis. We have a previous project as a source and the plan is to further advance that work, using some ideas both from the given pdf and of our own..

## Starting Plan
1. fix issues in current code, improve and understand
2. implement analysis steps listed in the project ideas from moodle
3. visualsss
4. try this on another graph model chosen from moodle project ideas
## Setup
Install the necessary libraries
    python -m pip install networkx matplotlib numpy

## Structure
-`library/graph.py` – the  `Graph` class
-`library/generators/` – network generators
-`library/analysis/` - metrics will go here
-`library/social/` - social model 
-`1.py` – original social model script THIS WILL NEED UPDATES

### The Graph class
All generators return a `Graph` and all analysis functions take one as a parameter.

### Storage of Graph class
- An undirected graph stored as a dictionary of dictionaries, `{node: {neighbour: weight}}`. 
- Every edge is stored in both directions.

### Methods of Graph class
| Method : what it does |
|`Graph(n)` : new graph with nodes [0 ... n-1] and no edges |
|`AddNode(u)` : adds node `u` if it doesn't exist yet |
|`AddEdge(u, v, w=1.0)` : connects `u` and `v` with weight `w` (no self-loops ; overwrites an existing weight) |
| `RemoveEdge(u, v)` : checks if the node exists ; deletes if it does |
|`HasEdge(u, v)` : True if `u` and `v` are connected |
|`Neighbours(u)` : list of `u`'s neighbours |
|`Degree(u)` : number of neighbours of `u`|
|`Nodes()` : list of all nodes |
|`Edges()` : list of `(u, v, w)`, each edge once|
|`NumberOfNodes()` / `NumberOfEdges()` : counts nodes and edges respectively |
|`MeanDegree()`  : average number of neighbours |
|`ToNetworkX()` : creates a copy as a networkx graph |

### The SocialModel class
Our own network model, refactored from the original code on top of the `Graph` class.
Each person has `N_Traits` many traits (0 or 1). People with similar traits are more likely to become friends (homophily).

### How it works --> brief
- **Similarity matrix** `Sim[i, j]`: The traits i and j have in common(0–1), computed once at the start with numpy.
- **Initial links**: each pair connects with probability `BaseP*(1+Alpha*Sim[i, j])`. With `BaseP=3/N` the mean degree is about 6.
- **One round** (`Step()`): N events (everyone acts about once), then decay.
  -*Random meeting*: with probability `RandomMeetP`, a person meets someone similar.
  -*Triadic closure*: i meets friend j, who introduces friend k --> i and k become friends with probability `PTriad`.
  -*Decay*: every weight is multiplied by `Decay`if the two don't meet, and friendships below `Threshold` are deleted.
- **Weights** are the strengths of the friendships. New friendships start at a random 0.5–1.5. `Strengthen` grows them to an upper limit: `w+Amount*(1-w /W_Max)`, so they never exceed `W_Max`.

### Structure of SocialModel class
  1. __init__(self_graph_seed, number_of_nodes, number_of_traits, and other parameters that are explained in the file)
    -calls CreateInitialLinks
 
  2.helper functions: 
          **LinkProbability**
          **NewWeight**
          **Strengthen**
          **PickWeightedFriend**
          **AddorStrengthen**
          **CreateInitialLinks**

  3. model functions: 
          **Randommeeting** (only based on similarity)
          **TriadicClosure** (homophily)
          **DecayandDelete** (every friendship decays, then the too weak ones disappear)

  4. **Run** function: calls Step, Steps times
      **Step** function: calls
        - random meeting function 
        - triadic closure function
        - decay and delete function
        - tracks how many times we ran a step
  5. All of these functions are attributes of the class.

### Analysis
The analysis module calculates mathematical and structural properties of the generated graphs. All algorithms are implemented independently using our own `Graph` class.
For now, we treats graphs as undirected and unweighted, allowing consistent comparisons between different graph generation models.

## Module Structure

| `DegreeDistribution()` | Calculates the probability distribution of node degrees. |
| `BFS()` | Finds shortest paths using breadth-first search. |
| `PathStatistics()` | Calculates average shortest path lengths and reachability. |
| `ClusteringCoefficient()` | Calculates the local clustering coefficient of each node. |
| `AverageClustering()` | Calculates the mean clustering coefficient. |
| `DegreeCentrality()` | Measures importance based on direct connections. |
| `BetweennessCentrality()` | Measures importance based on shortest paths. |
| `EigenvectorCentrality()` | Measures importance based on neighbouring nodes' importance. |
| `AnalyzeGraph()` | Collects all calculated properties into a dictionary. |

### 1. Degree Distribution

Describes how degrees are distributed across the nodes of a network.

`P(k) = N_k / N`

- `k`: degree of a node.
- `N_k`: number of nodes with degree k.
- `N`: total number of nodes.

The function counts occurrences of each degree and normalizes them to obtain a probability distribution.

**Output:** dictionary mapping degrees to probabilities.

### 2. Breadth-First Search (BFS)

BFS explores the graph layer by layer, starting from a selected source node. It finds shortest paths in unweighted graphs by visiting nodes in increasing order of their distance from the source.

**Output:**

- `Distance`: shortest distances from the source.
- `Sigma`: number of shortest paths to each node.
- `Parents`: predecessors along shortest paths.
- `Order`: order in which the nodes were processed.

We need this for calculating average path length and betweenness centrality.

### 3. Average Path Length

The average path length measures how many edges must be traversed, on average, to reach one node from another.

`L = Σ d(u,v) / (N(N − 1))`, summed over all distinct ordered node pairs.

The algorithm performs BFS from every node and accumulates the shortest path distances.

For disconnected graphs, the following properties are reported separately:

- Average path length over all node pairs, which is infinite if some pairs are disconnected.
- Average path length between reachable nodes.
- Fraction of reachable node pairs.

### 4. Clustering Coefficient

The clustering coefficient measures the tendency of nodes to form interconnected groups and triangles.

**Local clustering coefficient:**

`C(u) = 2T(u) / (k(u)(k(u) − 1))`

- `T(u)`: number of existing connections between the neighbours of node u.
- `k(u)`: degree of node u.

Nodes with fewer than two neighbours receive a clustering coefficient of zero.

**Average clustering coefficient:**

`C = (1/N) Σ C(u)`

A higher clustering coefficient indicates a greater tendency to form tightly connected groups.

### 5. Centrality Measures

Centrality measures describe the structural importance of individual nodes within a network.

#### 5.1. Degree Centrality

Measures the importance of a node based on its number of direct connections.

`C_D(u) = k(u) / (N − 1)`

The degree is normalized by the maximum possible number of connections.

#### 5.2. Betweenness Centrality

Measures how frequently a node lies on shortest paths between other nodes. In other words, identifies nodes that act as bridges between different parts of the network.

`C_B(u) = Σ σ_st(u) / σ_st`

- `σ_st`: total number of shortest paths between nodes s and t.
- `σ_st(u)`: number of those shortest paths passing through node u.

**Implementation: Brandes' algorithm**

1. Perform BFS from each source node.
2. Store shortest path counts and predecessors.
3. Process nodes in reverse BFS order.
4. Accumulate shortest path dependencies.
5. Normalize the resulting centrality scores.

#### 5.3. Eigenvector Centrality

Eigenvector centrality considers not only how many neighbours a node has, but also how important those neighbours are.

Let `A` be the adjacency matrix of the graph:

- `A[i,j] = 1` if nodes i and j are connected.
- `A[i,j] = 0` otherwise.

Let `X` be a vector containing the centrality scores of all nodes.

The centrality of each node is proportional to the sum of the centralities of its neighbours:

`X[i] = (1/λ) Σ A[i,j] X[j]`

In matrix form:

`AX = λX`

This is an eigenvalue problem, where λ is an eigenvalue and X is the corresponding eigenvector of the adjacency matrix.

To obtain non-negative centrality scores, we seek a non-negative eigenvector corresponding to the largest eigenvalue.

**Numerical method: Power Iteration**

Instead of directly calculating the eigenvalues and eigenvectors, we approximate the dominant eigenvector through iteration.

1. Initialize X with equal, normalized centrality scores.
2. Multiply X by the shifted adjacency matrix A + I.
3. Normalize the resulting vector using the Euclidean norm.
4. Calculate the difference between consecutive vectors.
5. Repeat until the difference becomes smaller than a chosen tolerance.

**Iteration formula:**

`X_new = (A + I)X / ||(A + I)X||₂`

The identity matrix I does not change the eigenvectors but helps prevent oscillations, particularly in bipartite graphs.

Since our graph is stored as an adjacency dictionary, the full adjacency matrix does not need to be constructed. Matrix-vector multiplication is performed by summing the centrality scores of neighbouring nodes, which reduces memory usage, especially for large, sparse graphs.

**Parameters:**

| `Tol` | Default value: 10⁻⁸ | Convergence tolerance |
| `MaxIter` | Default value: 1000 | Maximum number of iterations |

**Limitation:** For disconnected graphs, the dominant eigenvector may not be unique, and nodes belonging to components with smaller dominant eigenvalues may receive centrality scores close to zero.

### 6. Combined Graph Analysis

The `AnalyzeGraph(G)` function collects all calculated properties into a single dictionary.

**Returned properties:**

- `nodes`
- `edges`
- `mean_degree`
- `degree_distribution`
- `average_path_length`
- `reachable_average`
- `reachable_fraction`
- `clustering`
- `average_clustering`
- `degree_centrality`
- `betweenness_centrality`
- `eigenvector_centrality`

### main.py
Builds every model for every N, analyses them and passes the results to the plots.

**Settings**
1. `SIZES=[100, 500, 1000]` : graph sizes to test (5000 works, but takes several minutes)
2. `SEED=42` : makes every run reproducible
3. `MEAN_K=6` : target mean degree, the same for every model so they can be compared

**Functions**
| `BuildModels(N)` : returns `{model name: Graph}`. Erdős–Rényi with `p = MEAN_K/(N-1)` and the social model after `20*N` steps |
| `Theory(model, N)` : theoretical predictions (only for ER, `None` for the others) |
| `SummaryRow(model, N, r)` : one row of averages per graph, used by the scaling plot |
| `main()` : the loop over every N and model, then calls `ShowAll()` |

**Theoretical values for Erdős–Rényi**
- Average clustering: `C = p = (k)/(N-1)`, since any two neighbours of a node are connected with probability p.
- Average path length: `L ≈ ln(N) / ln(k)`.

**Data collected in `main()`**
- `rows`: list of dicts, one per graph: `model`, `N`, `avg_clustering`, `avg_path_reachable`, `clustering_theory`, `path_theory`.
- `full`: dict, `(model, N)` --> everything `AnalyzeGraph` returned for that graph.
- `ego_graphs`: dict, model --> graph of the smallest N (larger ones are too crowded to draw).

### Visualization (viz.py)
`ShowAll()` draws every figure, then `plt.show().

- `EgoNetwork(G, Title)` : the most connected person (largest weighted degree) and everyone within 2 steps of them. Bigger, darker circle = stronger connections, thicker edge = stronger friendship. Labels only for the center and its direct friends. One window per model.
- `DegreeDistributions(Full, Models, Sizes)` : P(k) for every model, one line per N 
- `Scaling(Rows, Models)` : average clustering and average path length vs N (log scale), dashed line = ER theory 



### Status 
Graph class: Completed
Social class: Completed
Erdos-Renyi class: Completed, needs checking by Lili
Visualization: Works but not completed
Analysis: Completed, needs checking by Lili
Potential for improvement: 
  --implement other graph model: Missing
Main: Works but not completed

notes: clustering és average clustering 
szín skála
számok meaning in graph
