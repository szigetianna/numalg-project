"""Run and compare the social and Erdos-Renyi network models."""

from library.social import SocialModel
from library.erdos_renyi import ErdosRenyi

# EXPERIMENT SETTINGS
N = 500
Seed = 42
Rounds = 20
TargetDegree = 6
ERMethod = "skip"  # change to "naive" to test every possible pair


def PrintSummary(name, G):
    """Print a few basic properties using our Graph class."""
    print(f"\n{name}")
    print(f"  Nodes:       {G.NumberOfNodes()}")
    print(f"  Edges:       {G.NumberOfEdges()}")
    print(f"  Mean degree: {G.MeanDegree():.3f}")


def main():
    # 1. Create the initial social network.
    model = SocialModel(N=N, Seed=Seed)
    PrintSummary("Initial social network", model.G)

    # 2. Evolve the social network. Run returns the updated Graph object.
    SocialGraph = model.Run(Rounds * N)
    PrintSummary("Final social network", SocialGraph)
    print(f"  Events:      {model.Time}")

    # 3. Generate an independent random graph with comparable density.
    p = min(1.0, TargetDegree / (N - 1)) if N > 1 else 0.0
    ERGraph = ErdosRenyi(N=N, p=p, Seed=Seed, method=ERMethod)
    PrintSummary("Erdos-Renyi network", ERGraph)
    print(f"  Edge probability: {p:.6f}")
    print(f"  Expected mean degree: {(N - 1) * p:.3f}")

    # Future analysis functions can be called here on either graph.
    # For example: DegreeDistribution(SocialGraph)
    #              DegreeDistribution(ERGraph)

    return SocialGraph, ERGraph


# Run the experiment only when this file is executed directly.
if __name__ == "__main__":
    main()
