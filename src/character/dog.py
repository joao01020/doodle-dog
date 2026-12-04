
import math
import pygame


class Dog:

    def __init__(self, x, y):
        self.x = float(x)
        self.y = y

        self.speed = 100
        self.phase = 0.0
        self.walking = True
        self.target_x = 480

        self.color = (230, 230, 230)
        self.thickness = 2

    def update(self, dt):

        if self.walking:
            self.x = min(
                self.x + self.speed * dt,
                self.target_x
            )

            self.phase += dt * 10

            if self.x >= self.target_x:
                self.walking = False

    def line(self, surface, points):
        translated = [
            (int(self.x + x), int(self.y + y))
            for x, y in points
        ]

        pygame.draw.lines(
            surface,
            self.color,
            False,
            translated,
            self.thickness
        )

    def draw(self, surface):

        phase = self.phase

        bob = (
            math.sin(phase * 2) * 2
            if self.walking else 0
        )

        # Corpo
        self.line(surface, [
            (-65, -65 + bob),
            (-45, -72 + bob),
            (-15, -70 + bob),
            (10, -60 + bob),
            (5, -40 + bob),
            (-25, -35 + bob),
            (-60, -40 + bob),
            (-65, -65 + bob)
        ])

        # Cabeça
        self.line(surface, [
            (0, -60 + bob),
            (-5, -85 + bob),
            (5, -105 + bob),
            (25, -110 + bob),
            (42, -100 + bob),
            (48, -85 + bob),
            (65, -80 + bob),
            (63, -65 + bob),
            (42, -60 + bob),
            (20, -55 + bob),
            (0, -60 + bob)
        ])

        # Orelha caída
        self.line(surface, [
            (12, -104 + bob),
            (-2, -110 + bob),
            (-10, -95 + bob),
            (-5, -75 + bob),
            (8, -70 + bob),
            (12, -104 + bob)
        ])

        # Olho
        pygame.draw.circle(
            surface,
            self.color,
            (int(self.x + 35),
             int(self.y - 92 + bob)),
            3
        )

        # Nariz
        pygame.draw.circle(
            surface,
            self.color,
            (int(self.x + 63),
             int(self.y - 76 + bob)),
            4
        )

        # Boca
        self.line(surface, [
            (43, -69 + bob),
            (49, -65 + bob),
            (56, -69 + bob)
        ])

        # Patas articuladas
        for index, offset in enumerate(
            [-55, -40, -10, 5]
        ):
            swing = 0

            if self.walking:
                swing = math.sin(
                    phase + index * math.pi
                ) * 12

            self.line(surface, [
                (offset, -40 + bob),
                (offset + swing * 0.5, -20),
                (offset + swing, 0),
                (offset + swing + 8, 0)
            ])

        # Rabo
        wag = math.sin(phase) * 10

        self.line(surface, [
            (-65, -60 + bob),
            (-82, -75 + wag),
            (-88, -95 + wag)
        ])
