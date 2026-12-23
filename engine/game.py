import pygame
import time
import random

from data.sounds import *
from data.game_images import *

from engine.images import Images
from engine.animation import Animation
from engine.text import Text

from save.save import *
from engine.score import RANKS

from engine.richpresense import RichPresense
from engine.animatronic import Animatronic
from engine.mixer import MixerMusic

from states.warning_screen import warning_main
from states.custom_night import (custom_night_main,custom_night_handle_event,custom_night_handle_click)
from states.load_night import load_night_main
from states.ingame import ingame_main
from states.gameover import gameover_main
from states.nightcompleted import (night_completed_main,night_completed_handle_event)

from scripts.power import PowerScript
from scripts.cameras import CameraScript
from scripts.mask import MaskScript
from scripts.attackscript import AttackScript
from scripts.reset import ResetScript


class Game:

    def __init__(self):

        pygame.init()
        pygame.font.init()

        # -------------------------
        # Save
        # -------------------------

        self.SAVE = load_save()

        # -------------------------
        # Discord
        # -------------------------

        self.discord = RichPresense()

        # -------------------------
        # Audio
        # -------------------------

        self.mixer = MixerMusic(64)
        self.mixer.connect()

        # -------------------------
        # Resolution
        # -------------------------

        self.BASE_WIDTH = 1280
        self.BASE_HEIGHT = 720

        self.WIDTH = 1280
        self.HEIGHT = 720

        self.UI_SCALE = self.HEIGHT / self.BASE_HEIGHT

        Text.set_ui_scale(self.UI_SCALE)

        print(f"Image Scale: {self.UI_SCALE}")
        # -------------------------
        # Version
        # -------------------------

        self.VERSION = "1.0.3.7"

        # -------------------------
        # Window
        # -------------------------

        self.SCREEN = pygame.display.set_mode(
            (self.WIDTH, self.HEIGHT)
        )

        self.LEFT_BORDER = self.WIDTH * 0.45
        self.RIGHT_BORDER = self.WIDTH * 0.55

        logo = pygame.image.load(
            "./assets/sprites/Icon.png"
        )

        pygame.display.set_icon(logo)

        pygame.display.set_caption(
            f"Five Nights With Your Mother {self.VERSION}"
        )

        # -------------------------
        # FPS
        # -------------------------

        self.show_fps = True
        self.fps_font = pygame.font.SysFont("consolas", 20, bold=True)
        self.fps_timer = 0
        self.fps_value = 0

        # -------------------------
        # Player
        # -------------------------

        self.PLAYER_WIDTH = 40
        self.PLAYER_HEIGHT = 60

        self.MAX_SPEED = 600

        if self.HEIGHT == 1080:
            self.MAX_SPEED = 900

        # -------------------------
        # Audio Channels
        # -------------------------

        self.CHANNEL_MENU = 0
        self.CHANNEL_AMBIENT = 1
        self.CHANNEL_MUSIC = 2
        self.CHANNEL_MASK = 3
        self.CHANNEL_MONITOR = list(range(4,10))
        self.CHANNEL_DOOR = list(range(11, 18))
        self.CHANNEL_SFX = list(range(19, 35))
        self.CHANNEL_VOICE = {}
        self.CHANNEL_SCORE = 35
        self.CHANNEL_SCORE_END = 36

        # -------------------------
        # Fonts
        # -------------------------

        self.FONT_SIZE = [80, 50, 40, 35, 30, 25, 20, 15, 10]
        self.SCORING = self.FONT_SIZE[0]
        self.CLOCK = self.FONT_SIZE[1]
        self.H1 = self.FONT_SIZE[2]
        self.H2 = self.FONT_SIZE[3]
        self.H3 = self.FONT_SIZE[4]
        self.H4 = self.FONT_SIZE[5]
        self.H5 = self.FONT_SIZE[6]
        self.H6 = self.FONT_SIZE[8]
        self.P = self.FONT_SIZE[7]

        # -------------------------
        # Clock
        # -------------------------

        self.clock = pygame.time.Clock()

        self.start_time = time.time()
        self.menu_start_time = time.time()

        self.elapsed_time = 0
        self.menu_elapsed_time = 0
        self.delta_time = 0

        # -------------------------
        # Mouse
        # -------------------------

        self.mouse_x = 0
        self.mouse_y = 0

        self.mouse_clicked = False

        # -------------------------
        # Game States
        # -------------------------

        self.GAMESTATE = "menu"
        self.SUBGAMESTATE = "warningscreen"
        self.MENUSTATE = "fade_in"

        # -------------------------
        # Misc
        # -------------------------

        self.CUSTOM_NIGHT_SCROLL = -10

        self.SETTINGS_SCROLL = 0
        self.SETTINGS_SPEED = 4800
        self.SETTINGS_STATE = "closed"

        self.MUSIC_STOPPED = False

        self.INGAME_FADE_ALPHA = 255
        self.INGAME_FADE_SPEED = 500

        self.fadein_speed = 712.5
        self.fadeout_speed = 166.30

        self.timer = 0
        self.LOAD_NIGHT_TIMER = 0
        self.night_timer = 0

        # -------------------------
        # Player
        # -------------------------

        self.player = pygame.Rect(
            0,
            self.HEIGHT * 0.5,
            self.PLAYER_WIDTH,
            self.PLAYER_HEIGHT
        )

        self.player_x = 0.0

        # -------------------------
        # Night Variables
        # -------------------------

        self.hour = 0
        self.night_type = 1
        self.NIGHT_FINISHING = False
        self.officetype = "Compact"

        self.score = 0
        self.bonus = 0
        self.night_ended = False
        self.score_count = None

        self.LEFT_DOOR = "Open"
        self.RIGHT_DOOR = "Open"
        self.blackout = False
        self.usage = 1
        self.power = None
        self.monitor = None
        self.ismonitoropen = None
        self.mask = None
        self.ismaskopen = None

        # -------------------------
        # Runtime Containers
        # -------------------------

        self.texts = []
        self.images = []

        # -------------------------
        # Script Container 
        # -------------------------

        self.scripts = []

    def draw_fps(self):
        if not self.show_fps:
            return

        self.fps_timer += self.delta_time

        if self.fps_timer >= 0.25:
            self.fps_value = self.clock.get_fps()
            self.fps_timer = 0

        fps = self.fps_value

        if fps >= 55:
            color = (80, 255, 80)
        elif fps >= 30:
            color = (255, 220, 60)
        else:
            color = (255, 70, 70)

        text = self.fps_font.render(
            f"FPS: {fps:.1f}",
            True,
            color
        )

        rect = text.get_rect(
            topright=(self.WIDTH - 15, 10)
        )

        background = rect.inflate(12, 8)

        pygame.draw.rect(
            self.SCREEN,
            (0, 0, 0),
            background,
            border_radius=4
        )

        self.SCREEN.blit(text, rect)

    def drawMenu(self):

        self.SCREEN.fill("black")

        scroll_y = self.CUSTOM_NIGHT_SCROLL
        config_x = self.SETTINGS_SCROLL

        #
        # IMÁGENES
        #

        for image in self.images:

            if isinstance(image, Animation):
                image.update(self.delta_time)

            surface = image.get_scr().copy()
            surface.set_alpha(image.get_alpha())

            x = int(image.get_x() * self.UI_SCALE)

            if image.get_id() == "CN":
                y = int((image.get_y() + scroll_y) * self.UI_SCALE)
            else:
                y = int(image.get_y() * self.UI_SCALE)

            if image.is_trigeable():

                rect = surface.get_rect(topleft=(x, y))
                image.set_rect(rect)

                pygame.draw.rect(
                    self.SCREEN,
                    "green",
                    rect,
                    1
                )

            if image.get_id() != "GradientMask":
                self.SCREEN.blit(surface, (x, y))

        #
        # TEXTOS LAYERED
        #

        for text in self.texts:

            if text.get_subid() != "layered":
                continue

            surface = text.get_font_object().render(
                text.get_text(),
                True,
                text.get_color()
            )

            surface.set_alpha(text.get_alpha())

            draw_x = text.get_x()

        #
        #   ENCARGADO DE MOSTRAR INTELIGENCIA DE ANIMATRONICOS
        #
            if text.get_id() in (111, 112, 113):

                if int(text.get_text()) > 9:
                    draw_x -= 9

            x = int(draw_x * self.UI_SCALE)
            y = int((text.get_y() + scroll_y) * self.UI_SCALE)

            self.SCREEN.blit(surface, (x, y))

        #
        # Gradient
        #

        for image in self.images:

            if image.get_id() != "GradientMask":
                continue

            surface = image.get_scr().copy()
            surface.set_alpha(image.get_alpha())

            self.SCREEN.blit(
                surface,
                (
                    int(image.get_x() * self.UI_SCALE),
                    int(image.get_y() * self.UI_SCALE)
                )
            )

        #
        # SEGUNDA CAPA
        #

        for text in self.texts:

            if text.get_subid() != "2ndlayered":
                continue

            surface = text.get_font_object().render(
                text.get_text(),
                True,
                text.get_color()
            )

            surface.set_alpha(text.get_alpha())

            x = int(text.get_x() * self.UI_SCALE)
            y = int(text.get_y() * self.UI_SCALE)

            if text.is_trigeable():

                rect = surface.get_rect(topleft=(x, y))
                text.set_rect(rect)

                pygame.draw.rect(
                    self.SCREEN,
                    "red",
                    rect,
                    1
                )

            self.SCREEN.blit(surface, (x, y))

        #
        # CONFIG IMAGES
        #

        for image in self.images:

            if image.get_id() != "Config":
                continue

            if isinstance(image, Animation):
                image.update(self.delta_time)

            surface = image.get_scr().copy()
            surface.set_alpha(image.get_alpha())

            x = int((image.get_x() + config_x) * self.UI_SCALE)
            y = int(image.get_y() * self.UI_SCALE)

            self.SCREEN.blit(surface, (x, y))

        #
        # CONFIG TEXTS
        #

        for text in self.texts:

            if text.get_subid() != "Config":
                continue

            surface = text.get_font_object().render(
                text.get_text(),
                True,
                text.get_color()
            )

            surface.set_alpha(text.get_alpha())

            x = int((text.get_x() + config_x) * self.UI_SCALE)
            y = int(text.get_y() * self.UI_SCALE)

            if text.is_trigeable():

                rect = surface.get_rect(topleft=(x, y))
                text.set_rect(rect)

                pygame.draw.rect(
                    self.SCREEN,
                    "red",
                    rect,
                    1
                )

            self.SCREEN.blit(surface, (x, y))

        #
        # RESTO DE TEXTOS
        #

        for text in self.texts:

            if text.get_subid() in ("layered", "2ndlayered", "Config"):
                continue

            draw_x = text.get_x()

        #
        #   ENCARGADO DE MOSTRAR INTELIGENCIA DE ANIMATRONICOS (scroll script)
        #

            if text.get_id() in (111, 112, 113):

                if int(text.get_text()) > 9:
                    draw_x -= 9

                y = int(
                    (text.get_y() + scroll_y) *
                    self.UI_SCALE
                )

            else:

                y = int(
                    text.get_y() *
                    self.UI_SCALE
                )

            x = int(draw_x * self.UI_SCALE)

            for line_index, surface in enumerate(text.get_rendered_lines()):

                surface.set_alpha(text.get_alpha())

                self.SCREEN.blit(
                    surface,
                    (
                        x,
                        y + line_index * surface.get_height()
                    )
                )

            if text.is_trigeable():

                rect = surface.get_rect(topleft=(x, y))
                text.set_rect(rect)

                pygame.draw.rect(
                    self.SCREEN,
                    "red",
                    rect,
                    1
                )

        #
        # DEBUG
        #
        font = Text.get_cached_font(self.H4, "consolas")

        time_text = font.render(
            f"Time: {round(self.elapsed_time)}s",
            True,
            "white"
        )

        menu_text = font.render(
            f"Menu: {round(self.menu_elapsed_time)}s",
            True,
            "white"
        )

        self.SCREEN.blit(time_text, (10, 10))
        self.SCREEN.blit(menu_text, (10, 40))
        for script in self.scripts:

            if script.__class__.__name__ != "ResetScript":
                continue

            fade = script.fade_image

            if fade is None:
                continue

            surface = fade.get_scr().copy()
            surface.set_alpha(fade.get_alpha())

            self.SCREEN.blit(surface,(0, 0))
        self.draw_fps()
        pygame.display.update() 

    def drawIngame(self):

        # ==========================================================
        # LIMPIAR PANTALLA
        # ==========================================================

        self.SCREEN.fill("black")

        # ==========================================================
        # IMAGENES
        # ==========================================================

        for image in self.images:

            if image.get_id() == "fadein":
                continue

            # Las animaciones mantienen su progreso,
            # incluso cuando no son visibles.
            if isinstance(image, Animation):
                image.update(self.delta_time)

            x = int(image.get_x() * self.UI_SCALE)
            y = int(image.get_y() * self.UI_SCALE)

            # Mantener el rect actualizado para
            # interacciones y deteccion del mouse.
            source = image.get_scr()

            rect = source.get_rect(
                topleft=(x, y)
            )

            image.set_rect(rect)

            # No renderizar imagenes invisibles.
            if image.get_alpha() <= 0:
                continue

            # Superficie cacheada con alpha aplicado.
            surface = image.get_draw_surface()

            if surface is None:
                continue

            self.SCREEN.blit(
                surface,
                (x, y)
            )

        # ==========================================================
        # TEXTOS
        # ==========================================================

        for text in self.texts:

            if text.get_alpha() <= 0:
                continue

            x = int(text.get_x() * self.UI_SCALE)
            y = int(text.get_y() * self.UI_SCALE)

            for line_index, surface in enumerate(
                text.get_rendered_lines()
            ):

                surface.set_alpha(
                    text.get_alpha()
                )

                self.SCREEN.blit(
                    surface,
                    (
                        x,
                        y + line_index * surface.get_height()
                    )
                )

        # ==========================================================
        # FADE (SIEMPRE ENCIMA)
        # ==========================================================

        for image in self.images:

            if image.get_id() != "fadein":
                continue

            surface = image.get_draw_surface()

            if surface is None:
                continue

            # Conservamos las coordenadas originales
            # del fade, sin aplicar UI_SCALE.
            self.SCREEN.blit(
                surface,
                (
                    image.get_x(),
                    image.get_y()
                )
            )

        # ==========================================================
        # DEBUG: TIEMPO
        # ==========================================================

        font = Text.get_cached_font(self.H4, "consolas")
        
        time_text = font.render(
            f"Time: {round(self.elapsed_time)}s",
            True,
            "white"
        )

        self.SCREEN.blit(
            time_text,
            (10, 10)
        )

        # ==========================================================
        # RESET FADE
        # ==========================================================

        for script in self.scripts:

            if script.__class__.__name__ != "ResetScript":
                continue

            fade = script.fade_image

            if fade is None:
                continue

            surface = fade.get_draw_surface()

            if surface is None:
                continue

            self.SCREEN.blit(
                surface,
                (0, 0)
            )

        # ==========================================================
        # FPS
        # ==========================================================

        self.draw_fps()

        pygame.display.update()
    
    def create_images(self, group):

        images = []

        for data in IMAGES[group]:

            #
            # Animaciones
            #

            if data.get("type", "image") == "animation":

                images.append(

                    Animation(

                        id=data["id"],
                        folder=data["folder"],

                        trigger=data["trigger"],
                        alpha=data["alpha"],

                        x=data["x"],
                        y=data["y"],

                        width=self.WIDTH,
                        height=self.HEIGHT,
                        scale=self.UI_SCALE,

                        fullscreen=data.get("fullscreen", False),
                        subid=data.get("subid"),

                        fps=data.get("fps", 12),
                        loop=data.get("loop", True),

                        size=data.get("size")

                    )

                )

            #
            # Imágenes normales
            #

            else:

                surface = pygame.image.load(
                    data["path"]
                ).convert_alpha()

                images.append(

                    Images(
                        id=data["id"],
                        scr=surface,
                        trigeable=data["trigger"],
                        alpha_cn=data["alpha"],
                        xPos=data["x"],
                        yPos=data["y"],
                        width=self.WIDTH,
                        height=self.HEIGHT,
                        ui_scale=self.UI_SCALE,
                        isBG=data.get("fullscreen", False),
                        sub_id=data.get("subid"),
                        size=data.get("size")
                    )

                )

        return images
    
    def get_image(self, image_id, image_subid=None):

        for image in self.images:

            if image.get_id() != image_id:
                continue

            if image_subid is None:
                return image

            if image.get_subid() == image_subid:
                return image

        return None
    
    def toggle_door(self, button):

        side = button.get_id().replace("Button", "")

        door = self.get_image(f"{side}Door")

        if door is None:
            return

        if button.get_subid() == "off":

            button.set_subid("on")

            button.change_image(
                "./assets/sprites/Mechanics/Buttons/Doors-Button-On.png"
            )

            door.set_subid("closed")
            door.set_alpha(255)

            if side == "Left":
                self.LEFT_DOOR = "Closed"
                self.usage += 1
                self.mixer.play(
                        Door_Close,
                        volume=0.3,
                        channel=self.CHANNEL_DOOR
                    )
            else:
                self.RIGHT_DOOR = "Closed"
                self.usage += 1
                self.mixer.play(
                        Door_Close,
                        volume=0.3,
                        channel=self.CHANNEL_DOOR
                    )
        else:

            button.set_subid("off")

            button.change_image(
                "./assets/sprites/Mechanics/Buttons/Doors-Button.png"
            )

            door.set_subid("open")
            door.set_alpha(0)

            if side == "Left":
                self.LEFT_DOOR = "Open"
                self.usage -= 1
                self.mixer.play(
                        Door_Open,
                        volume=0.3,
                        channel=self.CHANNEL_DOOR
                    )
            else:
                self.RIGHT_DOOR = "Open"
                self.usage -= 1
                self.mixer.play(
                        Door_Open,
                        volume=0.3,
                        channel=self.CHANNEL_DOOR
                    )
    def add_script(self, script_class):
        if self.get_script(script_class) is not None:
            return
        
        self.scripts.append(script_class(self))
    
    def get_script(self, script):

        for scr in self.scripts:

            if script == scr.__class__.__name__:
                return scr

            if isinstance(script, type):

                if isinstance(scr, script):
                    return scr

        return None

    def load_resources(self):

        #
        # Animatronics
        #

        self.maurello = Animatronic(
            1,
            "Maurello",
            get_fromSave("animatronics.Maurello.ai"),
            get_fromSave("animatronics.Maurello.jumpscare"),
            get_fromSave("animatronics.Maurello.path"),
            get_fromSave("animatronics.Maurello.ignoremask")
        )

        self.furry = Animatronic(
            2,
            "Furry",
            get_fromSave("animatronics.Furry.ai"),
            get_fromSave("animatronics.Furry.jumpscare"),
            get_fromSave("animatronics.Furry.path"),
            get_fromSave("animatronics.Furry.ignoremask")
        )

        self.teddy = Animatronic(
            3,
            "Teddy",
            get_fromSave("animatronics.Teddy.ai"),
            get_fromSave("animatronics.Teddy.jumpscare"),
            get_fromSave("animatronics.Teddy.path"),
            get_fromSave("animatronics.Teddy.ignoremask")
        )

        #
        # Audios del puntaje (evita el corte al reproducirlos)
        #

        for _, _, song, end_sound in RANKS:
            self.mixer.preload(song, end_sound)

        #
        # Tips
        #

        self.RANDOM_TIPS = [

            "If you watch cam H1 while recharging Cat Spawner, It'll charge twice as fast!",

            "You can get rid of Pou by pressing 'Shift' if he's in a top position.",

            "You can slow down Sonic when the cameras are up, making him unable to \njump cams. Well... most of the time.",

            "Bob doesn't like being watched.",

            "Hold 'Shift' to keep using the keyboard shortcuts when the password \nprompt is up!",

            "Agressive Dad makes noise when reaching the closet, but regular dad doesn't.",

            "Hellish can imitate hazards like Darkbloom, be careful with what you hear."

        ]

        #
        # Texts
        #

        self.WARNING_TEXTS = [
            Text(0,"Warning", self.H3, "white", 0, False, 575, 300),

            Text(0,
                "This game was made with only joke purposes \n"
                "     and must no be taken offensively. \n"
                "      This game contains loud noises, \n"
                "             and jumpscares.",
                self.H3,
                "white",
                0,
                False,
                275,
                350
            )
    ]

        self.CUSTOM_NIGHT_TEXTS = [
            Text(0, "Custom Night", self.H1, "white", 255, False, 450, 50,"2ndlayered"),
            Text(1, "Set All 0",self.H2,"white",255,True,1070,430),
            Text(2, "Add All 1",self.H2,"white",255,True,1070,475),
            Text(3, "Set All 5",self.H2,"white",255,True,1070,520),
            Text(4, "Set All 10",self.H2,"white",255,True,1065,565),
            Text(5, "Set All 20",self.H2,"white",255,True,1065,610),
            Text(6, "START",self.H1,"white",255,True,1110,665),
            Text(7, "Settings",self.H2,"white",255,True,1075,370),
            Text(8, "Back", self.H1, "white", 255, True, -1020, 640, "Config"),
            Text(9, "Night Length",self.H3, "white", 255, False,-1020, 400, "Config"),
            Text(10, "Normal",self.H4, "white", 255, True,-1020, 445, "Config"),
            Text(11, "Extended",self.H4, "white", 255, True,-1020, 485, "Config"),
            Text(12, "XL",self.H4, "white", 255, True,-1020, 525, "Config"),
            Text(13, "XXL",self.H4, "white", 255, True,-1020, 565, "Config"),
            Text(14, "Night: Normal",self.H4, "white", 255, False,820, 680,"2ndlayered"),
            Text(20, "Score", self.H3, "white", 255, False, 0, 75, "2ndlayered"),
            Text(21, "0", self.H1, "white", 255, False, 0, 110, "2ndlayered"),
            Text(22, "High Score", self.H3, "white", 255, False, 0, 75, "2ndlayered"),
            Text(23, str(get_fromSave("progress.highscore")), self.H1, "white", 255, False, 0, 110, "2ndlayered"),
            Text(101, str(self.maurello.get_name()), self.H3, "white", 255, False, 90 ,202,"layered"),
            Text(111, str(self.maurello.get_ai()), self.H1, "white", 255, False, 148 ,365,"layered"),
            Text(102, str(self.furry.get_name()), self.H3, "white", 255, False, 295 ,202,"layered"),
            Text(112, str(self.furry.get_ai()), self.H1, "white", 255, False, 323 ,365,"layered"),
            Text(103, str(self.teddy.get_name()), self.H3, "white", 255, False, 470 ,202,"layered"),
            Text(113, str(self.teddy.get_ai()), self.H1, "white", 255, False, 497 ,365,"layered"),
        ]

        self.LOAD_NIGHT_TEXTS = [
            Text(0, "\n Night", self.H1, "white", 0, False, 550, 280),
            Text(1, "12", self.H1, "white", 0, False, 570, 280, "Hour"),
            Text(2, "AM", self.H1, "white", 0, False, 630, 280, "Period"),
            Text(3, "Tip: " + self.RANDOM_TIPS[random.randrange(7)], self.H4, "white", 0, False, 30, 800, "Tips")
        ]

        self.INGAME_TEXTS = [
            Text(0, "12", self.H1, "white", 255, False, 1150, 15, "Hour"),
            Text(0, "AM", self.H1, "white", 255, False, 1210, 15, "Period"),
            Text(0, "Custom Night", self.H4, "white", 255, False, 1080, 60),
            Text(1, "Percentage", self.H2, "white", 255, False, 67, 606, "Power%"),
            Text(1, "%", self.H5, "white", 255, False, 111, 611),
            Text(1, "Usage", self.P, "white", 255, False, 37, 658)
        ]

        self.GAMEOVER_TEXTS = [
            Text(0,"Game Over", self.H1, "white", 255, False, 20, 660)
        ]

        self.NIGHTCOMPLETED_TEXTS = [
            Text(0,"0", self.SCORING, "white", 255, False, 620, 400, "Score", font="consolas"),
            Text(1,"Press S to skip", self.H4, "white", 0, False, 540, 650, "Skip", font="consolas"),
            Text(2,"+ 0", self.CLOCK, "white", 0, False, 760, 415, "Bonus", font="consolas"),
            Text(3,"Bonus", self.H4, "white", 0, False, 760, 472, "BonusLabel", font="consolas")
        ]

        #
        # Images
        #

        self.WARNING_IMG = self.create_images(
            "WARNING"
        )

        self.CUSTOM_NIGHT_IMG = self.create_images(
            "CUSTOM_NIGHT"
        )

        self.LOAD_NIGHT_IMG = self.create_images(
            "LOAD_NIGHT"
        )

        self.INGAME_IMG = self.create_images(
            "INGAME_COMPACTOFFICE"
        )

        self.GAMEOVER_IMG = self.create_images(
            "GAMEOVER"
        )

        self.NIGHTCOMPLETED_IMG = self.create_images(
            "NIGHTCOMPLETED"
        )
        
        #
        # Default screen
        #

        self.texts = self.WARNING_TEXTS.copy()

        self.images = self.WARNING_IMG.copy()

    def handle_events(self):

        self.mouse_clicked = False

        self.mouse_x, self.mouse_y = pygame.mouse.get_pos()

        for event in pygame.event.get():

            #
            # Cerrar juego
            #

            if event.type == pygame.QUIT:
                return False
            
            #
            # Usar Scripts
            #

            for script in self.scripts:
                script.event(event)


            #
            # Scroll
            #

            if self.SUBGAMESTATE == "CustomNight":
                custom_night_handle_event(self, event)            

            elif self.SUBGAMESTATE == "NightCompleted":
                night_completed_handle_event(self, event)

            #
            # Click izquierdo
            #

            if (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
            ):

                self.mouse_clicked = True

                #
                # Menu
                #

                if self.GAMESTATE == "menu":

                    self.handle_menu_click()

                #
                # Ingame
                #

                elif self.GAMESTATE == "ingame":

                    self.handle_ingame_click()
        return True

    def handle_menu_click(self):

        if self.SUBGAMESTATE == "CustomNight":
            custom_night_handle_click(self)           

    def handle_ingame_click(self):

        for image in self.images:

            if not image.is_trigeable():
                continue

            rect = image.get_rect()

            if rect is None:
                continue

            if not rect.collidepoint(
                self.mouse_x,
                self.mouse_y
            ):
                continue

            if image.get_id().endswith("Button"):

                self.toggle_door(image)
    
    def update_menu(self):

        #
        # WARNING SCREEN
        #

        if self.SUBGAMESTATE == "warningscreen":

            self.add_script(ResetScript)
            
            (
                self.SUBGAMESTATE,
                self.MENUSTATE,
                self.timer,
                self.menu_start_time

            ) = warning_main(

                texts=self.texts,
                img=self.images,

                delta_time=self.delta_time,

                fadein_speed=self.fadein_speed,
                fadeout_speed=self.fadeout_speed,

                timer=self.timer,
                menu_state=self.MENUSTATE,

                mouse_clicked=self.mouse_clicked,

                menu_start_time=self.menu_start_time,

                mixer_sound=self.mixer,

                discord=self.discord,

                channel_menu=self.CHANNEL_MENU

            )

        #
        # CUSTOM NIGHT
        #

        elif self.SUBGAMESTATE == "CustomNight":

            self.texts = self.CUSTOM_NIGHT_TEXTS
            self.images = self.CUSTOM_NIGHT_IMG

            self.menu_start_time = time.time()

            custom_night_main(self)

        #
        # LOAD NIGHT
        #
    
        elif self.SUBGAMESTATE == "LoadNight": 
            load_night_main(self)

        elif self.SUBGAMESTATE == "GameOver": 
            self.menu_start_time = time.time()
            self.add_script(ResetScript)
            gameover_main(self)

        elif self.SUBGAMESTATE == "NightCompleted": 
            self.add_script(ResetScript)
            
            self.menu_start_time = time.time()
            night_completed_main(self)

    def update_ingame(self):
        ingame_main(self)
        if not self.NIGHT_FINISHING:
            self.maurello.update(self.delta_time)
            self.furry.update(self.delta_time)
            self.teddy.update(self.delta_time)

    def update(self):

        for script in self.scripts:
            script.update(self.delta_time)

        #
        # MENU
        #

        if self.GAMESTATE == "menu":

            self.update_menu()

        #
        # INGAME
        #

        elif self.GAMESTATE == "ingame":

            self.update_ingame()



    def run(self):

        self.discord.initiate_rpc()

        running = True

        while running:

            self.delta_time = self.clock.tick(60) / 1000

            self.elapsed_time = time.time() - self.start_time
            self.menu_elapsed_time = time.time() - self.menu_start_time

            running = self.handle_events()
            self.update()
            if self.GAMESTATE == "menu":
                self.drawMenu()
            else:
                self.drawIngame()

        pygame.quit()