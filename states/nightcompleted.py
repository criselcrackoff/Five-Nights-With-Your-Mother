import pygame

from data.sounds import Funfair_finished, Funfair_finished2
from engine.score import RANKS, get_rank, get_highscore, center_text
from save.save import set_fromSave, save_game
from scripts.reset import ResetScript


COUNT_STEP = 5           # puntos por paso (como en UCN)

# 11000 puntos tardan lo mismo que la cancion mas larga (1:05)
POINTS_PER_SECOND = 11000 / 65
STEPS_PER_SECOND = POINTS_PER_SECOND / COUNT_STEP

# Si a la cancion le queda esto o menos, no se reproduce el end
END_BLOCKED_SECONDS = {
    Funfair_finished: 8,       # end_short
    Funfair_finished2: 11      # end_large
}
SLIDE_TIME = 0.5         # el puntaje se desliza a la izquierda
FADE_TIME = 0.5          # aparece la bonificacion
BONUS_PAUSE = 0.4        # pausa antes de sumar la bonificacion
RESULT_HOLD = 2.0        # resultado visible antes de salir
SOUND_VOLUME = 0.3
END_FADE_MS = 200        # cross fade del funfair al end

SCREEN_CENTER_X = 640
SCORE_START_X = SCREEN_CENTER_X    # centro del puntaje al contar
BONUS_GAP = 30           # espacio entre el puntaje y la bonificacion

SPRITES = "./assets/sprites/UCN6AM/"


def start_count(game):

    total = game.score + game.bonus
    new_record = total > get_highscore()

    # Se guarda apenas entra a la pantalla, antes de contar
    if new_record:
        set_fromSave("progress.highscore", total)
        save_game(game.SAVE)

    # Fases: base -> slide -> fade -> bonus -> done
    game.score_count = {
        "phase": "base",
        "shown": 0,
        "bonus_left": game.bonus,
        "steps": 0.0,
        "time": 0.0,
        "rank": 0,
        "can_skip": not new_record
    }


def take_steps(game):
    """Cuantos pasos de conteo tocan en este frame."""

    count = game.score_count
    count["steps"] += game.delta_time * STEPS_PER_SECOND

    steps = int(count["steps"])
    count["steps"] -= steps

    return steps


def set_phase(count, phase):

    count["phase"] = phase
    count["time"] = 0.0
    count["steps"] = 0.0


def update_count(game):

    count = game.score_count
    count["time"] += game.delta_time

    if count["phase"] == "base":

        count["shown"] = min(
            game.score,
            count["shown"] + COUNT_STEP * take_steps(game)
        )

        if count["shown"] >= game.score:
            set_phase(count, "slide")

    elif count["phase"] == "slide":

        if count["time"] >= SLIDE_TIME:
            set_phase(count, "fade")

    elif count["phase"] == "fade":

        if count["time"] >= FADE_TIME + BONUS_PAUSE:
            set_phase(count, "bonus")

    elif count["phase"] == "bonus":

        # Lo que se le quita a la bonificacion se suma al total
        amount = min(count["bonus_left"], COUNT_STEP * take_steps(game))

        count["bonus_left"] -= amount
        count["shown"] += amount

        if count["bonus_left"] <= 0:
            finish_count(game)


def finish_count(game, skipped=False):

    count = game.score_count

    count["shown"] = game.score + game.bonus
    count["bonus_left"] = 0
    set_phase(count, "done")

    end_sound = RANKS[get_rank(count["shown"])][3]
    remaining = game.mixer.remaining(game.CHANNEL_SCORE)

    # En los ultimos segundos se deja que la cancion termine sola,
    # porque ya trae su propio final.
    if remaining > END_BLOCKED_SECONDS[end_sound]:

        game.mixer.crossfade(
            game.CHANNEL_SCORE,
            game.CHANNEL_SCORE_END,
            end_sound,
            volume=SOUND_VOLUME,
            looping=False,
            fade_ms=END_FADE_MS,
            fade_in_ms=END_FADE_MS
        )

    elif skipped and remaining == 0:

        game.mixer.play(
            end_sound,
            volume=SOUND_VOLUME,
            channel=game.CHANNEL_SCORE_END
        )


