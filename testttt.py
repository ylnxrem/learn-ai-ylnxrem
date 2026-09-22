class MyZoo:
    def __init__(self,animals=None):
        self.animals=animals or {}
        print('My Zoo!')
    def __str__(self):
        print(self.animals)
    def __eq__(self,other):
        return set(self.animals.keys())==(other.animals.keys())
    def __len__(self):
        return sum(self.animals.values())
myzoooo1 = MyZoo({'pig':1})
myzoooo2 = MyZoo({'pig':5})
print(myzoooo1 == myzoooo2)

