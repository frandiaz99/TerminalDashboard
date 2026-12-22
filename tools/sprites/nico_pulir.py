"""Limpia los cuadros de Nico ya pixelados (se corre después de pixelize.py y antes de empaquetar.py):
  - el pelo rojizo de nico_podio.png pasa al marrón de nico.png
  - los restos rosados del fondo magenta toman el color del dibujo que tienen al lado
  - se borran los efectos que quedaron rotos (rayitas y polvo de pocos píxeles)
  - se corrige en horizontal los cuadros donde el cuerpo quedó corrido (el alineado automático toma el píxel
    de más a la izquierda, que puede ser papel picado o un pie en el aire)
  - los cuadros de salto se apoyan en el piso: la altura la pone el motor, de forma continua

Uso:  python nico_pulir.py salida/nico
"""
import sys, os, glob, numpy as np
from PIL import Image
from scipy import ndimage as nd

# cuadros (desde 0) de los que solo quedan las figuras, sin los efectos sueltos
SIN_EFECTOS = {'festejo': [1, 3, 4, 7, 9, 10], 'enojo': [3, 5, 6, 7, 8], 'derrota': [1, 3, 7, 12, 19], 'espera': [1], 'dormido': [2]}
AL_PISO = {'festejo': [3, 4]}
MOVER = {                                          # cuadro → píxeles a la derecha
    'festejo': {3: 12, 4: 11, 5: -16},
    'enojo': {8: 5, 9: -4, 11: -3},
    'derrota': {3: 5, 4: 5, 5: 5, 7: 7, 8: 5, 10: -6},
    'dormido': {0: -2},
}
FIGURA = 150                                       # píxeles: de ahí para arriba es una figura, no un efecto
# marrones del pelo en nico.png, de oscuro a claro: (luminosidad del rojizo, color)
PELO = [(0, (24, 14, 14)), (45, (58, 34, 28)), (70, (84, 50, 37)), (105, (124, 76, 50)), (150, (158, 102, 66))]
PIEL = np.array([226, 134, 80.])
OCHO = np.ones((3, 3))


def luz(c): return c @ np.array([.3, .59, .11])


def limpiar(a, solo_figuras=False, al_piso=False, dx=0):
    a = a.copy(); vis = a[..., 3] > 0
    if solo_figuras:
        lab, n = nd.label(vis, OCHO)
        tam = nd.sum(vis, lab, range(n + 1))
        vis &= tam[lab] >= FIGURA
    c = a[..., :3].astype(float); r, g, b = c[..., 0], c[..., 1], c[..., 2]
    # rojizo/rosado: el azul supera al verde (en la piel y los marrones es al revés)
    rosa = vis & (r - g > 14) & (b - g > 3) & (r >= b * .9)
    L = luz(c)
    # el pelo es la mancha rojiza grande; sus brillos son más rojos (azul apenas por debajo del verde)
    rojo = rosa | (vis & (r - g > 50) & (b - g > -15) & (L < 150))
    lab, n = nd.label(rojo, OCHO)
    tam = nd.sum(rojo, lab, range(n + 1))
    pelo = rojo & (tam[lab] >= 120) & (L < 150)
    resto = rosa & ~pelo
    negro = resto & (L < 60)                       # ojos, boca y contornos: quedan oscuros, sin el tinte
    for i in range(3): c[..., i][negro] = L[negro] * .7
    resto &= ~negro
    for i in range(3): c[..., i][pelo] = np.interp(L[pelo], [p for p, _ in PELO], [k[i] for _, k in PELO])
    claro = resto & (L > 95)                       # brazo teñido: piel con su misma luz
    c[claro] = np.clip(PIEL * (L[claro] / luz(PIEL)).clip(.75, 1.1)[:, None], 0, 255)
    oscuro = resto & ~claro
    if oscuro.any():
        ok = vis & ~oscuro
        iy, ix = nd.distance_transform_edt(~ok, return_distances=False, return_indices=True)
        c[oscuro] = c[iy[oscuro], ix[oscuro]]
    out = np.dstack([c.round().astype(np.uint8), np.where(vis, 255, 0).astype(np.uint8)])
    out[~vis] = 0
    if al_piso:
        d = len(vis) - 1 - np.where(vis.any(1))[0].max()
        out = np.roll(out, d, axis=0)
    if dx:
        assert not out[:, -dx:, 3].any() if dx > 0 else not out[:, :-dx, 3].any(), 'el dibujo se sale del cuadro'
        out = np.roll(out, dx, axis=1)
    return out


if __name__ == '__main__':
    base = sys.argv[1]
    for f in glob.glob(os.path.join(base, '**', '*.png'), recursive=True):
        anim, num = os.path.basename(os.path.dirname(f)), os.path.basename(f)[:-4]
        i = int(num) - 1 if num.isdigit() else -1
        im = limpiar(np.array(Image.open(f).convert('RGBA')), i in SIN_EFECTOS.get(anim, ()), i in AL_PISO.get(anim, ()),
                     MOVER.get(anim, {}).get(i, 0))
        Image.fromarray(im, 'RGBA').save(f, optimize=True)
    print(f'{base}: limpio')
