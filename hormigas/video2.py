"""Video lento del motor v2: recinto completo + lupa que sigue a una hormiga.

Uso:  python video2.py <salida.mp4> [--dos] [--q2 Q] [--pasos K] [--seg S] [--seed N]
  --pasos K : pasos de simulación por cuadro (dt = 0,05 s; 30 cuadros/s => xK*1,5)
  --seg S   : duración del video en segundos
"""
import argparse, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from motor2 import P2, Colonia, BUSCA, VUELVE, RECARGA

W, H = 1920, 1080
A = 1080                       # lado del panel del recinto (px)
LUPA = 560                     # lado de la lupa (px)
VENT = 0.60                    # lado de la ventana de la lupa (m)
FPS = 30
FONDO = (14, 14, 18)
C_CASA = np.array([70, 130, 255], np.float32)     # marcador "a casa"
C_COMIDA = np.array([255, 190, 40], np.float32)   # marcador "a comida"
C_BUSCA, C_VUELVE, C_REC = (235, 235, 235), (255, 90, 60), (140, 140, 150)
C_F1, C_F2, C_SEG = (80, 200, 90), (220, 80, 200), (0, 255, 255)
TTF = "/System/Library/Fonts/Helvetica.ttc"


def fuente(n):
    try:
        return ImageFont.truetype(TTF, n)
    except OSError:
        return ImageFont.load_default()


F_T, F_M, F_S = fuente(30), fuente(22), fuente(17)


