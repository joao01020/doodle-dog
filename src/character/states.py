
from enum import Enum, auto


class DogState(Enum):

    WALKING = auto()
    CURIOUS = auto()
    CLIMBING = auto()
    PRESSING = auto()
    WAITING = auto()
    ANGRY = auto()
    IMPATIENT = auto()

    WATCHING = auto()
    DESCENDING = auto()
    APPROACHING_BOWL = auto()

    EATING = auto()
    HAPPY = auto()

    WALKING_TO_REST = auto()
    LYING_DOWN = auto()
    SLEEPING = auto()


class DogStateMachine:

    # Configuração dos pressionamentos rápidos
    IMPATIENT_PRESS_DURATION = 0.15
    IMPATIENT_RELEASE_DURATION = 0.12
    IMPATIENT_PRESS_COUNT = 8

    IMPATIENT_CYCLE_DURATION = (
        IMPATIENT_PRESS_DURATION
        + IMPATIENT_RELEASE_DURATION
    )

    DURATIONS = {
        DogState.CURIOUS: 2.0,
        DogState.CLIMBING: 0.8,
        DogState.PRESSING: 0.6,
        DogState.WAITING: 3.0,
        DogState.ANGRY: 1.5,
        DogState.IMPATIENT: (
            IMPATIENT_CYCLE_DURATION
            * IMPATIENT_PRESS_COUNT
        ),
        DogState.DESCENDING: 0.8,
        DogState.HAPPY: 4.0,
        DogState.LYING_DOWN: 1.5
    }

    def __init__(self):

        self.state = DogState.WALKING
        self.previous_state = None

        self.elapsed = 0.0

        # Total de pressionamentos
        self.press_count = 0

        # Tentativas normais
        self.normal_press_count = 0

        # Controle da impaciência
        self.impatient_press_count = 0
        self.impatient_sequence_count = 0

        # Controle do encerramento
        self.bowl_removed = False

    @property
    def duration(self):

        # A segunda espera é menor.
        if self.state == DogState.WAITING:

            if self.normal_press_count >= 2:
                return 2.0

        return self.DURATIONS.get(
            self.state
        )

    @property
    def progress(self):

        duration = self.duration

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
            DogState.IMPATIENT,
            DogState.WATCHING
        )

    @property
    def is_impatient(self):

        return self.state == DogState.IMPATIENT

    @property
    def impatient_phase(self):

        if not self.is_impatient:
            return 0.0

        return (
            self.elapsed
            % self.IMPATIENT_CYCLE_DURATION
        ) / self.IMPATIENT_CYCLE_DURATION

    @property
    def is_resting(self):

        return self.state in (
            DogState.LYING_DOWN,
            DogState.SLEEPING
        )

    @property
    def is_sleeping(self):

        return self.state == DogState.SLEEPING

    @property
    def walking_to_rest(self):

        return (
            self.state == DogState.WALKING_TO_REST
        )

    @property
    def button_pressed(self):

        # Pressionamento normal
        if self.state == DogState.PRESSING:

            return True

        # Pressionamentos rápidos
        if self.state == DogState.IMPATIENT:

            if self.progress >= 1.0:
                return False

            cycle_elapsed = (
                self.elapsed
                % self.IMPATIENT_CYCLE_DURATION
            )

            return (
                cycle_elapsed
                < self.IMPATIENT_PRESS_DURATION
            )

        return False

    @property
    def can_request_food(self):

        return self.state in (
            DogState.PRESSING,
            DogState.WAITING,
            DogState.ANGRY,
            DogState.IMPATIENT
        )

    def change(self, new_state):

        if self.state == new_state:
            return

        self.previous_state = self.state
        self.state = new_state

        self.elapsed = 0.0

        # Contabilizar tentativa normal
        if new_state == DogState.PRESSING:

            self.press_count += 1
            self.normal_press_count += 1

            print(
                f"[DOG] Normal attempt: "
                f"{self.normal_press_count}"
            )

        # Iniciar sequência de impaciência
        elif new_state == DogState.IMPATIENT:

            self.impatient_press_count = 1
            self.impatient_sequence_count += 1

            # O primeiro pressionamento começa
            # imediatamente ao entrar no estado.
            self.press_count += 1

            print(
                f"[DOG] Impatient sequence: "
                f"{self.impatient_sequence_count}"
            )

            print(
                f"[DOG] Fast press: "
                f"{self.impatient_press_count}/"
                f"{self.IMPATIENT_PRESS_COUNT}"
            )

        # Finalizou a alimentação.
        elif new_state == DogState.HAPPY:

            self.bowl_removed = False

            print(
                "[DOG] Finished eating"
            )

        # Caminhar até o local de descanso.
        elif new_state == DogState.WALKING_TO_REST:

            print(
                "[DOG] Walking to resting spot"
            )

        # Começar a deitar.
        elif new_state == DogState.LYING_DOWN:

            print(
                "[DOG] Lying down"
            )

        # Entrar em repouso.
        elif new_state == DogState.SLEEPING:

            print(
                "[DOG] Sleeping"
            )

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

    def notify_bowl_removed(self):

        # Recebe a confirmação de que
        # o cursor recolheu a tigela.
        if self.state != DogState.HAPPY:
            return False

        if self.bowl_removed:
            return False

        self.bowl_removed = True

        print(
            "[DOG] Bowl removed"
        )

        return True

    def update_impatient(self):

        # Identificar o pressionamento atual
        current_press = min(
            int(
                self.elapsed
                / self.IMPATIENT_CYCLE_DURATION
            ) + 1,
            self.IMPATIENT_PRESS_COUNT
        )

        # Contabilizar novos pressionamentos
        if current_press > self.impatient_press_count:

            difference = (
                current_press
                - self.impatient_press_count
            )

            self.press_count += difference

            self.impatient_press_count = (
                current_press
            )

            print(
                f"[DOG] Fast press: "
                f"{self.impatient_press_count}/"
                f"{self.IMPATIENT_PRESS_COUNT}"
            )

        # Finalizou a sequência rápida.
        # Agora faz uma pausa para latir.
        if self.progress >= 1.0:

            self.change(
                DogState.ANGRY
            )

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

                # Depois da segunda tentativa,
                # começa a demonstrar impaciência.
                if self.normal_press_count >= 2:

                    self.change(
                        DogState.IMPATIENT
                    )

                else:

                    self.change(
                        DogState.PRESSING
                    )

        elif self.state == DogState.IMPATIENT:

            self.update_impatient()

        elif self.state == DogState.ANGRY:

            if self.progress >= 1.0:

                # Após latir, volta a apertar
                # rapidamente o botão.
                self.change(
                    DogState.IMPATIENT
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

            # Permanece feliz enquanto
            # o cursor recolhe a tigela.
            if (
                self.progress >= 1.0
                and self.bowl_removed
            ):

                self.change(
                    DogState.WALKING_TO_REST
                )

        elif self.state == DogState.WALKING_TO_REST:

            # Caminha um pouco para a direita
            # até alcançar o local de descanso.
            if reached_target:

                self.change(
                    DogState.LYING_DOWN
                )

        elif self.state == DogState.LYING_DOWN:

            # Aguarda a animação de deitar
            # ser completamente executada.
            if self.progress >= 1.0:

                self.change(
                    DogState.SLEEPING
                )

        elif self.state == DogState.SLEEPING:

            # Permanece dormindo.
            # A animação de respiração e Zzz
            # será controlada pelo personagem.
            pass
