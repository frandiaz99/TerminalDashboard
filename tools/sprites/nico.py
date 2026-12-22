"""Nico desde hojas/nico.png (fondo magenta, una animación por fila):
  trofeo (7, sin usar) · juega con el dino (6, sin usar) · derrota (6, sin usar) · dormido leyendo (4) · espera (4) · dino solo (4)
  y hojas/nico_podio.png: festejo (1.º) · el dino se enoja (2.º/3.º) · tropieza con el dino (4.º), 20 cuadros c/u

Uso:  python nico.py hojas/nico.png salida/nico      (también escribe salida/nico_dino.png, la mascota)
"""
import sys, os
from magenta import procesar
from skin import tone

out = sys.argv[2]

# Pasos de cada animación: (cuadro de la hoja desde 0, duración en ms, movimiento).
# Los cuadros son poses; lo que pasa entre una y otra lo mueve el motor (MOVIMIENTOS en avatars/engine.js).
FESTEJO = [
    (0, 700, 'respira'), (1, 350, ''), (0, 170, 'agacha'),
    (3, 230, 'salto:26'), (4, 230, 'salto:26'), (2, 190, 'cae'),
    (3, 250, 'salto:34'), (4, 250, 'salto:34'), (5, 600, 'cae'),
    (6, 320, 'agacha'), (7, 150, ''), (8, 1500, 'mece:2.5'), (9, 180, ''), (10, 200, ''),
    (11, 320, 'cae'), (12, 1100, 'mece:2.5'), (13, 300, ''), (14, 380, 'agacha'),
    (15, 420, 'salto:16'), (16, 420, 'cae'), (18, 700, 'respira')]
ENOJO = [
    (0, 900, 'respira'), (1, 260, ''), (2, 300, ''), (3, 420, ''), (4, 520, 'tiembla:.5'), (5, 900, 'tiembla:1.1'),
    (6, 320, 'cae'), (7, 300, 'agacha'), (8, 380, 'salto:5'), (9, 450, 'cae'), (10, 350, ''), (11, 1300, 'mece:2'),
    (12, 380, ''), (13, 380, ''), (14, 650, 'mece:2'), (15, 220, ''), (16, 700, 'respira'), (17, 260, ''), (19, 800, 'respira')]
DERROTA = [        # sin el cuadro 6: en la hoja aparece el dino solo
    (0, 1300, 'respira:1.5'), (1, 420, ''), (2, 380, ''), (3, 350, ''), (4, 480, 'agacha'), (5, 420, ''),
    (7, 280, ''), (8, 360, 'salto:14'), (9, 1500, 'cae'), (10, 550, 'cae'), (11, 600, ''), (12, 500, ''),
    (13, 600, 'tiembla:.7'), (14, 700, 'mece:1.5'), (15, 420, ''), (16, 800, 'respira'), (17, 1000, 'suspira'), (18, 900, 'respira:1.5')]
ESPERA = [         # respira siempre y pestañea cada tanto (una vez doble)
    (0, 2600, 'respira'), (2, 130, 'respira'), (0, 3100, 'respira'), (2, 110, 'respira'), (0, 130, 'respira'), (2, 110, 'respira')]
DORMIDO = [        # lee, cabecea, se despierta, y al final se duerme sobre el libro
    (0, 2200, 'respira'), (2, 700, 'suspira'), (0, 1000, 'respira'), (2, 900, 'suspira'), (3, 5200, 'respira:2'), (2, 500, '')]
procesar(sys.argv[1], out,
    filas=['trofeo', 'dino', 'derrota', 'dormido', 'espera', 'dino_solo'],
    cuadros=[7, 6, 6, 4, 4, 4],
    referencia=('espera', 0),
    igualar={'festejo': 'festejo', 'enojo': 'festejo', 'tropiezo': 'festejo'},
    por_columnas=['dino'],
    extras=[dict(src=os.path.join(os.path.dirname(sys.argv[1]), 'nico_podio.png'),
                 filas=['festejo', 'enojo', 'tropiezo'], cuadros=[19, 20, 20], grilla=['festejo', 'enojo', 'tropiezo'])],
    # un tono de piel más oscuro que en la hoja (3.º de la paleta de tonos)
    transformar=lambda a: tone(a, (252, 172, 100), (226, 134, 70), smin=.30, smax=.80),
    poses={'parado': ('espera', 0), 'festejo': ('festejo', 2, 'solo'), 'sentado': ('dormido', 0)},
    anims={
        'festejo': dict(fila='festejo',  titulo='festeja con el dino', ms=200, pausa=1400, anclaje='talon', mascota=True, secuencia=FESTEJO),
        'enojo':   dict(fila='enojo',    titulo='el dino se enoja por él', ms=200, pausa=1200, anclaje='talon', mascota=True, secuencia=ENOJO),
        'derrota': dict(fila='tropiezo', titulo='tropieza con el dino', ms=200, pausa=1400, anclaje='talon', mascota=True, secuencia=DERROTA),
        'espera':  dict(fila='espera',  titulo='espera', ms=600, pausa=600, secuencia=ESPERA),
        'dormido': dict(fila='dormido', titulo='se queda dormido', ms=700, pausa=2400, secuencia=DORMIDO),
    },
    podio={'gana': 'festejo', 'otro': 'enojo', 'ultimo': 'derrota'},
    mascota=('dino_solo', 0, os.path.join(os.path.dirname(out) or '.', 'nico_dino.png')),
    prev='salida/prev_nico.png')