def show_count(game):

    count = game.score_count
    phase = count["phase"]
    rank = get_rank(count["shown"])

    # Cambiar barra y letras solo al alcanzar una meta nueva
    if rank != count["rank"]:

        count["rank"] = rank
        sprite = RANKS[rank][1]

        game.get_image("bar_thingy").change_image(f"{SPRITES}{sprite}_bar.png")
        game.get_image("wording").change_image(f"{SPRITES}{sprite}.png")

    # Avance del deslizamiento, de 0 a 1
    if phase == "base":
        slide = 0.0
    elif phase == "slide":
        slide = min(1.0, count["time"] / SLIDE_TIME)
    else:
        slide = 1.0

    # Suavizado al inicio y al final
    slide = slide * slide * (3 - 2 * slide)

    # Posiciones finales segun el ancho maximo de cada texto,
    # asi el grupo queda junto, centrado y sin temblar al contar.
    texts = {text.get_subid(): text for text in game.texts}

    score_width = text_width(texts["Score"], str(game.score + game.bonus))
    bonus_width = max(
        text_width(texts["Bonus"], f"+ {game.bonus}"),
        text_width(texts["BonusLabel"], texts["BonusLabel"].get_text())
    )

    score_end_x = SCREEN_CENTER_X - (BONUS_GAP + bonus_width) / 2
    bonus_x = score_end_x + score_width / 2 + BONUS_GAP + bonus_width / 2

    score_x = SCORE_START_X + (score_end_x - SCORE_START_X) * slide

    if phase in ("base", "slide"):
        bonus_alpha = 0
    elif phase == "fade":
        bonus_alpha = 255 * min(1.0, count["time"] / FADE_TIME)
    else:
        bonus_alpha = 255

    for text in game.texts:

        if text.get_subid() == "Score":
            text.set_text(str(count["shown"]))
            center_text(text, score_x)

        elif text.get_subid() == "Bonus":
            text.set_text(f"+ {count['bonus_left']}")
            text.set_alpha(bonus_alpha)
            center_text(text, bonus_x)

        elif text.get_subid() == "BonusLabel":
            text.set_alpha(bonus_alpha)
            center_text(text, bonus_x)

        elif text.get_subid() == "Skip":
            visible = count["can_skip"] and phase != "done"
            text.set_alpha(255 if visible else 0)
            center_text(text, SCORE_START_X)


def text_width(text, content):
    """Ancho en coordenadas base de un contenido con la fuente de text."""

    return text.get_font_object().size(content)[0] / text.UI_SCALE


def night_completed_handle_event(game, event):

    count = game.score_count

    if count is None or count["phase"] == "done" or not count["can_skip"]:
        return

    if event.type == pygame.KEYDOWN and event.key == pygame.K_s:
        finish_count(game, skipped=True)
        show_count(game)


def night_completed_main(game):

    game.discord.update_rpc(
        state="",
        details="Night Finished!"
    )

    bar = game.get_image("bar_thingy")

    # Despues del reset ya no estan las imagenes de esta pantalla
    if bar is None:
        return

    bar.set_x(bar.get_x() + 25)

    if bar.get_x() >= 0:
        bar.set_x(-1280)

    if game.score_count is None:
        start_count(game)

    count = game.score_count

    if count["phase"] != "done":
        update_count(game)
        show_count(game)
        return

    # Esperar a que termine todo el audio antes de volver
    audio_busy = any(
        game.mixer.is_playing(channel)
        for channel in [
            game.CHANNEL_SCORE,
            game.CHANNEL_SCORE_END,
            *game.CHANNEL_SFX
        ]
    )

    count["time"] += game.delta_time

    if audio_busy or count["time"] < RESULT_HOLD:
        return

    reset = game.get_script(ResetScript)

    if reset:
        reset.reset(2)
