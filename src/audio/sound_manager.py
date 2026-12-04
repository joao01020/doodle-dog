
from pathlib import Path

import pygame


class SoundManager:

    SOUND_DIRECTORY = (
        Path(__file__).resolve().parents[2]
        / "assets"
        / "sounds"
    )

    MASTER_VOLUME = 0.8

    SOUND_VOLUMES = {
        "walk": 0.35,
        "curious": 0.60,
        "button_press": 0.65,
        "bark": 0.80,
        "angry": 0.65,
        "bowl_place": 0.65,
        "food_pour": 0.75,
        "eating": 0.65,
        "happy": 0.70,
        "snore": 0.40,
    }

    WALKING_STATES = {
        "WALKING",
        "APPROACHING_BOWL",
        "WALKING_TO_REST",
    }

    def __init__(self):

        self.enabled = False
        self.sounds = {}
        self.loops = {}

        self.previous_dog_state = None
        self.previous_feeding_state = None

        self.walk_elapsed = 0.0
        self.was_barking = False

        self.initialize()

    def initialize(self):

        try:

            if not pygame.mixer.get_init():
                pygame.mixer.init()

            pygame.mixer.set_num_channels(16)

            pygame.mixer.set_reserved(1)

            self.bark_channel = pygame.mixer.Channel(0)

        except pygame.error as error:

            print(f"[AUDIO] Unavailable: {error}")
            return

        for name, volume in self.SOUND_VOLUMES.items():

            path = self.SOUND_DIRECTORY / f"{name}.wav"

            try:

                sound = pygame.mixer.Sound(str(path))

                sound.set_volume(
                    volume * self.MASTER_VOLUME
                )

                self.sounds[name] = sound

                print(f"[AUDIO] Loaded: {name}")

            except (pygame.error, OSError) as error:

                print(f"[AUDIO] Failed: {name}: {error}")

        self.enabled = bool(self.sounds)

        print(
            f"[AUDIO] {len(self.sounds)} sounds loaded"
        )

    def play(self, name):

        if not self.enabled:
            return

        sound = self.sounds.get(name)

        if sound is not None:
            sound.play()

    def start_loop(self, name):

        if not self.enabled:
            return

        channel = self.loops.get(name)

        if channel is not None:

            if channel.get_busy():
                return

        sound = self.sounds.get(name)

        if sound is None:
            return

        channel = sound.play(loops=-1)

        if channel is not None:
            self.loops[name] = channel

    def stop_loop(self, name):

        channel = self.loops.pop(name, None)

        if channel is not None:
            channel.fadeout(100)

    def synchronize_loop(self, name, active):

        if active:
            self.start_loop(name)
        else:
            self.stop_loop(name)

    def update_dog(self, dt, dog):

        state = dog.state.name

        if state != self.previous_dog_state:

            self.walk_elapsed = 0.0
            self.was_barking = False

            state_sounds = {
                "CURIOUS": "curious",
                "HAPPY": "happy",
            }

            sound = state_sounds.get(state)

            if sound is not None:
                self.play(sound)

            if state in self.WALKING_STATES:
                self.play("walk")

            self.previous_dog_state = state

        # Passos durante a caminhada.
        if state in self.WALKING_STATES:

            self.walk_elapsed += dt

            if self.walk_elapsed >= 0.28:

                self.walk_elapsed = 0.0
                self.play("walk")

        # Sincronizar latido com a abertura da boca.
        barking = dog.is_barking

        if barking and not self.was_barking:

            sound = self.sounds.get("bark")

            if sound is not None:

                self.bark_channel.stop()

                self.bark_channel.play(sound)

        elif not barking and self.was_barking:

            self.bark_channel.stop()

        self.was_barking = barking

        # Ronco enquanto estiver dormindo.
        self.synchronize_loop(
            "snore",
            state == "SLEEPING"
        )

    def update_feeding(self, feeding_scene):

        state = feeding_scene.state.name

        if state != self.previous_feeding_state:

            if state == "BOWL_SETTLING":
                self.play("bowl_place")

            self.previous_feeding_state = state

        # Ração sendo despejada.
        self.synchronize_loop(
            "food_pour",
            state == "POURING_FOOD"
        )

        # Mastigação durante a alimentação.
        self.synchronize_loop(
            "eating",
            state == "EATING"
        )

    def update(self, dt, dog, feeding_scene, button):

        if not self.enabled:
            return

        if button.just_pressed:
            self.play("button_press")

        self.update_dog(dt, dog)

        self.update_feeding(feeding_scene)

    def reset(self):

        if self.enabled:
            pygame.mixer.stop()

        self.loops.clear()

        self.previous_dog_state = None
        self.previous_feeding_state = None

        self.walk_elapsed = 0.0
        self.was_barking = False

    def close(self):

        self.reset()

        self.enabled = False

        print("[AUDIO] Sound manager closed")