def campo_rgb(c, sl=None):
    """Compone los dos campos en una imagen RGB (escala log)."""
    Hm = c.H if sl is None else c.H[sl]
    Fm = c.F if sl is None else c.F[sl]
    k = 1.0 / np.log1p(c.p.I0)
    a = (np.log1p(Hm) * k) ** 1.5
    b = (np.log1p(Fm) * k) ** 1.2
    img = np.empty(Hm.shape + (3,), np.float32)
    for ch in range(3):
        img[..., ch] = FONDO[ch] + 0.75 * a * C_CASA[ch] + b * C_COMIDA[ch]
    return np.clip(img, 0, 255).astype(np.uint8)[::-1]      # y hacia arriba


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("salida")
    ap.add_argument("--dos", action="store_true")
    ap.add_argument("--q2", type=float, default=1.0)
    ap.add_argument("--t_on2", type=float, default=540.0)
    ap.add_argument("--pasos", type=int, default=2)
    ap.add_argument("--seg", type=float, default=180.0)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--seguir", type=int, default=-1)
    ap.add_argument("--foto", type=float, nargs="*", default=[])
    ap.add_argument("--L", type=float, default=8.0)
    ap.add_argument("--nido", type=float, nargs=2, default=[1.5, 1.5])
    ap.add_argument("--d1", type=float, default=3.0)
    ap.add_argument("--d2", type=float, default=6.0)
    ap.add_argument("--p_expl", type=float, default=0.0)
    ap.add_argument("--desde", type=float, default=0.0, help="simular sin dibujar hasta este t (s)")
    ap.add_argument("--seguir_f2", action="store_true", help="seguir a la primera que toca la fuente 2")
    a = ap.parse_args()

    kw = dict(seed=a.seed, L=a.L, nido=tuple(a.nido), d1=a.d1, d2=a.d2, p_expl=a.p_expl)
    if a.dos:
        kw.update(fuentes=(1, 2), t_on2=a.t_on2, q2=a.q2)
    p = P2(**kw)
    n_cuadros = int(a.seg * FPS)

    # pasada 1 (sin dibujar): qué hormiga encuentra primero la comida
    seg = a.seguir
    if seg < 0:
        c = Colonia(p)
        quiero = 2 if a.seguir_f2 else 1
        while c.t < (3000 if a.seguir_f2 else 600):
            antes = c.fase.copy()
            c.step()
            nuevo = np.nonzero((antes == BUSCA) & (c.fase == VUELVE) & (c.carga == quiero))[0]
            if nuevo.size:
                seg = int(nuevo[0]); break
        seg = max(seg, 0)

    c = Colonia(p)
    while c.t < a.desde:
        c.step()
    esc = A / p.L
    vel = a.pasos * p.dt * FPS
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "27",
                           "-preset", "medium", "-pix_fmt", "yuv420p", a.salida], stdin=subprocess.PIPE)
    camino = []
    hist = []                                   # entregas por minuto (ventana móvil)
    fotos = {int(t * FPS) for t in a.foto}

    def px(x, y):
        return x * esc, A - y * esc

    for k in range(n_cuadros):
        for _ in range(a.pasos):
            c.step()
        camino.append(tuple(c.pos[seg]))
        camino = camino[-int(90 / (a.pasos * p.dt)):]          # últimos 90 s
        img = Image.new("RGB", (W, H), FONDO)
        img.paste(Image.fromarray(campo_rgb(c)).resize((A, A), Image.BILINEAR), (0, 0))
        d = ImageDraw.Draw(img)

        # --- recinto ---
        for i, col, nom in ((0, C_F1, "fuente 1"), (1, C_F2, "fuente 2")):
            if (i + 1) not in p.fuentes:
                continue
            x, y = px(*c.src[i]); r = p.r_f * esc
            dist = p.d1 if i == 0 else p.d2
            if c.activa(i):
                d.ellipse((x - r, y - r, x + r, y + r), fill=col)
                d.text((x + r + 8, y - 12), f"{nom} ({dist:g} m)", fill=col, font=F_S)
            else:
                d.ellipse((x - r, y - r, x + r, y + r), outline=(110, 110, 110))
                d.text((x + r + 8, y - 12), f"{nom}: aparece en t = {p.t_on2:.0f} s", fill=(120, 120, 120), font=F_S)
        x, y = px(*c.nido); r = max(p.r_nido * esc, 5)
        d.ellipse((x - r, y - r, x + r, y + r), outline=(255, 255, 255), width=2)
        d.text((x - 46, y + r + 6), "hormiguero", fill=(255, 255, 255), font=F_S)
        xs, ys = c.pos[:, 0] * esc, A - c.pos[:, 1] * esc
        ra = max(p.r_horm * esc, 2)
        for i in range(p.N):
            col = (C_BUSCA, C_VUELVE, C_REC)[c.fase[i]]
            d.ellipse((xs[i] - ra, ys[i] - ra, xs[i] + ra, ys[i] + ra), fill=col)
        if len(camino) > 1:
            pts = [px(*q) for q in camino]
            tramo = [pts[0]]
            for q0, q1 in zip(pts, pts[1:]):                 # cortar si reapareció en el nido
                if abs(q0[0] - q1[0]) + abs(q0[1] - q1[1]) > 30:
                    if len(tramo) > 1:
                        d.line(tramo, fill=C_SEG, width=1)
                    tramo = []
                tramo.append(q1)
            if len(tramo) > 1:
                d.line(tramo, fill=C_SEG, width=1)
        x, y = px(*c.pos[seg]); v = VENT * esc / 2
        d.rectangle((x - v, y - v, x + v, y + v), outline=C_SEG, width=2)
        d.line((A - 40 - esc, A - 30, A - 40, A - 30), fill=(255, 255, 255), width=3)
        d.text((A - 40 - esc / 2 - 14, A - 58), "1 m", fill=(255, 255, 255), font=F_S)
        d.line((A, 0, A, H), fill=(60, 60, 70), width=2)

        # --- lupa ---
        X0, Y0 = A + (W - A - LUPA) // 2, 100
        nc = int(round(VENT / p.celda))
        cx, cy = int(c.pos[seg, 0] / p.celda), int(c.pos[seg, 1] / p.celda)
        x0, y0 = cx - nc // 2, cy - nc // 2
        sub = np.zeros((nc, nc, 3), np.uint8); sub[:] = FONDO
        gx0, gx1 = max(x0, 0), min(x0 + nc, c.G); gy0, gy1 = max(y0, 0), min(y0 + nc, c.G)
        if gx1 > gx0 and gy1 > gy0:
            trozo = campo_rgb(c, (slice(gy0, gy1), slice(gx0, gx1)))
            sub[::-1][gy0 - y0:gy1 - y0, gx0 - x0:gx1 - x0] = trozo[::-1]
        img.paste(Image.fromarray(sub).resize((LUPA, LUPA), Image.NEAREST), (X0, Y0))
        e2 = LUPA / VENT
        ox, oy = x0 * p.celda, y0 * p.celda

        def lp(x, y):
            return X0 + (x - ox) * e2, Y0 + LUPA - (y - oy) * e2

        lupa = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lupa)
        for i, col in ((0, C_F1), (1, C_F2)):
            if (i + 1) in p.fuentes and c.activa(i):
                x, y = lp(*c.src[i]); r = p.r_f * e2
                dl.ellipse((x - r, y - r, x + r, y + r), fill=col + (255,))
        x, y = lp(*c.nido); r = p.r_nido * e2
        dl.ellipse((x - r, y - r, x + r, y + r), outline=(255, 255, 255, 255), width=3)
        # cono de muestreo de la hormiga seguida
        x, y = lp(*c.pos[seg]); rs = p.r_s * e2; ang = np.degrees(-c.ang[seg])
        dl.pieslice((x - rs, y - rs, x + rs, y + rs), ang - 45, ang + 45, fill=(0, 255, 255, 38), outline=(0, 255, 255, 120))
        cerca = np.nonzero((np.abs(c.pos[:, 0] - c.pos[seg, 0]) < VENT / 2 + 0.02) & (np.abs(c.pos[:, 1] - c.pos[seg, 1]) < VENT / 2 + 0.02))[0]
        r = p.r_horm * e2
        for i in cerca:
            x, y = lp(*c.pos[i]); col = (C_BUSCA, C_VUELVE, C_REC)[c.fase[i]]
            dl.ellipse((x - r, y - r, x + r, y + r), fill=col + (255,), outline=C_SEG + (255,) if i == seg else None, width=3)
            dl.line((x, y, x + 1.6 * r * np.cos(c.ang[i]), y - 1.6 * r * np.sin(c.ang[i])), fill=(0, 0, 0, 255), width=2)
            if c.fase[i] == VUELVE:
                fx, fy = x + 1.2 * r * np.cos(c.ang[i]), y - 1.2 * r * np.sin(c.ang[i])
                dl.ellipse((fx - 4, fy - 4, fx + 4, fy + 4), fill=C_F1 + (255,) if c.carga[i] == 1 else C_F2 + (255,))
        recorte = lupa.crop((X0, Y0, X0 + LUPA, Y0 + LUPA))
        img.paste(recorte, (X0, Y0), recorte)
        d.rectangle((X0 - 2, Y0 - 2, X0 + LUPA + 1, Y0 + LUPA + 1), outline=C_SEG, width=2)
        d.text((X0, Y0 - 34), f"Lupa: {VENT * 100:.0f} cm × {VENT * 100:.0f} cm, sigue a una hormiga", fill=C_SEG, font=F_M)
        d.line((X0 + 14, Y0 + LUPA - 16, X0 + 14 + 0.1 * e2, Y0 + LUPA - 16), fill=(255, 255, 255), width=3)
        d.text((X0 + 14, Y0 + LUPA - 42), "10 cm", fill=(255, 255, 255), font=F_S)
        est = ("busca comida", "vuelve con comida", "vuelve a recargar")[c.fase[seg]]
        d.text((X0, Y0 + LUPA + 8), f"Hormiga seguida: {est}", fill=(230, 230, 230), font=F_S)

        # --- textos ---
        m, s = divmod(int(c.t), 60)
        d.text((A + 30, 18), f"t = {m:02d}:{s:02d}", fill=(255, 255, 255), font=F_T)
        d.text((A + 250, 24), f"velocidad ×{vel:g}   ·   N = {p.N}" + (f"   ·   p = {p.p_expl:g}" if p.p_expl else ""), fill=(180, 180, 190), font=F_M)
        yb = Y0 + LUPA + 44
        rec60 = [s_ for t_, s_ in c.entregas[-1500:] if t_ > c.t - 60]
        d.text((A + 30, yb), f"Entregas en el último minuto: {len(rec60)}"
               + (f"   (F1: {rec60.count(1)}, F2: {rec60.count(2)})" if a.dos else ""), fill=(255, 255, 255), font=F_M)
        d.text((A + 30, yb + 30), f"Buscan: {np.sum(c.fase == BUSCA)}   Vuelven con comida: {np.sum(c.fase == VUELVE)}"
               f"   Recargan: {np.sum(c.fase == RECARGA)}", fill=(200, 200, 210), font=F_S)
        # leyenda
        yl = yb + 66
        for j, (col, txt) in enumerate(((C_BUSCA, "hormiga que busca"), (C_VUELVE, "hormiga que vuelve con comida"),
                                        (C_REC, "hormiga que vuelve a recargar"))):
            d.ellipse((A + 34, yl + 26 * j + 4, A + 46, yl + 26 * j + 16), fill=col)
            d.text((A + 58, yl + 26 * j), txt, fill=(210, 210, 215), font=F_S)
        for j, (col, txt) in enumerate(((tuple(C_CASA.astype(int)), "feromona «a casa» (la deja la que busca)"),
                                        (tuple(C_COMIDA.astype(int)), "feromona «a comida» (la deja la que vuelve)"),
                                        (C_SEG, "camino de la hormiga seguida (últimos 90 s)"))):
            d.rectangle((A + 430, yl + 26 * j + 4, A + 446, yl + 26 * j + 16), fill=col)
            d.text((A + 456, yl + 26 * j), txt, fill=(210, 210, 215), font=F_S)
        # serie de entregas por minuto
        if k % FPS == 0:
            hist.append(rec60.count(1) * p.q1 + rec60.count(2) * p.q2)
        gx, gy, gw, gh = A + 60, H - 150, W - A - 100, 110
        d.rectangle((gx, gy, gx + gw, gy + gh), outline=(70, 70, 80))
        d.text((gx, gy - 24), "comida por minuto (entregas × calidad)" + (f"   ·   q₂/q₁ = {p.q2 / p.q1:g}" if a.dos else ""), fill=(170, 170, 180), font=F_S)
        mx = max(max(hist), 10)
        if len(hist) > 1:
            d.line([(gx + gw * j / (a.seg - 1), gy + gh - gh * hv / mx) for j, hv in enumerate(hist)], fill=(255, 255, 255), width=2)
        d.text((gx - 52, gy - 4), f"{mx:.0f}", fill=(150, 150, 160), font=F_S)
        if a.dos:
            xo = gx + gw * ((p.t_on2 - a.desde) / (a.pasos * p.dt * FPS)) / (a.seg - 1)
            if xo >= gx:
                d.line((xo, gy, xo, gy + gh), fill=C_F2, width=1)

        ff.stdin.write(img.tobytes())
        if k in fotos:
            img.save(a.salida.replace(".mp4", f"_t{k // FPS:03d}.png"))
    ff.stdin.close(); ff.wait()
    print("hormiga seguida:", seg, " primer hallazgo:", c.primer_hallazgo, " entregas:", len(c.entregas), " perdidas:", len(c.perdidas))


if __name__ == "__main__":
    main()
