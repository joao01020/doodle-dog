
from enum import Enum, auto


class DogState(Enum):

    WALKING = auto()
    CURIOUS = auto()
    CLIMBING = auto()
    PRESSING = auto()
    WAITING = auto()
    ANGRY = auto()

    WATCHING = auto()
    DESCENDING = auto()
    APPROACHING_BOWL = auto()

    EATING = auto()
    HAPPY = auto()
    SLEEPING = auto()


class DogStateMachine:

    DURATIONS = {
        DogState.CURIOUS: 2.0,
        DogState.CLIMBING: 0.8,
        DogState.PRESSING: 0.6,
        DogState.WAITING: 3.0,
        DogState.ANGRY: 1.5,
        DogState.DESCENDING: 0.8,
        DogState.HAPPY: 4.0
    }

    def __init__(self):

        self.state = DogState.WALKING
        self.previous_state = None

        self.elapsed = 0.0
        self.press_count = 0

    @property
    def progress(self):

        duration = self.DURATIONS.get(
            self.state
        )

        if duration is None:
            return 0.0

        return min(
            self.elapsed / duration,
            1.0
        )

    @property
    def on_button(self):

        return self.state in (
            DogState.PRESSING,
            DogState.WAITING,
            DogState.ANGRY,
            DogState.WATCHING
        )

    @property
    def button_pressed(self):

        return self.state == DogState.PRESSING

    @property
    def can_request_food(self):

        return self.state in (
            DogState.PRESSING,
            DogState.WAITING,
            DogState.ANGRY
        )

    def change(self, new_state):

        if self.state == new_state:
            return

        self.previous_state = self.state
        self.state = new_state

        self.elapsed = 0.0

        if new_state == DogState.PRESSING:

            self.press_count += 1

        print(
            f"[DOG] {self.previous_state.name}"
            f" -> {self.state.name}"
        )

    def is_state(self, state):

        return self.state == state

    def watch_food(self):

        if not self.can_request_food:
            return False

        self.change(
            DogState.WATCHING
        )

        return True

    def feed(self):

        if self.state != DogState.WATCHING:
            return False

        self.change(
            DogState.DESCENDING
        )

        return True

    def finish_eating(self):

        if self.state != DogState.EATING:
            return False

        self.change(
            DogState.HAPPY
        )

        return True

    def update(
        self,
        dt,
        reached_target=False
    ):

        self.elapsed += dt

        if self.state == DogState.WALKING:

            if reached_target:

                self.change(
                    DogState.CURIOUS
                )

        elif self.state == DogState.CURIOUS:

            if self.progress >= 1.0:

                self.change(
                    DogState.CLIMBING
                )

        elif self.state == DogState.CLIMBING:

            if self.progress >= 1.0:

                self.change(
                    DogState.PRESSING
                )

        elif self.state == DogState.PRESSING:

            if self.progress >= 1.0:

                self.change(
                    DogState.WAITING
                )

        elif self.state == DogState.WAITING:

            if self.progress >= 1.0:

                self.change(
                    DogState.ANGRY
                )

        elif self.state == DogState.ANGRY:

            if self.progress >= 1.0:

                self.change(
                    DogState.PRESSING
                )

        elif self.state == DogState.WATCHING:

            # Aguarda o controlador da cena
            # informar que a comida está pronta.
            pass

        elif self.state == DogState.DESCENDING:

            if self.progress >= 1.0:

                self.change(
                    DogState.APPROACHING_BOWL
                )

        elif self.state == DogState.APPROACHING_BOWL:

            if reached_target:

                self.change(
                    DogState.EATING
                )

        elif self.state == DogState.EATING:

            # Aguarda todos os grãos
            # serem consumidos.
            pass

        elif self.state == DogState.HAPPY:

            if self.progress >= 1.0:

                self.change(
                    DogState.SLEEPING
                )

        elif self.state == DogState.SLEEPING:

            pass
