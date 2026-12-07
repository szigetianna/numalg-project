from library.generators.social import SocialModel

model = SocialModel(N=100, Seed=42)
G = model.Run(500)

print(G.NumberOfNodes())
print(G.NumberOfEdges())
print(G.MeanDegree())

from library.generators.erdos_renyi import ErdosRenyi
from library.generators.erdos_renyi import ErdosRenyiFast

N = 500
p = 6/(N-1)

G = ErdosRenyi(N, p, Seed=42)

print(G.NumberOfNodes())
print(G.NumberOfEdges())
print(G.MeanDegree())

G_fast = ErdosRenyiFast(N, p, Seed=42)
print(G_fast.NumberOfNodes())
print(G_fast.NumberOfEdges())
print(G_fast.MeanDegree())