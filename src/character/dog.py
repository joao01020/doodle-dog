
import math
import pygame


class Dog:

    def __init__(self, x, y):
        self.x = float(x)
        self.y = y

        # Movimento
        self.speed = 100
        self.phase = 0.0
        self.elapsed = 0.0

        self.walking = True
        self.target_x = 480

        # Identidade visual
        self.color = (230, 230, 230)
        self.thickness = 2

    def update(self, dt):

        self.elapsed += dt

        if self.walking:

            self.x = min(
                self.x + self.speed * dt,
                self.target_x
            )

            self.phase += dt * 8

            if self.x >= self.target_x:
                self.walking = False

    def point(self, x, y):

        return (
            round(self.x + x),
            round(self.y + y)
        )

    def curve(self, surface, points):

        # Interpolação Catmull-Rom
        # Suaviza os contornos do desenho.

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

                result.append(self.point(x, y))

        result.append(self.point(*points[-1]))

        pygame.draw.lines(
            surface,
            self.color,
            False,
            result,
            self.thickness
        )

    def draw_leg(self, surface, x, y, phase, bob):

        swing = 0
        lift = 0

        if self.walking:

            swing = math.sin(phase) * 12

            lift = max(
                0,
                math.cos(phase)
            ) * 9

        self.curve(surface, [
            (x, y + bob),
            (x + swing * 0.4, -19),
            (x + swing, -lift),
            (x + swing + 7, -lift)
        ])

    def draw_tail(self, surface, bob):

        wag = math.sin(
            self.elapsed * 6
        ) * 7

        self.curve(surface, [
            (-63, -59 + bob),
            (-77, -68 + bob),
            (-87, -84 + wag),
            (-89, -96 + wag)
        ])

    def draw_body(self, surface, bob):

        # Costas
        self.curve(surface, [
            (-63, -59 + bob),
            (-45, -69 + bob),
            (-20, -68 + bob),
            (5, -59 + bob)
        ])

        # Barriga
        self.curve(surface, [
            (-63, -59 + bob),
            (-65, -47 + bob),
            (-48, -36 + bob),
            (-20, -34 + bob),
            (5, -40 + bob)
        ])

    def draw_head(self, surface, bob):

        head_bob = bob * 0.7

        # Contorno da cabeça
        self.curve(surface, [
            (5, -40 + bob),
            (0, -65 + head_bob),
            (-2, -85 + head_bob),
            (9, -104 + head_bob),
            (28, -109 + head_bob),
            (43, -98 + head_bob),
            (49, -83 + head_bob),
            (65, -78 + head_bob),
            (66, -69 + head_bob),
            (53, -61 + head_bob),
            (33, -60 + head_bob)
        ])

        # Movimento da orelha
        ear_swing = 0

        if self.walking:
            ear_swing = math.sin(
                self.phase
            ) * 3

        # Orelha caída
        self.curve(surface, [
            (12, -104 + head_bob),
            (-2, -107 + head_bob),
            (-10, -94 + head_bob),
            (-7 + ear_swing, -78 + head_bob),
            (3 + ear_swing, -73 + head_bob),
            (12, -86 + head_bob),
            (12, -104 + head_bob)
        ])

        # Olho e piscada
        blinking = self.elapsed % 4.5 < 0.12

        if blinking:

            pygame.draw.line(
                surface,
                self.color,
                self.point(32, -90 + head_bob),
                self.point(38, -90 + head_bob),
                2
            )

        else:

            pygame.draw.circle(
                surface,
                self.color,
                self.point(35, -90 + head_bob),
                2
            )

        # Nariz
        pygame.draw.circle(
            surface,
            self.color,
            self.point(64, -75 + head_bob),
            3
        )

        # Boca
        self.curve(surface, [
            (46, -69 + head_bob),
            (52, -65 + head_bob),
            (59, -69 + head_bob)
        ])

    def draw(self, surface):

        if self.walking:

            bob = math.sin(
                self.phase * 2
            ) * 2

        else:

            # Respiração em repouso
            bob = math.sin(
                self.elapsed * 2.5
            ) * 1.2

        # Rabo
        self.draw_tail(surface, bob)

        # Patas distantes
        self.draw_leg(
            surface,
            -43,
            -38,
            self.phase + math.pi,
            bob
        )

        self.draw_leg(
            surface,
            4,
            -40,
            self.phase,
            bob
        )

        # Corpo
        self.draw_body(surface, bob)

        # Patas próximas
        self.draw_leg(
            surface,
            -57,
            -40,
            self.phase,
            bob
        )

        self.draw_leg(
            surface,
            -10,
            -37,
            self.phase + math.pi,
            bob
        )

        # Cabeça e expressões
        self.draw_head(surface, bob)
