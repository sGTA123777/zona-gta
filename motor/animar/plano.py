"""Acabado plano tipo novela gráfica deportiva: tonos de borde duro por color + tinta fina. plano(img BGR, esc) -> img"""
import cv2, numpy as np
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def plano(I, esc=3., niveles=(38, 78, 122, 168, 212), suav=1.0, tinta=1.0, quita_gris=True):
    a = I.copy(); k = max(1, esc)
    for _ in range(4): a = cv2.bilateralFilter(a, 9, 34, 3.2 * k * suav)
    a = cv2.medianBlur(a, int(2 * round(1.6 * k * suav)) + 1); q = cv2.cvtColor(a, cv2.COLOR_BGR2LAB).astype(np.float32); L = q[..., 0]; bordes = [(x + y) / 2 for x, y in zip(niveles[:-1], niveles[1:])]; o = np.full_like(L, niveles[0])
    for b, x, y in zip(bordes, niveles[:-1], niveles[1:]): o += (y - x) * ss(L, b - 2.2, b + 2.2)
    cr = np.hypot(q[..., 1] - 128, q[..., 2] - 128)
    # el color de cada zona se empareja: fuera manchas y cachetes rojos
    c = cv2.GaussianBlur(cv2.medianBlur(a, int(2 * round(4 * k)) + 1), (0, 0), 1.2 * k); c = cv2.cvtColor(c, cv2.COLOR_BGR2LAB).astype(np.float32); piel = ss(q[..., 1] - 128, 5, 10) * (1 - ss(q[..., 1] - 128, 34, 42)) * ss(q[..., 2] - 128, 6, 14); q[..., 0] = o; q[..., 1:] = q[..., 1:] * (1 - .5 * piel[..., None]) + c[..., 1:] * .5 * piel[..., None]
    m = piel > .6
    if m.sum() > 500: am, bm = np.median(q[m][:, 1]), np.median(q[m][:, 2]); q[..., 1] += piel * (am - q[..., 1]) * .55 * (np.abs(q[..., 1] - am) < 16); q[..., 2] += piel * (bm - q[..., 2]) * .55 * (np.abs(q[..., 2] - bm) < 16)
    e = cv2.cvtColor(np.clip(q, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    g = cv2.cvtColor(cv2.bilateralFilter(I, 7, 22, 1.4 * k), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255; d = cv2.GaussianBlur(g, (0, 0), .55 * k) - .985 * cv2.GaussianBlur(g, (0, 0), 1.9 * k); t = np.clip(1 + np.tanh(46 * (d + .012)) * (d < -.012), .06, 1); t = 1 - (1 - t) * tinta
    return (e * t[..., None]).astype(np.uint8)
