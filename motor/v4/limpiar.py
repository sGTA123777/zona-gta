import cv2, numpy as np, sys
K = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
def limpiar(img, bandas):
    h, w = img.shape[:2]; out = img.copy()
    for y0, y1 in bandas:
        a, b = int(h*y0), int(h*y1); roi = img[a:b]
        B, G, R = [roi[:,:,i].astype(int) for i in range(3)]
        mn, mx = np.minimum(np.minimum(R,G),B), np.maximum(np.maximum(R,G),B)
        fill = ((mn > 190) | ((R > 185) & (R - B > 90) & (G > 80))).astype(np.uint8)   # letra blanca o naranja/amarilla
        oscuro = (mx < 80).astype(np.uint8)                                           # contorno/sombra negra
        core = fill & cv2.dilate(oscuro, K(11))
        n, lab, st, _ = cv2.connectedComponentsWithStats(core, 8)
        keep = np.zeros_like(core)
        for i in range(1, n):
            ar, hh = st[i, cv2.CC_STAT_AREA], st[i, cv2.CC_STAT_HEIGHT]
            if 20 <= ar <= 8000 and hh <= 130: keep[lab == i] = 1   # letras, no globos de texto
        if not keep.any(): continue
        zona = cv2.dilate(keep, K(31))                       # alrededor de las letras
        mask = cv2.dilate(keep | (oscuro & zona) | (fill & zona), K(9))   # letras + su contorno y sombra
        full = np.zeros((h, w), np.uint8); full[a:b] = mask * 255
        out = cv2.inpaint(out, full, 11, cv2.INPAINT_TELEA)
    return out
if __name__ == "__main__":
    y0, y1 = float(sys.argv[1]), float(sys.argv[2])
    for f in sys.argv[3:]:
        cv2.imwrite(f.replace('.jpg', '_limpio.jpg'), limpiar(cv2.imread(f), [[y0, y1]]))
