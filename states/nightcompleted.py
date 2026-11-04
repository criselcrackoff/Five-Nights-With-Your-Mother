from data.sounds import *
from scripts.reset import ResetScript
import time

def night_completed_main(game):

    game.discord.update_rpc(
            state=f"",
            details="Night Finished!"
        )

    game.timer += game.delta_time
    bar_thing=None
    for image in game.images:
        if image.get_id() == "bar_thingy":
            bar_thing = image
            x=bar_thing.get_x()
    x+=25
    bar_thing.set_x(x)
    if bar_thing.get_x() >= 0:
        bar_thing.set_x(-1280)

    if game.timer >= 120 or game.mouse_clicked:
        reset = game.get_script(ResetScript)

        if reset:
            reset.reset(2)