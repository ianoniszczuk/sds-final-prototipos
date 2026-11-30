"""Chequeo: a ruido cero, ¿la colonia queda estable en la fuente 1 cuando aparece la 2?"""
from hormigas import *
from multiprocessing import Pool
def f(s):
    res=simular(Params(q2=6,ruido_en="salida",modo="p",ruido=0,t_on2=6000,T=16000,seed=s,bin=1000))
    return s,res['ent'].astype(int).T.tolist()
if __name__=="__main__":
    for s,e in Pool(8).map(f,range(8)): print(s,e[0],e[1])
