
import math
import pygame

from enum import Enum, auto


class FoodBagState(Enum):

    HIDDEN = auto()
    IDLE = auto()
    CARRYING = auto()
    TILTING = auto()
    POURING = auto()
    RETURNING = auto()


class FoodBag:

    def __init__(self, x=1100, y=250):

        # Posição
        self.x = float(x)
        self.y = float(y)

        # Dimensões
        self.width = 58
        self.height = 84

        # Identidade visual
        self.color = (230, 230, 230)
        self.background = (18, 18, 18)
        self.label_color = (174, 130, 84)

        self.thickness = 2

        # Estado
        self.state = FoodBagState.HIDDEN
        self.visible = False

        # Animação
        self.elapsed = 0.0
        self.state_elapsed = 0.0

        self.rotation = 0.0
        self.start_rotation = 0.0
        self.target_rotation = 0.0

        self.rotation_duration = 0.8

        # Movimento de balanço
        self.bob = 0.0
        self.shake_x = 0.0
        self.shake_y = 0.0

        # Abertura do pacote
        self.opened = False

        # Capacidade
        self.capacity = 30
        self.food_count = self.capacity

        # Posição relativa ao cursor
        self.cursor_offset_x = -30
        self.cursor_offset_y = 20

    @property
    def position(self):

        return self.x, self.y

    @property
    def is_empty(self):

        return self.food_count <= 0

    @property
    def is_pouring(self):

        return self.state == FoodBagState.POURING

    @property
    def opening_position(self):

        # Coordenadas reais da abertura,
        # considerando a inclinação do pacote.
        return self.point(
            0,
            -self.height / 2
        )

    @property
    def pouring_direction(self):

        # Direção para emissão das partículas
        return (
            math.sin(self.rotation),
            -math.cos(self.rotation)
        )

    @property
    def progress(self):

        return min(
            self.state_elapsed
            / self.rotation_duration,
            1.0
        )

    @staticmethod
    def lerp(start, end, amount):

        return start + (end - start) * amount

    @staticmethod
    def smoothstep(value):

        value = max(
            0.0,
            min(1.0, value)
        )

        return value * value * (3 - 2 * value)

    def set_state(self, state):

        if self.state == state:
            return

        previous_state = self.state

        self.state = state
        self.state_elapsed = 0.0

        print(
            f"[FOOD BAG] {previous_state.name}"
            f" -> {self.state.name}"
        )

    def show(self):

        self.visible = True

        if self.state == FoodBagState.HIDDEN:

            self.set_state(
                FoodBagState.IDLE
            )

    def hide(self):

        self.visible = False

        self.rotation = 0.0
        self.bob = 0.0

        self.shake_x = 0.0
        self.shake_y = 0.0

        self.set_state(
            FoodBagState.HIDDEN
        )

    def set_position(self, x, y):

        self.x = float(x)
        self.y = float(y)

    def follow_cursor(self, cursor):

        # Acompanhar o movimento do cursor
        self.x = (
            cursor.x
            + self.cursor_offset_x
        )

        self.y = (
            cursor.y
            + self.cursor_offset_y
        )

    def carry(self):

        self.show()

        self.set_state(
            FoodBagState.CARRYING
        )

    def idle(self):

        self.set_state(
            FoodBagState.IDLE
        )

    def open(self):

        self.opened = True

    def close(self):

        self.opened = False

    def start_pouring(
        self,
        angle=155,
        duration=0.8
    ):

        if self.is_empty:
            return False

        self.show()
        self.open()

        self.start_rotation = self.rotation

        self.target_rotation = math.radians(
            angle
        )

        self.rotation_duration = max(
            0.01,
            duration
        )

        self.set_state(
            FoodBagState.TILTING
        )

        return True

    def stop_pouring(self, duration=0.8):

        self.start_rotation = self.rotation
        self.target_rotation = 0.0

        self.rotation_duration = max(
            0.01,
            duration
        )

        self.set_state(
            FoodBagState.RETURNING
        )

    def release_food(self, amount=1):

        # A emissão será controlada
        # pelo sistema de partículas.
        if not self.is_pouring:
            return 0

        released = min(
            max(0, int(amount)),
            self.food_count
        )

        self.food_count -= released

        return released

    def refill(self):

        self.food_count = self.capacity

    def reset(self):

        self.hide()
        self.close()
        self.refill()

    def update_carrying(self, dt):

        target_rotation = math.sin(
            self.elapsed * 6
        ) * 0.08

        blend = 1.0 - math.exp(
            -12.0 * dt
        )

        self.rotation = self.lerp(
            self.rotation,
            target_rotation,
            blend
        )

        self.bob = math.sin(
            self.elapsed * 8
        ) * 2

    def update_tilting(self):

        progress = self.smoothstep(
            self.progress
        )

        self.rotation = self.lerp(
            self.start_rotation,
            self.target_rotation,
            progress
        )

        if self.progress >= 1.0:

            self.rotation = self.target_rotation

            self.set_state(
                FoodBagState.POURING
            )

    def update_pouring(self):

        # Pequenos movimentos para
        # simular o pacote sendo sacudido.
        self.rotation = (
            self.target_rotation
            + math.sin(
                self.state_elapsed * 14
            ) * 0.035
        )

        self.shake_x = math.sin(
            self.state_elapsed * 18
        ) * 1.5

        self.shake_y = math.cos(
            self.state_elapsed * 18
        ) * 1.0

    def update_returning(self):

        progress = self.smoothstep(
            self.progress
        )

        self.rotation = self.lerp(
            self.start_rotation,
            self.target_rotation,
            progress
        )

        if self.progress >= 1.0:

            self.rotation = 0.0

            self.close()

            self.set_state(
                FoodBagState.IDLE
            )

    def update(self, dt):

        if not self.visible:
            return

        self.elapsed += dt
        self.state_elapsed += dt

        self.bob = 0.0
        self.shake_x = 0.0
        self.shake_y = 0.0

        if self.state == FoodBagState.CARRYING:

            self.update_carrying(dt)

        elif self.state == FoodBagState.TILTING:

            self.update_tilting()

        elif self.state == FoodBagState.POURING:

            self.update_pouring()

        elif self.state == FoodBagState.RETURNING:

            self.update_returning()

    def point(self, x, y):

        # Rotação das coordenadas locais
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
            round(
                self.x
                + rotated_x
                + self.shake_x
            ),

            round(
                self.y
                + rotated_y
                + self.bob
                + self.shake_y
            )
        )

    def curve(
        self,
        surface,
        points,
        color=None,
        thickness=None
    ):

        # Interpolação Catmull-Rom
        if len(points) < 2:
            return

        if color is None:
            color = self.color

        if thickness is None:
            thickness = self.thickness

        extended = [
            points[0],
            *points,
            points[-1]
        ]

        result = []

        for i in range(len(extended) - 3):

            p0 = extended[i]
            p1 = extended[i + 1]
            p2 = extended[i + 2]
            p3 = extended[i + 3]

            for step in range(12):

                t = step / 12
                t2 = t * t
                t3 = t2 * t

                x = 0.5 * (
                    2 * p1[0]
                    + (-p0[0] + p2[0]) * t
                    + (
                        2 * p0[0]
                        - 5 * p1[0]
                        + 4 * p2[0]
                        - p3[0]
                    ) * t2
                    + (
                        -p0[0]
                        + 3 * p1[0]
                        - 3 * p2[0]
                        + p3[0]
                    ) * t3
                )

                y = 0.5 * (
                    2 * p1[1]
                    + (-p0[1] + p2[1]) * t
                    + (
                        2 * p0[1]
                        - 5 * p1[1]
                        + 4 * p2[1]
                        - p3[1]
                    ) * t2
                    + (
                        -p0[1]
                        + 3 * p1[1]
                        - 3 * p2[1]
                        + p3[1]
                    ) * t3
                )

                result.append(
                    self.point(x, y)
                )

        result.append(
            self.point(*points[-1])
        )

        pygame.draw.lines(
            surface,
            color,
            False,
            result,
            thickness
        )

    def draw_body(self, surface):

        half_w = self.width / 2
        half_h = self.height / 2

        # Formato levemente irregular
        points = [
            (-half_w + 5, -half_h),
            (half_w - 5, -half_h),
            (half_w - 3, -half_h + 12),
            (half_w, 0),
            (half_w + 2, half_h - 8),
            (half_w - 4, half_h),
            (-half_w + 4, half_h),
            (-half_w - 2, half_h - 8),
            (-half_w, 0),
            (-half_w + 3, -half_h + 12)
        ]

        # Preenchimento
        pygame.draw.polygon(
            surface,
            self.background,
            [
                self.point(x, y)
                for x, y in points
            ]
        )

        # Contorno orgânico
        self.curve(
            surface,
            [
                *points,
                points[0]
            ]
        )

    def draw_seals(self, surface):

        half_w = self.width / 2
        half_h = self.height / 2

        # Costura inferior
        self.curve(surface, [
            (-half_w + 2, half_h - 7),
            (0, half_h - 9),
            (half_w - 2, half_h - 7)
        ])

        if not self.opened:

            # Costura superior fechada
            self.curve(surface, [
                (-half_w + 5, -half_h + 7),
                (0, -half_h + 8),
                (half_w - 5, -half_h + 7)
            ])

    def draw_opening(self, surface):

        if not self.opened:
            return

        half_w = self.width / 2
        half_h = self.height / 2

        # Abertura superior
        opening = [
            (-half_w + 5, -half_h),
            (-half_w * 0.5, -half_h - 4),
            (0, -half_h - 5),
            (half_w * 0.5, -half_h - 4),
            (half_w - 5, -half_h),
            (half_w * 0.5, -half_h + 4),
            (0, -half_h + 5),
            (-half_w * 0.5, -half_h + 4)
        ]

        pygame.draw.polygon(
            surface,
            (8, 8, 8),
            [
                self.point(x, y)
                for x, y in opening
            ]
        )

        self.curve(
            surface,
            [
                *opening,
                opening[0]
            ]
        )

    def draw_folds(self, surface):

        # Pequenas dobras da embalagem
        self.curve(
            surface,
            [
                (-22, -23),
                (-18, -15),
                (-21, -7)
            ],
            thickness=1
        )

        self.curve(
            surface,
            [
                (23, 18),
                (18, 26),
                (21, 33)
            ],
            thickness=1
        )

    def draw_label(self, surface):

        # Faixa decorativa
        self.curve(
            surface,
            [
                (-23, -13),
                (0, -15),
                (23, -13)
            ],
            color=self.label_color,
            thickness=2
        )

        self.curve(
            surface,
            [
                (-23, 16),
                (0, 18),
                (23, 16)
            ],
            color=self.label_color,
            thickness=2
        )

    def draw_bone(self, surface):

        # Símbolo de osso desenhado à mão
        bone = [
            (-12, -3),
            (-16, -7),
            (-19, -4),
            (-17, 0),
            (-19, 4),
            (-16, 7),
            (-12, 3),
            (12, 3),
            (16, 7),
            (19, 4),
            (17, 0),
            (19, -4),
            (16, -7),
            (12, -3),
            (-12, -3)
        ]

        self.curve(
            surface,
            bone,
            thickness=2
        )

    def draw(self, surface):

        if not self.visible:
            return

        self.draw_body(surface)
        self.draw_seals(surface)
        self.draw_folds(surface)
        self.draw_label(surface)
        self.draw_bone(surface)
        self.draw_opening(surface)
