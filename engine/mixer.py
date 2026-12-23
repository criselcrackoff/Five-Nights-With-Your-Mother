import time
import pygame


class MixerMusic:

    def __init__(self, channels=32):

        self.channel_count = channels
        self.channels = {}
        self.sounds = {}
        self.end_times = {}
        self.enabled = False

    def connect(self):

        try:

            pygame.mixer.init()
            pygame.mixer.set_num_channels(self.channel_count)

            self.enabled = True
            print(f"[Mixer] Initialized ({self.channel_count} channels).")

        except pygame.error as e:

            self.enabled = False
            print(f"[Mixer] Disabled ({e})")

    def _get_channel(self, channel: int):

        if not self.enabled:
            return None

        if channel not in self.channels:
            self.channels[channel] = pygame.mixer.Channel(channel)

        return self.channels[channel]

    def _get_sound(self, src: str):

        if not self.enabled:
            return None

        if src not in self.sounds:
            self.sounds[src] = pygame.mixer.Sound(src)

        return self.sounds[src]

    def preload(self, *sources: str):
        """Decodifica los audios antes de necesitarlos."""

        for src in sources:

            try:
                self._get_sound(src)

            except pygame.error as e:
                print(f"[Mixer] Preload failed: {e}")

    def _find_free_channel(self, channels, force=True):

        for channel in channels:

            ch = self._get_channel(channel)

            if not ch.get_busy():
                return ch

        if force:
            return self._get_channel(channels[0])

        return None

    def play(
        self,
        src: str,
        volume: float = 1.0,
        channel: int | list = 0,
        looping: bool = False,
        force: bool = True,
        fade_ms: int = 0
    ):

        if not self.enabled:
            return

        try:

            sound = self._get_sound(src)

            if isinstance(channel, list):

                ch = self._find_free_channel(
                    channel,
                    force
                )

                if ch is None:
                    return

            else:

                ch = self._get_channel(channel)

            loops = -1 if looping else 0

            ch.set_volume(volume)
            ch.play(sound, loops=loops, fade_ms=fade_ms)

            # Guardar cuando terminara, para saber cuanto le queda
            if isinstance(channel, int):
                self.end_times[channel] = (
                    time.monotonic() + sound.get_length()
                )

        except pygame.error as e:

            print(f"[Mixer] Play failed: {e}")

    def stop(
        self,
        channel: int,
        fade_ms: int = 0
    ):

        if not self.enabled:
            return

        try:

            ch = self._get_channel(channel)

            if fade_ms > 0:
                ch.fadeout(fade_ms)
            else:
                ch.stop()

        except pygame.error:
            pass

    def stop_all(
        self,
        fade_ms: int = 0
    ):

        if not self.enabled:
            return

        try:

            if fade_ms > 0:
                pygame.mixer.fadeout(fade_ms)
            else:
                pygame.mixer.stop()

        except pygame.error:
            pass

    def set_volume(
        self,
        channel: int,
        volume: float
    ):

        if not self.enabled:
            return

        self._get_channel(channel).set_volume(volume)

    def get_volume(
        self,
        channel: int
    ):

        if not self.enabled:
            return 0.0

        return self._get_channel(channel).get_volume()

    def remaining(
        self,
        channel: int
    ):
        """Segundos que le quedan a un audio sin loop."""

        if not self.is_playing(channel):
            return 0.0

        return max(
            0.0,
            self.end_times.get(channel, 0.0) - time.monotonic()
        )

    def pause(
        self,
        channel: int
    ):

        if not self.enabled:
            return

        self._get_channel(channel).pause()

    def resume(
        self,
        channel: int
    ):

        if not self.enabled:
            return

        self._get_channel(channel).unpause()

    def is_playing(
        self,
        channel: int
    ):

        if not self.enabled:
            return False

        return self._get_channel(channel).get_busy()

    def change_song(
        self,
        src: str,
        volume: float = 1.0,
        channel: int = 0,
        looping: bool = True,
        fade_ms: int = 1000
    ):

        if not self.enabled:
            return

        self.stop(channel, fade_ms)
        self.play(src, volume, channel, looping)

    def crossfade(
        self,
        old_channel: int,
        new_channel: int,
        new_song: str,
        volume: float = 1.0,
        looping: bool = True,
        fade_ms: int = 1000,
        fade_in_ms: int = 0
    ):

        if not self.enabled:
            return

        self.play(
            new_song,
            volume,
            new_channel,
            looping,
            fade_ms=fade_in_ms
        )

        self.stop(
            old_channel,
            fade_ms
        )

    def unload(self):

        self.sounds.clear()