from data.sounds import *
from save.save import get_fromSave


POINTS_PER_AI = 10

# night_type -> puntos (cada hora extra sobre las 6 base vale 125)
NIGHT_LENGTH_POINTS = {
    1: 0,      # Normal    00:00 - 6:00
    2: 250,    # Extendida 00:00 - 8:00
    3: 500,    # XL        22:00 - 8:00
    4: 750     # XXL       20:00 - 8:00
}


def calculate_score(game):

    # Al agregar animatronicos nuevos, sumarlos a esta lista.
    animatronics = (game.maurello, game.furry, game.teddy)

    ai_points = sum(a.get_ai() for a in animatronics) * POINTS_PER_AI

    return ai_points + NIGHT_LENGTH_POINTS[game.night_type]


# (meta, sprite, cancion, sonido final)
RANKS = (
    (0,     "0great_job",   Night_Completed_Funfair2, Funfair_finished),
    (2000,  "1fantastic",   Night_Completed_Funfair3, Funfair_finished),
    (4000,  "2amazing",     Night_Completed_Funfair4, Funfair_finished2),
    (6000,  "3stupendous",  Night_Completed_Funfair5, Funfair_finished2),
    (8000,  "4perfect",     Night_Completed_Funfair6, Funfair_finished2),
    (10000, "5unbeatable",  Night_Completed_Funfair6, Funfair_finished2)
)


def get_rank(score):

    for index in range(len(RANKS) - 1, -1, -1):

        if score >= RANKS[index][0]:
            return index

    return 0


def calculate_energy_bonus(power):
    """Centenas = 500, decenas = 40, unidades = 2. Ej: 99 -> 378."""

    # int() para usar el mismo porcentaje que se ve en pantalla
    power = int(power)

    hundreds, rest = divmod(power, 100)
    tens, units = divmod(rest, 10)

    return hundreds * 500 + tens * 40 + units * 2


def get_highscore():
    return get_fromSave("progress.highscore")

def center_text(text, center_x):
    """Ubica un Text centrado en center_x (coordenadas base 1280x720)."""

    width = text.get_font_object().size(text.get_text())[0]

    text.set_x(center_x - width / text.UI_SCALE / 2)
