#this file contains the rules on how friendships (nodes on the graph) form
#each person has a set of traits. if two people have similar traits
# theyre more likely to from a frienship
import numpy as np
from library.graph import Graph #importing our graph class

class SocialModel: #initial vallues for the social model class
    def __init__(self, N=500, N_Traits=8, levels=2,
                Alpha=2.0,  # how much similarity matters to form connections
                BaseP=None,    # base link probability, probability of becomming friends
                # before the simmulation <self.CreateInitialLinks()>
                RandomMeetP=0.1,    # chance of a random meeting in one step
                PTriad=0.05,    # chance that a friend of a friend becomes a friend
                Amount=1.0, # how much a meeting will strengthen a friendship
                W_Max=5.0,   #maximum value that a weight can reach
                Decay=0.8,  # after every round each weight is multiplied by this
                Threshold=0.05,   # friendships weaker than this are deleted
                Seed=None ):
        self.N=N # setting attributes of the class
        self.Alpha=Alpha
        if BaseP is None: 
            self.BaseP=3/N
        else:
            self.BaseP=BaseP
        self.RandomMeetP=RandomMeetP
        self.PTriad=PTriad
        self.Amount=Amount
        self.W_Max=W_Max
        self.Decay= Decay
        self.Threshold=Threshold
        self.Time=0

        #we need one random generator for everything so we use a seed, to make it
        #reproducible
        self.rng = np.random.default_rng(Seed)
        # Traits creates one row per person like [0, 1, 1, 0, 1, 0, 0, 1]
        # each number corresponds to a trait, whether they have it or not
        # levels=2 comes from our original code, making having
        # each trait a yes or a no
        self.Traits = self.rng.integers(0, levels, size=(N, N_Traits))


        # creating a similarity matrix 
        Matrix = np.zeros((N, N), dtype=np.uint8)  
        # Matrix[i, j] = number of shared traits between i and j
        #smallest data type is good
        for t in range(N_Traits):
            Column=self.Traits[:, t]
            Matrix += Column[:, None]==Column[None, :] 
            # compare every person with every person
        self.Sim = Matrix.astype(np.float32) /N_Traits
        self.G=Graph(N) #creating a graph /w N nodes

        self.CreateInitialLinks() # creates first friendships at the start

        # H E L P E R <3 F U N C T I O N S

    def LinkProbability(self, i, j): 
        #returns probability of a link forming between i and j
         return self.BaseP * (1 + self.Alpha * self.Sim[i, j])
        
    def NewWeight(self):
        # gives the weight of a new friendship w a random number between (0.5 1.5)
        return self.rng.uniform(0.5, 1.5)
        
    def Strengthen(self, a, b):
        #makes an existing friendship stronger if the two meet again
        w= self.G.adj[a][b]
        w=w+ self.Amount * (1-w /self.W_Max) #new weight cannot be larger than
        # W_Max
        self.G.AddEdge(a, b, w)     
        # AddEdge overwrites the weight in both directions
        
    def PickWeightedFriend(self, i):
    # picks a friend of i, a friend with more weight is more likely to be picked
        friends=self.G.Neighbours(i)
        weights=[]
        for x in friends: # go through each friend of i
            weights.append(self.G.adj[i][x]) 
            # strength of the i–x friendship goes into weight list
        weights=np.array(weights) # list to numpy array, so we can do maths on ti heheh
        Simmys=self.Sim[i, friends] #similarities
        Score=weights * (1 + self.Alpha * Simmys)
        #return a friend of i
        return friends[ self.rng.choice(len(friends), 
                        p= Score /Score.sum())] #turns score into probability
    #random choice choses one a number from len(friends), each with probability p

# T H E    M O D E L ' S   F U N C T I O N S

              

        
        





