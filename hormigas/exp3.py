"""Etapa 7: otro ángulo entre fuentes (θ = 180°) y elección proporcional (Deneubourg)."""
from barrido import *
if __name__ == "__main__":
    base = dict(t_on2=4000, T=24000, ruido_en="salida")
    casos = {
        "theta180_Q12_eta": Params(q2=12, theta=np.pi, modo="eta", **base),
        "theta180_Q12_p": Params(q2=12, theta=np.pi, modo="p", **base),
        "prop_Q4_p": Params(q2=4, eleccion="prop", modo="p", **base),
        "prop_Q6_p": Params(q2=6, eleccion="prop", modo="p", **base),
    }
    tabla(correr("exp3_variantes", casos, seeds=4))
