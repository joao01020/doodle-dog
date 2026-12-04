
import math
import random
import pygame


class Bowl:

    def __init__(self, x=1100, y=450):

        # Posição
        self.x = float(x)
        self.y = float(y)

        # Dimensões
        self.width = 86
        self.height = 30

        # Identidade visual
        self.color = (230, 230, 230)
        self.background = (18, 18, 18)
        self.food_color = (174, 130, 84)

        self.thickness = 2

        # Visibilidade
        self.visible = False

        # Movimento
        self.start_x = self.x
        self.target_x = self.x

        self.moving = False
        self.move_elapsed = 0.0
        self.move_duration = 1.5

        # Animação de balanço
        self.rotation = 0.0
        self.wobble_elapsed = 0.0
        self.wobbling = False

        # Armazenamento da ração
        self.food = []
        self.capacity = 30

        # Consumo da ração
        self.eating = False
        self.eat_elapsed = 0.0
        self.eat_interval = 0.12

    @property
    def position(self):

        return self.x, self.y

    @property
    def arrived(self):

        return not self.moving

    @property
    def food_count(self):

        return len(self.food)

    @property
    def is_empty(self):

        return len(self.food) == 0

    @property
    def is_full(self):

        return len(self.food) >= self.capacity

    @property
    def opening_position(self):

        # Posição onde a ração deverá cair
        return (
            self.x,
            self.y - self.height
        )

    @property
    def right_edge(self):

        # Ponto de contato com o cursor
        return self.x + self.width / 2

    @staticmethod
    def lerp(start, end, amount):

        return start + (end - start) * amount

    @staticmethod
    def smoothstep(value):

        value = max(0.0, min(1.0, value))

        return value * value * (3 - 2 * value)

    def show(self):

        self.visible = True

    def hide(self):

        self.visible = False
        self.moving = False
        self.eating = False
        self.wobbling = False
        self.rotation = 0.0

    def set_position(self, x, y=None):

        self.x = float(x)

        if y is not None:
            self.y = float(y)

        self.moving = False

    def move_to(self, x, duration=1.5):

        self.show()

        self.start_x = self.x
        self.target_x = float(x)

        self.move_elapsed = 0.0

        self.move_duration = max(
            0.01,
            duration
        )

        self.moving = True

        self.wobbling = False
        self.rotation = 0.0

    def enter(
        self,
        target_x=780,
        screen_width=1000,
        duration=1.5
    ):

        # Começar fora da tela
        self.set_position(
            screen_width + self.width
        )

        self.move_to(
            target_x,
            duration
        )

    def follow_cursor(self, cursor):

        # Manter a lateral da tigela
        # encostada na ponta do cursor
        self.show()

        self.moving = False

        self.x = (
            cursor.x - self.width / 2
        )

    def wobble(self):

        # Pequeno balanço ao parar
        self.wobble_elapsed = 0.0
        self.wobbling = True

    def add_food(self, amount=1):

        added = 0

        for _ in range(amount):

            if self.is_full:
                break

            grain = {
                "x": random.uniform(
                    -self.width * 0.32,
                    self.width * 0.32
                ),

                "y": random.uniform(
                    -self.height - 5,
                    -self.height + 4
                ),

                "radius": random.randint(2, 4),

                "shade": random.randint(-15, 15)
            }

            self.food.append(grain)

            added += 1

        return added

    def remove_food(self, amount=1):

        removed = 0

        for _ in range(amount):

            if self.is_empty:
                break

            self.food.pop()

            removed += 1

        return removed

    def fill(self):

        return self.add_food(
            self.capacity - self.food_count
        )

    def clear(self):

        self.food.clear()

        self.eating = False
        self.eat_elapsed = 0.0

    def start_eating(self):

        if self.is_empty:
            return False

        self.eating = True
        self.eat_elapsed = 0.0

        return True

    def stop_eating(self):

        self.eating = False
        self.eat_elapsed = 0.0

    def update_movement(self, dt):

        if not self.moving:
            return

        self.move_elapsed += dt

        progress = min(
            self.move_elapsed
            / self.move_duration,
            1.0
        )

        smooth_progress = self.smoothstep(
            progress
        )

        self.x = self.lerp(
            self.start_x,
            self.target_x,
            smooth_progress
        )

        if progress >= 1.0:

            self.x = self.target_x

            self.moving = False

            self.wobble()

    def update_wobble(self, dt):

        if not self.wobbling:
            return

        self.wobble_elapsed += dt

        damping = math.exp(
            -self.wobble_elapsed * 8
        )

        self.rotation = (
            math.sin(
                self.wobble_elapsed * 18
            )
            * damping
            * 0.08
        )

        if self.wobble_elapsed >= 0.8:

            self.rotation = 0.0
            self.wobbling = False

    def update_eating(self, dt):

        if not self.eating:
            return

        self.eat_elapsed += dt

        while (
            self.eat_elapsed >= self.eat_interval
            and not self.is_empty
        ):

            self.eat_elapsed -= self.eat_interval

            self.remove_food()

        if self.is_empty:

            self.stop_eating()

            print("[BOWL] Food finished")

    def update(self, dt):

        if not self.visible:
            return

        self.update_movement(dt)
        self.update_wobble(dt)
        self.update_eating(dt)

    def point(self, x, y):

        cosine = math.cos(self.rotation)
        sine = math.sin(self.rotation)

        rotated_x = (
            x * cosine - y * sine
        )

        rotated_y = (
            x * sine + y * cosine
        )

        return (
            round(self.x + rotated_x),
            round(self.y + rotated_y)
        )

    def curve(self, surface, points):

        # Interpolação Catmull-Rom
        if len(points) < 2:
            return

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
            self.color,
            False,
            result,
            self.thickness
        )

    def draw_back_rim(self, surface):

        half = self.width / 2

        # Parte traseira da abertura
        self.curve(surface, [
            (-half, -self.height),
            (-half * 0.65, -self.height - 7),
            (0, -self.height - 9),
            (half * 0.65, -self.height - 7),
            (half, -self.height)
        ])

    def draw_food(self, surface):

        for grain in self.food:

            shade = grain["shade"]

            color = tuple(
                max(0, min(255, value + shade))
                for value in self.food_color
            )

            pygame.draw.circle(
                surface,
                color,
                self.point(
                    grain["x"],
                    grain["y"]
                ),
                grain["radius"]
            )

    def draw_body(self, surface):

        half = self.width / 2

        # Preenchimento frontal
        body = [
            (-half, -self.height),
            (-half * 0.70, -3),
            (-half * 0.55, 0),
            (half * 0.55, 0),
            (half * 0.70, -3),
            (half, -self.height),
            (half * 0.65, -self.height + 6),
            (0, -self.height + 9),
            (-half * 0.65, -self.height + 6)
        ]

        pygame.draw.polygon(
            surface,
            self.background,
            [
                self.point(x, y)
                for x, y in body
            ]
        )

        # Contorno externo
        self.curve(surface, [
            (-half, -self.height),
            (-half * 0.85, -15),
            (-half * 0.70, -3),
            (-half * 0.55, 0),
            (0, 0),
            (half * 0.55, 0),
            (half * 0.70, -3),
            (half * 0.85, -15),
            (half, -self.height)
        ])

    def draw_front_rim(self, surface):

        half = self.width / 2

        # Parte dianteira da abertura
        self.curve(surface, [
            (-half, -self.height),
            (-half * 0.65, -self.height + 6),
            (0, -self.height + 9),
            (half * 0.65, -self.height + 6),
            (half, -self.height)
        ])

    def draw_symbol(self, surface):

        # Pequena pata desenhada na tigela
        center_y = -10

        pygame.draw.circle(
            surface,
            self.color,
            self.point(0, center_y),
            3
        )

        toes = [
            (-5, center_y - 5),
            (-2, center_y - 7),
            (2, center_y - 7),
            (5, center_y - 5)
        ]

        for x, y in toes:

            pygame.draw.circle(
                surface,
                self.color,
                self.point(x, y),
                1
            )

    def draw_back(self, surface):

        if not self.visible:
            return

        self.draw_back_rim(surface)
        self.draw_food(surface)

    def draw_front(self, surface):

        if not self.visible:
            return

        self.draw_body(surface)
        self.draw_front_rim(surface)
        self.draw_symbol(surface)

    def draw(self, surface):

        self.draw_back(surface)
        self.draw_front(surface)
