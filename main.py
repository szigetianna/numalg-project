from library.generators.social import SocialModel

model = SocialModel(N=100, Seed=42)
G = model.Run(500)

print(G.NumberOfNodes())
print(G.NumberOfEdges())
print(G.MeanDegree())