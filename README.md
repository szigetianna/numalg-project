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
 
  2. defining helper and model functions, aka the rules (each functions role and method is explained in the .py files with comments)
      - helper functions: 
          **LinkProbability**
          **NewWeight**
          **Strengthen**
          **PickWeightedFriend**
          **AddorStrengthen**
          **CreateInitialLinks**
      - model functions: 
          **Randommeeting** (only based on similarity)
          **TriadicClosure** (homophily)
          **DecayandDelete** (every friendship decays, then the too weak ones disappear)

  3. **Run** function: calls Step, Steps times
      **Step** function: calls
        - random meeting function 
        - triadic closure function
        - decay and delete function
        - tracks how many times we ran a step

### Status 
Graph class: Completed
Social class: Completed
Erdos-Renyi class: Missing
Visualization: Missing
Analysis: Missing

