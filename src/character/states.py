
from enum import Enum, auto


class DogState(Enum):

    WALKING = auto()
    CURIOUS = auto()
    CLIMBING = auto()
    PRESSING = auto()
    WAITING = auto()
    ANGRY = auto()
    DESCENDING = auto()
    EATING = auto()
    HAPPY = auto()
    SLEEPING = auto()


class DogStateMachine:

    # Duração dos estados em segundos
    DURATIONS = {
        DogState.CURIOUS: 2.0,
        DogState.CLIMBING: 0.8,
        DogState.PRESSING: 0.6,
        DogState.WAITING: 3.0,
        DogState.ANGRY: 1.5,
        DogState.DESCENDING: 0.8,
        DogState.EATING: 3.0,
        DogState.HAPPY: 4.0
    }

    def __init__(self):

        self.state = DogState.WALKING
        self.previous_state = None

        self.elapsed = 0.0
        self.press_count = 0

    @property
    def progress(self):

        # Progresso do estado atual entre 0.0 e 1.0
        duration = self.DURATIONS.get(self.state)

        if duration is None:
            return 0.0

        return min(
            self.elapsed / duration,
            1.0
        )

    @property
    def on_button(self):

        # Cachorro apoiado sobre o botão
        return self.state in (
            DogState.PRESSING,
            DogState.WAITING,
            DogState.ANGRY
        )

    @property
    def button_pressed(self):

        return self.state == DogState.PRESSING

    def change(self, new_state):

        if self.state == new_state:
            return

        self.previous_state = self.state
        self.state = new_state

        self.elapsed = 0.0

        # Contabilizar pressionamentos
        if new_state == DogState.PRESSING:
            self.press_count += 1

        print(
            f"[DOG] {self.previous_state.name}"
            f" -> {self.state.name}"
        )

    def is_state(self, state):

        return self.state == state

    def feed(self):

        # Receber comida enquanto estiver
        # interagindo com o botão
        if self.state in (
            DogState.PRESSING,
            DogState.WAITING,
            DogState.ANGRY
        ):

            self.change(DogState.DESCENDING)

            return True

        return False

    def update(self, dt, reached_target=False):

        self.elapsed += dt

        # Caminhar até o botão
        if self.state == DogState.WALKING:

            if reached_target:
                self.change(DogState.CURIOUS)

        # Investigar o botão
        elif self.state == DogState.CURIOUS:

            if self.progress >= 1.0:
                self.change(DogState.CLIMBING)

        # Subir sobre o botão
        elif self.state == DogState.CLIMBING:

            if self.progress >= 1.0:
                self.change(DogState.PRESSING)

        # Pressionar com o peso do corpo
        elif self.state == DogState.PRESSING:

            if self.progress >= 1.0:
                self.change(DogState.WAITING)

        # Esperar comida apoiado no botão
        elif self.state == DogState.WAITING:

            if self.progress >= 1.0:
                self.change(DogState.ANGRY)

        # Demonstrar irritação e tentar novamente
        elif self.state == DogState.ANGRY:

            if self.progress >= 1.0:
                self.change(DogState.PRESSING)

        # Descer do botão após receber comida
        elif self.state == DogState.DESCENDING:

            if self.progress >= 1.0:
                self.change(DogState.EATING)

        # Comer
        elif self.state == DogState.EATING:

            if self.progress >= 1.0:
                self.change(DogState.HAPPY)

        # Demonstrar satisfação
        elif self.state == DogState.HAPPY:

            if self.progress >= 1.0:
                self.change(DogState.SLEEPING)

        # Permanecer descansando
        elif self.state == DogState.SLEEPING:

            pass
