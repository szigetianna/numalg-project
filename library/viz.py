#this file draws all the figures. main.py calls ShowAll() at the end,
import matplotlib.pyplot as plt
import networkx as nx


# 1.  E G O C E N T R I C   N E T W O R K   
def EgoNetwork(G, Title=""):
    #draws the most connected person and everyone within 2 steps of them
    NxG=G.ToNetworkX() #our graph
    if NxG.number_of_edges()==0:
        print(f"{Title}: empty graph, nothing to draw")
        return

    Strength=dict(NxG.degree(weight="weight")) #weighted degree of everyone
    Center=max(Strength, key=Strength.get)   #returns the person, whos strength value is the 
    #largest
    Sub=nx.ego_graph(NxG, Center, radius=2) 

    #center is pinned to (0, 0), the rest arrange themselves around it
    Pos = nx.spring_layout(Sub, pos={Center: (0, 0)}, fixed=[Center],
                           k=0.6, iterations=100, seed=42)

    # seed is set here as the number itself

    #bigger and brighter node = stronger connections
    Strengths = {n: Sub.degree(n, weight="weight") for n in Sub.nodes()}
    Low, High = min(Strengths.values()), max(Strengths.values())
    if High == Low:
        High += 1
    Sizes = {n: 200 + (s - Low) / (High - Low) * 800 for n, s in Strengths.items()}

    #thicker edge = stronger friendship
    Weights = [Sub[u][v]["weight"] for u, v in Sub.edges()]
    WLow, WHigh = min(Weights), max(Weights)
    if WHigh > WLow:
        Widths = [0.5 + (w - WLow) / (WHigh - WLow) * 2.5 for w in Weights]
    else:
        Widths = [1.0] * len(Weights)

    plt.figure(figsize=(10, 10), facecolor="#9EEAEE5B")
    nx.draw_networkx_edges(Sub, Pos, width=Widths, alpha=0.2, edge_color="#555555")

    Others = [n for n in Sub.nodes() if n != Center]
    nx.draw_networkx_nodes(Sub, Pos, nodelist=Others,
                           node_size=[Sizes[n] for n in Others],
                           node_color=[Strengths[n] for n in Others],
                           cmap=plt.cm.RdPu, alpha=0.85, edgecolors="#4F1375")
    nx.draw_networkx_nodes(Sub, Pos, nodelist=[Center],
                           node_size=Sizes[Center] * 1.3,
                           node_color="#86E0F2", edgecolors="#4F1375", linewidths=2)

    #labels only for the center and its direct friends, so it isn't crowded
    Labels = {n: str(n) for n in [Center] + list(NxG.neighbors(Center))}
    nx.draw_networkx_labels(Sub, Pos, labels=Labels, font_size=8, font_weight="bold")
    

    plt.title(f"{Title}: network of person {Center}", fontsize=15)
    plt.axis("off")
    plt.tight_layout()


# 2.  D E G R E E   D I S T R I B U T I O N S
def DegreeDistributions(Full, Models, Sizes):
    Background = "#FEDFFE5B"
    Text = "#4F1375"
    LineColors = ["#610FA0", "#21BE8C", "#CD2291", "#93490C"] #One shade for every N
    

    fig, axes = plt.subplots(1, len(Models), facecolor=Background)
    for ax, Model in zip(axes, Models):
        ax.set_facecolor(Background)
        for N, Color in zip(Sizes, LineColors):
            Dist = Full[(Model, N)]["degree_distribution"]
            ax.plot(list(Dist.keys()), list(Dist.values()), "o-", color=Color, label=f"N = {N}")
        ax.set_title(f"{Model}: degree distribution", color=Text)
        ax.set_xlabel("degree k", color=Text)
        ax.set_ylabel("P(k)", color=Text)
        ax.tick_params(colors=Text)
        ax.legend(labelcolor=Text)


# 3.  S C A L I N G   W I T H   N
def Scaling(Rows, Models):
    Background = "#FEDFE95B"
    Text = "#4F1375"
    ModelColors = {"ER": "#7300BA", "Social": "#BA00A7"}

    fig, axes = plt.subplots(1, 2, facecolor=Background)
    Plots = [("avg_clustering", "clustering_theory", "average clustering"),
             ("avg_path_reachable", "path_theory", "average path length")]

    for ax, (Measured, Theory, Label) in zip(axes, Plots):
        ax.set_facecolor(Background)
        for Model in Models:
            R = [r for r in Rows if r["model"] == Model and r[Measured] is not None]
            Ns = [r["N"] for r in R]
            Color = ModelColors[Model]
            ax.plot(Ns, [r[Measured] for r in R], "o-", color=Color, label=Model)
            if Model == "ER":   # only ER has a theory line (dashed)
                ax.plot(Ns, [r[Theory] for r in R], "--", color=Color, label="ER theory")
        
        ax.set_xscale("log")
        ax.set_title(f"{Label} vs N", color=Text)
        ax.set_xlabel("N", color=Text)
        ax.set_ylabel(Label, color=Text)
        ax.tick_params(colors=Text)
        ax.legend(labelcolor=Text)


# A L L   T O G E T H E R
def ShowAll(Graphs, Rows, Full, Models, Sizes):
    #Graphs: {model: Graph} for the ego pictures (the largest N is too crowded,
    #so main passes the smallest one)
    for Model, G in Graphs.items():
        EgoNetwork(G, Model)
    DegreeDistributions(Full, Models, Sizes)
    Scaling(Rows, Models)
    plt.show()   #opens every window at once