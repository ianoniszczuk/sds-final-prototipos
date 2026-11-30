from barrido import *
if __name__ == "__main__":
    casos = {}
    for Q in (3, 6):
        for en in ("todo", "salida"):
            for modo in ("eta", "p"):
                casos[f"Q{Q}_{en}_{modo}"] = Params(q2=Q, ruido_en=en, modo=modo, t_on2=3000, T=20000)
    tabla(correr("exp1_dinamico", casos))
