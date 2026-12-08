import math

from library.generators.erdos_renyi import ErdosRenyiFast
from library.generators.social import SocialModel
from library.analysis.analysis import AnalyzeGraph
from library.viz import ShowAll

# S E T T I N G S
SIZES = [100, 500, 1000]   
SEED = 42
MEAN_K = 6         # target mean degree for every model
RESULTS_DIR = "results"


# M O D E L S
def BuildModels(N):
    # every model returns a Graph with mean degree around MEAN_K
    return {
        "ER": ErdosRenyiFast(N, MEAN_K / (N-1), Seed=SEED),
        "Social": SocialModel(N=N, Seed=SEED).Run(20*N),
    }

# T H E O R Y   V A L U E S
def Theory(model, N):
    # predictions to compare against
    if model== "ER":
        return {
            #strings to use as dictionary keys
            "clustering_theory": MEAN_K /(N-1),              
            # theoretical result: average clustering coefficient = probability of a link
            "path_theory": math.log(N) / math.log(MEAN_K),       
            # theoretical result: average path length ~ ln N / ln k
        }
    # if the model is not ER, we cannot compute the theory, so we return None
    return {"clustering_theory": None, "path_theory": None}

# S U M M A R Y
def SummaryRow(model, N, r):
    clustering=r["clustering"].values()
    row={
        "model":model,
        "N": N,
        "avg_clustering": sum(clustering) / len(clustering),
        "avg_path_reachable": r["reachable_average"],
    }
    row.update(Theory(model, N))
    return row

# M A I N
def main():
    rows=[]
    full= {} #the collection of results and the N s
    ego_graphs={}   # graphs of the smallest N, for the network pictures
    for N in SIZES:
        for model, G in BuildModels(N).items():
            print(f"Analysing {model}, N={N} ...") #just for the effect ofseeing the progress
            r=AnalyzeGraph(G)
            rows.append(SummaryRow(model, N, r))
            full[(model, N)]=r    
            if N == SIZES[0]:
                ego_graphs[model]=G
   

    ShowAll(ego_graphs, rows, full, list(ego_graphs), SIZES)


if __name__ == "__main__":
    main()