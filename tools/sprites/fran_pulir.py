"""Limpia los cuadros de Fran ya pixelados (se corre después de pixelize.py y antes de empaquetar.py):
  - los restos rosados del fondo magenta: en el fuego y los brillos pasan a naranja, en el humo a gris y en el
    resto toman el color del dibujo que tienen al lado
  - el líquido violeta de los frascos, que quedó agujereado al quitar el fondo, se vuelve a llenar
  - se borran los efectos que quedaron cortados (papel picado, chispas y rayitas sueltas)
  - se corrige en horizontal los cuadros donde el cuerpo quedó corrido (Hulk crece desde el centro, no hacia un lado)

Uso:  python fran_pulir.py salida/fran
Los números de cuadro van desde 0; las zonas son (x0, y0, x1, y1) en píxeles del cuadro sin correr.
"""
import sys, os, glob, numpy as np
from PIL import Image
from scipy import ndimage as nd

# pieza suelta más chica que se conserva en cada cuadro (las figuras tienen miles de píxeles)
MINIMO = {
    'invento': {3: 12, 5: 12, 6: 12, 7: 12, 8: 12, 9: 200, 10: 200, 11: 200},
    'hulk': {4: 10, 6: 40, 7: 40, 9: 60, 10: 65, 14: 10, 15: 200, 16: 200, 17: 25},
    'explosion': {0: 10, 3: 40, 5: 10, 6: 10, 7: 12, 8: 20, 9: 20, 10: 20, 11: 20, 12: 20, 13: 30},
    'dormido': {1: 10},
}
# piezas sueltas con el centro a la izquierda de esta columna: pedazos de efectos del cuadro vecino
BORRAR_IZQ = {'invento': {7: 45, 8: 45}}
# zonas donde se borra lo rojizo: gotas debajo del frasco y chispas pegadas al pelo
MANCHAS = {'invento': {0: (60, 95, 72, 100), 7: (0, 25, 10, 50), 18: (60, 95, 72, 100)}, 'explosion': {4: (62, 108, 74, 114)}}
FUEGO = {'invento': range(5, 10), 'hulk': [6, 7, 8, 13, 14, 17], 'explosion': [6, 7, 8, 9]}
HUMO = {'explosion': [0, 10, 11, 12, 13]}
FRASCO = {
    'espera': {0: (50, 55, 69, 76), 1: (50, 55, 69, 76), 3: (50, 55, 69, 76)},
    'explosion': {0: (75, 92, 87, 105), 11: (75, 92, 87, 105), 16: (72, 85, 85, 108), 17: (70, 85, 84, 108)},
}
LENGUA = {                                         # bocas abiertas: ahí el rosa es de verdad
    'invento': {10: (40, 52, 55, 66), 11: (40, 66, 53, 80)}, 'explosion': {2: (54, 86, 69, 98)},
    'hulk': {12: (47, 40, 67, 59), 13: (42, 40, 61, 59), 14: (57, 62, 76, 79), 15: (54, 48, 71, 63)},
}
MOVER = {                                          # cuadro → píxeles a la derecha
    'hulk': {8: -9, 11: -6, 12: -13, 13: -12, 14: -26, 15: -19, 16: -22},
    'explosion': {3: 7, 4: 7, 5: 7, 6: 7, 7: 7, 8: 7, 9: 9, 10: 2, 13: 2, 16: 2, 17: 3},
    'dormido': {1: 3, 2: 3, 3: 7},
}
MARGEN = {'hulk': (14, 0), 'explosion': (0, 3), 'dormido': (0, 8)}      # columnas que se agregan (izquierda, derecha) para poder correrlos
VIOLETA, VIOLETA_CLARO = (150, 40, 190), (196, 84, 226)
OCHO = np.ones((3, 3))


def limpiar(a, anim, i):
    de = lambda tabla, si_no=None: tabla.get(anim, {}).get(i, si_no)
    a = a.copy(); vis = a[..., 3] > 0
    yy, xx = np.indices(vis.shape)
    lab, n = nd.label(vis, OCHO)
    tam = nd.sum(vis, lab, range(n + 1))
    if n > 1:
        cx = np.array([0] + [c[1] for c in nd.center_of_mass(vis, lab, range(1, n + 1))])
        fuera = (tam < de(MINIMO, 0)) | ((cx < de(BORRAR_IZQ, 0)) & (tam < 1000))
        vis &= ~fuera[lab]
    c = a[..., :3].astype(float); r, g, b = c[..., 0].copy(), c[..., 1].copy(), c[..., 2].copy()
    if (z := de(MANCHAS)):
        vis &= ~((xx >= z[0]) & (yy >= z[1]) & (xx < z[2]) & (yy < z[3]) & (r - g > 40))

    rosa = vis & (r - g > 25) & (b - g > 15)
    if (z := de(LENGUA)):
        rosa &= ~((xx >= z[0]) & (yy >= z[1]) & (xx < z[2]) & (yy < z[3]))
    if (z := de(FRASCO)):
        zona = (xx >= z[0]) & (yy >= z[1]) & (xx < z[2]) & (yy < z[3])
        hueco = nd.binary_fill_holes(vis) & ~vis & zona
        liquido = hueco | (rosa & zona)
        rosa &= ~zona
        c[liquido] = VIOLETA
        c[liquido & ~np.roll(liquido, 1, axis=0)] = VIOLETA_CLARO      # la superficie, más clara
        vis = vis | hueco
    L = r * .3 + g * .59 + b * .11
    if i in FUEGO.get(anim, ()):
        vivo = rosa & (r > 150)
        c[..., 1][vivo] = np.maximum(g, r * .58)[vivo]; c[..., 2][vivo] = (r * .22)[vivo]
        rosa &= ~vivo
    elif i in HUMO.get(anim, ()):
        rosa |= vis & (tam[lab] < 1000) & (r - g > 25)    # volutas sueltas: grises enteras
        for k, f in enumerate((1.05, 1.03, .95)): c[..., k][rosa] = (L * f + 18)[rosa]
        rosa &= False
    if rosa.any():
        iy, ix = nd.distance_transform_edt(~(vis & ~rosa), return_distances=False, return_indices=True)
        c[rosa] = c[iy[rosa], ix[rosa]]
    out = np.dstack([c.round().clip(0, 255).astype(np.uint8), np.where(vis, 255, 0).astype(np.uint8)])
    out[~vis] = 0
    return out


def correr(a, anim, i):
    izq, der = MARGEN.get(anim, (0, 0))
    a = np.pad(a, ((0, 0), (izq, der), (0, 0)))
    dx = MOVER.get(anim, {}).get(i, 0)
    if dx:
        assert not (a[:, -dx:, 3] if dx > 0 else a[:, :-dx, 3]).any(), f'{anim} {i}: el dibujo se sale del cuadro'
        a = np.roll(a, dx, axis=1)
    return a


if __name__ == '__main__':
    base = sys.argv[1]
    for f in glob.glob(os.path.join(base, '**', '*.png'), recursive=True):
        anim, num = os.path.basename(os.path.dirname(f)), os.path.basename(f)[:-4]
        im = np.array(Image.open(f).convert('RGBA'))
        if num.isdigit(): im = correr(limpiar(im, anim, int(num) - 1), anim, int(num) - 1)
        else:
            im = limpiar(im, *(('espera', 0) if num == 'parado' else ('pose', 0)))
            if num == 'festejo':                   # sin el papel picado, y recortada de nuevo
                im = limpiar(im, 'invento', 9); ys, xs = np.where(im[..., 3]); im = im[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        Image.fromarray(im, 'RGBA').save(f, optimize=True)
    print(f'{base}: limpio')
