
import math
import pygame

from enum import Enum, auto


class CursorState(Enum):

    HIDDEN = auto()
    IDLE = auto()
    MOVING = auto()
    PUSHING = auto()
    CARRYING = auto()
    POURING = auto()


class Cursor:

    def __init__(self, x=1100, y=300):

        # Posição
        self.x = float(x)
        self.y = float(y)

        self.start_x = self.x
        self.start_y = self.y

        self.target_x = self.x
        self.target_y = self.y

        # Movimento
        self.elapsed = 0.0
        self.move_elapsed = 0.0
        self.move_duration = 1.0

        self.moving = False
        self.visible = False

        # Estado
        self.state = CursorState.HIDDEN

        # Identidade visual
        self.color = (235, 235, 235)
        self.outline_color = (20, 20, 20)

        self.scale = 1.2
        self.rotation = 0.0

        # Animação de clique
        self.click_elapsed = 0.0
        self.click_duration = 0.25
        self.clicking = False

    @property
    def position(self):

        return self.x, self.y

    @property
    def arrived(self):

        return not self.moving

    @property
    def progress(self):

        if self.move_duration <= 0:
            return 1.0

        return min(
            self.move_elapsed / self.move_duration,
            1.0
        )

    @staticmethod
    def lerp(start, end, amount):

        return start + (end - start) * amount

    @staticmethod
    def smoothstep(value):

        value = max(0.0, min(1.0, value))

        return value * value * (3 - 2 * value)

    def set_state(self, state):

        if self.state == state:
            return

        previous_state = self.state

        self.state = state

        print(
            f"[CURSOR] {previous_state.name}"
            f" -> {self.state.name}"
        )

    def show(self):

        self.visible = True

        if self.state == CursorState.HIDDEN:
            self.set_state(CursorState.IDLE)

    def hide(self):

        self.visible = False
        self.moving = False
        self.clicking = False

        self.set_state(CursorState.HIDDEN)

    def set_position(self, x, y):

        self.x = float(x)
        self.y = float(y)

        self.start_x = self.x
        self.start_y = self.y

        self.target_x = self.x
        self.target_y = self.y

        self.moving = False

    def move_to(
        self,
        x,
        y,
        duration=1.0,
        state=CursorState.MOVING
    ):

        self.show()

        self.start_x = self.x
        self.start_y = self.y

        self.target_x = float(x)
        self.target_y = float(y)

        self.move_elapsed = 0.0
        self.move_duration = max(
            0.01,
            duration
        )

        self.moving = True

        self.set_state(state)

    def enter(
        self,
        target_x,
        target_y,
        screen_width=1000,
        duration=1.0
    ):

        # Entrar pela lateral direita
        self.set_position(
            screen_width + 50,
            target_y
        )

        self.move_to(
            target_x,
            target_y,
            duration
        )

    def exit(
        self,
        screen_width=1000,
        duration=0.8
    ):

        # Sair pela lateral direita
        self.move_to(
            screen_width + 50,
            self.y,
            duration
        )

    def push_to(
        self,
        x,
        y,
        duration=1.5
    ):

        # Movimento de empurrar a tigela
        self.move_to(
            x,
            y,
            duration,
            CursorState.PUSHING
        )

    def carry_to(
        self,
        x,
        y,
        duration=1.2
    ):

        # Movimento carregando o pacote
        self.move_to(
            x,
            y,
            duration,
            CursorState.CARRYING
        )

    def pour(self):

        # Iniciar gesto de despejar ração
        self.moving = False

        self.set_state(
            CursorState.POURING
        )

    def idle(self):

        self.moving = False

        self.set_state(
            CursorState.IDLE
        )

    def click(self):

        self.click_elapsed = 0.0
        self.clicking = True

    def update_movement(self, dt):

        if not self.moving:
            return

        self.move_elapsed += dt

        progress = self.smoothstep(
            self.progress
        )

        self.x = self.lerp(
            self.start_x,
            self.target_x,
            progress
        )

        self.y = self.lerp(
            self.start_y,
            self.target_y,
            progress
        )

        if self.progress >= 1.0:

            self.x = self.target_x
            self.y = self.target_y

            self.moving = False

            if self.state == CursorState.MOVING:

                self.set_state(
                    CursorState.IDLE
                )

    def update_rotation(self, dt):

        target_rotation = 0.0

        # Inclinação durante o esforço
        if self.state == CursorState.PUSHING:

            if self.moving:

                target_rotation = (
                    -0.12
                    + math.sin(
                        self.elapsed * 12
                    ) * 0.04
                )

        # Balanço enquanto carrega a ração
        elif self.state == CursorState.CARRYING:

            if self.moving:

                target_rotation = math.sin(
                    self.elapsed * 6
                ) * 0.08

        # Pequenos movimentos despejando
        elif self.state == CursorState.POURING:

            target_rotation = (
                -0.20
                + math.sin(
                    self.elapsed * 10
                ) * 0.08
            )

        blend = 1.0 - math.exp(
            -12.0 * dt
        )

        self.rotation = self.lerp(
            self.rotation,
            target_rotation,
            blend
        )

    def update_click(self, dt):

        if not self.clicking:
            return

        self.click_elapsed += dt

        if self.click_elapsed >= self.click_duration:

            self.clicking = False
            self.click_elapsed = 0.0

    def update(self, dt):

        self.elapsed += dt

        if not self.visible:
            return

        self.update_movement(dt)
        self.update_rotation(dt)
        self.update_click(dt)

    def transform_point(
        self,
        x,
        y,
        scale,
        offset_y=0.0
    ):

        x *= scale
        y *= scale

        cosine = math.cos(
            self.rotation
        )

        sine = math.sin(
            self.rotation
        )

        rotated_x = (
            x * cosine
            - y * sine
        )

        rotated_y = (
            x * sine
            + y * cosine
        )

        return (
            round(self.x + rotated_x),
            round(
                self.y
                + rotated_y
                + offset_y
            )
        )

    def draw_click_effect(self, surface):

        if not self.clicking:
            return

        progress = min(
            self.click_elapsed
            / self.click_duration,
            1.0
        )

        radius = 5 + progress * 15

        opacity = int(
            180 * (1.0 - progress)
        )

        size = 48

        effect = pygame.Surface(
            (size, size),
            pygame.SRCALPHA
        )

        pygame.draw.circle(
            effect,
            (235, 235, 235, opacity),
            (size // 2, size // 2),
            round(radius),
            1
        )

        surface.blit(
            effect,
            (
                round(self.x - size / 2),
                round(self.y - size / 2)
            )
        )

    def draw(self, surface):

        if not self.visible:
            return

        scale = self.scale
        offset_y = 0.0

        # Balanço durante o transporte
        if (
            self.state == CursorState.CARRYING
            and self.moving
        ):

            offset_y = math.sin(
                self.elapsed * 8
            ) * 2

        # Compressão durante o clique
        if self.clicking:

            progress = min(
                self.click_elapsed
                / self.click_duration,
                1.0
            )

            scale *= (
                1.0
                - math.sin(
                    progress * math.pi
                ) * 0.12
            )

        # Formato clássico do cursor
        shape = [
            (0, 0),
            (0, 25),
            (7, 18),
            (13, 30),
            (18, 27),
            (12, 16),
            (23, 16)
        ]

        points = [
            self.transform_point(
                x,
                y,
                scale,
                offset_y
            )
            for x, y in shape
        ]

        # Efeito visual do clique
        self.draw_click_effect(surface)

        # Preenchimento
        pygame.draw.polygon(
            surface,
            self.color,
            points
        )

        # Contorno
        pygame.draw.polygon(
            surface,
            self.outline_color,
            points,
            2
        )
