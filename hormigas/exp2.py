"""Barrido principal: protocolo dinámico (la fuente rica aparece en t_on2)."""
from barrido import *
if __name__ == "__main__":
    base = dict(t_on2=4000, T=24000)
    casos = {}
    for Q in (4, 6, 12):
        for en in ("todo", "salida"):
            for modo in ("eta", "p"):
                casos[f"din_Q{Q}_{en}_{modo}"] = Params(q2=Q, ruido_en=en, modo=modo, **base)
    for en in ("todo", "salida"):
        for modo in ("eta", "p"):
            casos[f"una_{en}_{modo}"] = Params(fuentes=(1,), ruido_en=en, modo=modo, **base)
            casos[f"est_Q6_{en}_{modo}"] = Params(q2=6, ruido_en=en, modo=modo, t_on2=0, T=24000)
    casos["piso_Q6"] = Params(q2=6, feromona=False, modo="p", **base)
    tabla(correr("exp2_principal", casos, seeds=6))
