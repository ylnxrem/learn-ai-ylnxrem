import os
s=str(input())
relative=[i for i in os.listdir('.') if s in i and os.path.isfile(i)]
for i in os.listdir('.'):
    if os.path.isdir(i):
        a=os.path.join('.',i)
        
        rela=[os.path.join(i,x) for x in os.listdir(a) if s in i and os.path.isfile(os.path.join(a,x))]
    relative.extend(rela)








