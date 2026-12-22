"""Fran científico loco desde hojas/fran.png (fondo magenta, una animación por fila):
  espera (4) · invento (7) · mezcla (6) · explosión (6) · caminar (8) · dormido (4)
  y hojas/fran_podio.png: el invento funciona (1.º) · le explota el experimento (4.º), 20 cuadros c/u

Uso:  python fran.py hojas/fran.png salida/fran
"""
import sys, os
from magenta import procesar

# Pasos de cada animación: (cuadro de la hoja desde 0, duración en ms, movimiento).
# Los cuadros son poses; lo que pasa entre una y otra lo mueve el motor (MOVIMIENTOS en avatars/engine.js).
INVENTO = [        # mezcla, se enciende, lo levanta, salta dos veces y cae sentado; se acomoda y vuelve a empezar
    (0, 900, 'respira'), (1, 550, ''), (2, 350, ''), (3, 700, ''), (4, 550, 'tiembla:.6'), (5, 500, 'tiembla:.6'),
    (6, 320, ''), (7, 320, ''), (8, 1100, 'mece:2'), (9, 220, 'agacha'),
    (10, 260, 'salto:22'), (11, 260, 'salto:22'), (9, 200, 'cae'), (10, 290, 'salto:30'), (11, 290, 'salto:30'),
    (12, 1100, 'cae'), (13, 480, ''), (14, 300, ''), (15, 650, ''), (16, 500, 'respira'), (17, 700, 'respira')]
HULK = [           # mezcla, toma, se transforma, ruge, golpea el piso y vuelve mareado a ser él
    (0, 900, 'respira'), (1, 350, ''), (2, 700, ''), (3, 400, ''), (4, 450, ''), (5, 600, 'respira'), (6, 400, ''),
    (7, 900, 'suspira'), (8, 750, 'tiembla:1'), (9, 500, 'tiembla:1.3'), (10, 550, 'tiembla:1.6'), (11, 400, 'cae'),
    (12, 450, 'cae'), (13, 1500, 'tiembla:.7'), (12, 200, 'agacha'), (13, 420, 'salto:18'), (14, 950, 'cae'),
    (15, 800, 'respira:2'), (16, 650, 'tiembla:.5'), (17, 1200, 'mece:2.5'), (18, 550, ''), (19, 700, 'respira')]
EXPLOSION = [      # sin el cuadro 15: en la hoja el frasco quedó vacío y transparente
    (0, 1100, 'respira:1.5'), (1, 600, 'mece:1.5'), (2, 500, ''), (3, 450, ''), (4, 600, 'respira'), (5, 700, ''),
    (6, 450, 'tiembla:.5'), (7, 450, 'tiembla:1'), (8, 700, 'tiembla:1.7'), (9, 320, 'cae'), (10, 900, 'suspira'),
    (11, 1200, 'cae'), (12, 1000, 'respira:1.5'), (13, 800, 'tiembla:.7'), (14, 650, ''), (16, 800, 'suspira'),
    (17, 900, 'respira:1.5')]
ESPERA = [         # respira siempre, burbujea el frasco y pestañea cada tanto (una vez doble)
    (0, 1300, 'respira'), (3, 1300, 'respira'), (1, 130, 'respira'), (0, 1500, 'respira'), (3, 1500, 'respira'),
    (1, 110, 'respira'), (3, 130, 'respira'), (1, 110, 'respira')]
DORMIDO = [        # lee, cabecea, se despierta, y al final se duerme sobre el libro
    (0, 2200, 'respira'), (1, 700, 'suspira'), (0, 1000, 'respira'), (1, 500, ''), (2, 900, 'suspira'),
    (3, 5200, 'respira:2'), (2, 400, '')]
procesar(sys.argv[1], sys.argv[2],
    filas=['espera', 'invento', 'mezcla', 'explosion', 'caminar', 'dormido'],
    cuadros=[4, 7, 6, 6, 8, 4],
    referencia=('espera', 0),
    igualar={'caminar': 'caminar', 'hulk': 'hulk', 'exito': 'exito', 'explota': 'exito'},
    sin_tinte=['hulk'],
    extras=[dict(src=os.path.join(os.path.dirname(sys.argv[1]), 'fran_hulk.png'), filas=['hulk'], cuadros=[20], por_columnas=['hulk']),
            dict(src=os.path.join(os.path.dirname(sys.argv[1]), 'fran_podio.png'), filas=['exito', 'explota'], cuadros=[19, 19], grilla=['exito', 'explota'],
                 tapar=[(0, 0, 2172, 128)])],   # fuegos artificiales y confeti (el confeti ya lo pone el podio)
    poses={'parado': ('espera', 0), 'caminando': ('caminar', 2), 'festejo': ('exito', 10), 'sentado': ('dormido', 0)},
    anims={
        'invento':   dict(fila='exito',     titulo='su invento funciona', ms=200, pausa=1400, anclaje='talon', secuencia=INVENTO),
        'hulk':      dict(fila='hulk',      titulo='se toma la mezcla y se vuelve Hulk', ms=200, pausa=1500, anclaje='talon', secuencia=HULK),
        # el último cuadro de la hoja (parado) no cierra el bucle: se usan los 18 primeros
        'explosion': dict(fila='explota',   titulo='le explota el experimento', ms=200, pausa=1400, anclaje='talon', secuencia=EXPLOSION, hasta=18),
        'espera':  dict(fila='espera',  titulo='espera', ms=600, pausa=600, secuencia=ESPERA),
        'dormido': dict(fila='dormido', titulo='se queda dormido', ms=700, pausa=2400, secuencia=DORMIDO),
    },
    podio={'gana': 'invento', 'otro': 'hulk', 'ultimo': 'explosion'},
    prev='salida/prev_fran.png')
