import cv2, numpy as np, sys
def limpiar(img, bandas):
    h, w = img.shape[:2]; out = img.copy()
    for y0, y1 in bandas:
        a, b = int(h*y0), int(h*y1); roi = img[a:b]
        B, G, R = [roi[:,:,i].astype(int) for i in range(3)]
        blanco = (np.minimum(np.minimum(R,G),B) > 215)
        naranja = (R > 200) & (B < 110) & (R - B > 110) & (G > 90)
        fill = (blanco | naranja).astype(np.uint8)
        oscuro = (np.maximum(np.maximum(R,G),B) < 70).astype(np.uint8)
        cerca = cv2.dilate(oscuro, np.ones((9,9),np.uint8))
        core = fill & cerca
        # quitar ruido: componentes muy chicos
        n, lab, st, _ = cv2.connectedComponentsWithStats(core, 8)
        keep = np.zeros_like(core)
        for i in range(1, n):
            ar, hh = st[i, cv2.CC_STAT_AREA], st[i, cv2.CC_STAT_HEIGHT]
            if 25 <= ar <= 6000 and hh <= 120: keep[lab == i] = 1   # letras, no globos de texto ni cielo
        mask = cv2.dilate(keep, np.ones((15,15),np.uint8))
        full = np.zeros((h, w), np.uint8); full[a:b] = mask*255
        out = cv2.inpaint(out, full, 9, cv2.INPAINT_TELEA)
    return out
if __name__ == "__main__":
    for f in sys.argv[3:]:
        im = cv2.imread(f); y0, y1 = float(sys.argv[1]), float(sys.argv[2])
        cv2.imwrite(f.replace('.jpg', '_limpio.jpg'), limpiar(im, [[y0, y1]]))
