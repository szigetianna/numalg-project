#this file contains the rules on how friendships (nodes on the graph) form
#each person has a set of traits. if two people have similar traits
# theyre more likely to from a friendship
import numpy as np
from library.graph import Graph #importing our graph class

class SocialModel: #initial values for the social model class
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

    def AddorStrengthen(self, a, b):
        #if a and b are already friends, strengthen the friendship
        #otherwise, create a new friendship with a random weight
        if self.G.HasEdge(a, b):
            self.Strengthen(a, b)
        else:
            if self.rng.random() < self.LinkProbability(a, b):
                self.G.AddEdge(a, b, self.NewWeight())


    def CreateInitialLinks(self):
        #creates the first friendships at the start of the simmulation
        for i in range(self.N):
            for j in range(i+1, self.N): # only go through each pair once
                if self.rng.random() < self.LinkProbability(i, j):
                    self.G.AddEdge(i, j, self.NewWeight())

# T H E    M O D E L ' S   F U N C T I O N S

    def RandomMeeting(self):
        #random person meets another random person based on similarity, indepent of their existing friendships
        if self.rng.random() < self.RandomMeetP:
            i = self.rng.integers(0, self.N)
            sims = self.Sim[i, :].copy() #copy so we can change it
            sims[i] = 0 # cannot meet yourself
            sims = sims ** self.Alpha #similarity matters more if alpha is bigger
            if sims.sum() > 0: #if there is at least one person to meet
                j = self.rng.choice(self.N, p=sims / sims.sum())
                self.AddorStrengthen(i, j)

    def TriadicClosure(self):
        #a friend of a friend becomes a friend
        if self.rng.random() < self.PTriad:
            i = self.rng.integers(0, self.N)
            friends_i = self.G.Neighbours(i)
            if not friends_i: return #if i has no friends, return
            
            j = self.PickWeightedFriend(i) #pick a friend of i
            friends_j = self.G.Neighbours(j)
            if not friends_j: return #if j has no friends, return

            k = self.PickWeightedFriend(j) #pick a friend of j
            if k == i: return #cannot befriend yourself
            else:
                self.AddorStrengthen(i, k)
                #also strengthen connections i-j and j-k, because they met again
                self.Strengthen(i, j)
     
    def DecayAndDelete(self):
        #at the start of each round, we should start with previous friendships decayed and weak ones destroyyed
        for u, v, w in self.G.Edges(): #go through each friendship
            new_w = w * self.Decay #decay the friendship
            if new_w < self.Threshold: #if it is too weak, delete it
                self.G.RemoveEdge(u, v)
            else:
                self.G.AddEdge(u, v, new_w) #otherwise, update the weight    

    def Step(self):
        self.RandomMeeting()
        self.TriadicClosure()
        self.DecayAndDelete()
        self.Time += 1

    def Run(self, Steps):
        for _ in range(Steps):
            self.Step()
        return self.G

