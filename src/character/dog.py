
import math
import pygame

from .states import DogState, DogStateMachine


class Dog:

    def __init__(self, x, y):
        self.x = float(x)
        self.y = y

        # Máquina de estados
        self.state_machine = DogStateMachine()

        # Movimento
        self.speed = 100
        self.phase = 0.0
        self.elapsed = 0.0

        self.walking = True
        self.target_x = 510

        # Posição do botão
        self.button_x = 585
        self.button_height = 25
        self.pressed_height = 18

        # Postura do personagem
        self.climb_amount = 0.0
        self.body_angle = 0.0
        self.body_shift = 0.0
        self.paw_height = 0.0

        # Identidade visual
        self.color = (230, 230, 230)
        self.thickness = 2

    @property
    def state(self):

        return self.state_machine.state

    @property
    def progress(self):

        return self.state_machine.progress

    @property
    def button_pressed(self):

        return self.state_machine.button_pressed

    def feed(self):

        return self.state_machine.feed()

    @staticmethod
    def smoothstep(value):

        value = max(0.0, min(1.0, value))

        return value * value * (3 - 2 * value)

    @staticmethod
    def lerp(start, end, amount):

        return start + (end - start) * amount

    def update(self, dt):

        self.elapsed += dt

        self.walking = (
            self.state == DogState.WALKING
        )

        if self.walking:

            self.x = min(
                self.x + self.speed * dt,
                self.target_x
            )

            self.phase += dt * 8

        self.state_machine.update(
            dt,
            reached_target=self.x >= self.target_x
        )

        self.walking = (
            self.state == DogState.WALKING
        )

        self.update_pose(dt)

    def update_pose(self, dt):

        state = self.state

        target_climb = 0.0
        target_angle = 0.0
        target_shift = 0.0
        target_height = 0.0

        # Subida gradual sobre o botão
        if state == DogState.CLIMBING:

            progress = self.smoothstep(
                self.progress
            )

            target_climb = progress
            target_angle = -0.20 * progress
            target_shift = 20 * progress
            target_height = (
                self.button_height * progress
            )

        # Apoiar o peso sobre o botão
        elif state == DogState.PRESSING:

            target_climb = 1.0
            target_angle = -0.10
            target_shift = 24
            target_height = self.pressed_height

        # Esperar apoiado sobre o botão
        elif state == DogState.WAITING:

            target_climb = 1.0
            target_angle = -0.20
            target_shift = 20
            target_height = self.button_height

        # Irritação e pequenos impulsos
        elif state == DogState.ANGRY:

            pulse = math.sin(
                self.elapsed * 14
            )

            target_climb = 1.0
            target_angle = -0.20 + pulse * 0.04
            target_shift = 20 + pulse * 2
            target_height = self.button_height

        # Descer do botão
        elif state == DogState.DESCENDING:

            progress = 1.0 - self.smoothstep(
                self.progress
            )

            target_climb = progress
            target_angle = -0.20 * progress
            target_shift = 20 * progress
            target_height = (
                self.button_height * progress
            )

        # Suavização independente do FPS
        blend = 1.0 - math.exp(-18.0 * dt)

        self.climb_amount = self.lerp(
            self.climb_amount,
            target_climb,
            blend
        )

        self.body_angle = self.lerp(
            self.body_angle,
            target_angle,
            blend
        )

        self.body_shift = self.lerp(
            self.body_shift,
            target_shift,
            blend
        )

        self.paw_height = self.lerp(
            self.paw_height,
            target_height,
            blend
        )

    def point(self, x, y, transform=True):

        if transform:

            # Rotação em torno da parte traseira
            pivot_x = -50
            pivot_y = -40

            local_x = x - pivot_x
            local_y = y - pivot_y

            cosine = math.cos(self.body_angle)
            sine = math.sin(self.body_angle)

            rotated_x = (
                local_x * cosine
                - local_y * sine
            )

            rotated_y = (
                local_x * sine
                + local_y * cosine
            )

            x = rotated_x + pivot_x
            y = rotated_y + pivot_y

            x += self.body_shift

        return (
            round(self.x + x),
            round(self.y + y)
        )

    def curve(
        self,
        surface,
        points,
        transform=True
    ):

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
                    self.point(x, y, transform)
                )

        result.append(
            self.point(
                *points[-1],
                transform=transform
            )
        )

        pygame.draw.lines(
            surface,
            self.color,
            False,
            result,
            self.thickness
        )

    def draw_leg(
        self,
        surface,
        x,
        y,
        phase,
        bob,
        front=False,
        far=False
    ):

        swing = 0.0
        lift = 0.0

        if self.walking:

            swing = math.sin(phase) * 12

            lift = max(
                0,
                math.cos(phase)
            ) * 9

        # Posição do ombro ou quadril
        shoulder = self.point(
            x,
            y + bob
        )

        shoulder_x = shoulder[0] - self.x
        shoulder_y = shoulder[1] - self.y

        # Posição normal da pata
        foot_x = x + swing
        foot_y = -lift

        # Patas dianteiras sobre o botão
        if front:

            button_offset = (
                self.button_x - self.x
            )

            target_x = (
                button_offset + (5 if far else -9)
            )

            foot_x = self.lerp(
                foot_x,
                target_x,
                self.climb_amount
            )

            foot_y = self.lerp(
                foot_y,
                -self.paw_height,
                self.climb_amount
            )

            # Levantar a pata durante a subida
            if self.state == DogState.CLIMBING:

                foot_y -= math.sin(
                    self.progress * math.pi
                ) * 12

            # Levantar a pata durante a descida
            elif self.state == DogState.DESCENDING:

                foot_y -= math.sin(
                    self.progress * math.pi
                ) * 8

        # Patas traseiras permanecem no chão
        else:

            foot_x += self.body_shift * 0.3

        # Articulação da pata
        knee_x = self.lerp(
            shoulder_x,
            foot_x,
            0.45
        )

        knee_y = self.lerp(
            shoulder_y,
            foot_y,
            0.55
        )

        self.curve(
            surface,
            [
                (shoulder_x, shoulder_y),
                (knee_x, knee_y),
                (foot_x, foot_y),
                (foot_x + 7, foot_y)
            ],
            transform=False
        )

    def draw_tail(self, surface, bob):

        frequency = 6
        amplitude = 7

        if self.state == DogState.HAPPY:

            frequency = 18
            amplitude = 15

        elif self.state == DogState.WAITING:

            frequency = 10
            amplitude = 10

        elif self.state == DogState.ANGRY:

            frequency = 14
            amplitude = 4

        elif self.state == DogState.SLEEPING:

            frequency = 1
            amplitude = 1

        wag = math.sin(
            self.elapsed * frequency
        ) * amplitude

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
        head_offset = 0.0

        # Abaixar a cabeça para investigar
        if self.state == DogState.CURIOUS:

            head_offset = math.sin(
                self.progress * math.pi
            ) * 12

        # Olhar para cima esperando comida
        elif self.state == DogState.WAITING:

            head_offset = -6

        # Movimento da cabeça durante os latidos
        elif self.state == DogState.ANGRY:

            head_offset = math.sin(
                self.elapsed * 16
            ) * 3

        # Simulação do movimento de comer
        elif self.state == DogState.EATING:

            head_offset = 15 + math.sin(
                self.elapsed * 12
            ) * 3

        head_bob += head_offset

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
        ear_swing = 0.0

        if self.walking:

            ear_swing = math.sin(
                self.phase
            ) * 3

        elif self.state == DogState.ANGRY:

            ear_swing = math.sin(
                self.elapsed * 16
            ) * 4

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

        # Olhos e expressões
        blinking = (
            self.elapsed % 4.5 < 0.12
        )

        if self.state == DogState.SLEEPING:

            blinking = True

        if self.state == DogState.HAPPY:

            self.curve(surface, [
                (30, -89 + head_bob),
                (35, -94 + head_bob),
                (40, -89 + head_bob)
            ])

        elif blinking:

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

        # Sobrancelha de irritação
        if self.state == DogState.ANGRY:

            self.curve(surface, [
                (29, -99 + head_bob),
                (36, -96 + head_bob),
                (41, -94 + head_bob)
            ])

        # Nariz
        pygame.draw.circle(
            surface,
            self.color,
            self.point(64, -75 + head_bob),
            3
        )

        # Boca durante os latidos
        if self.state == DogState.ANGRY:

            mouth_open = (
                math.sin(self.elapsed * 16) > 0
            )

            if mouth_open:

                self.curve(surface, [
                    (46, -69 + head_bob),
                    (49, -58 + head_bob),
                    (57, -59 + head_bob),
                    (61, -69 + head_bob),
                    (46, -69 + head_bob)
                ])

                # Linhas representando o latido
                for index in range(3):

                    angle = (index - 1) * 0.45

                    start_x = (
                        76 + math.cos(angle) * 3
                    )

                    start_y = (
                        -70 + head_bob
                        + math.sin(angle) * 18
                    )

                    end_x = (
                        start_x
                        + math.cos(angle) * 9
                    )

                    end_y = (
                        start_y
                        + math.sin(angle) * 9
                    )

                    pygame.draw.line(
                        surface,
                        self.color,
                        self.point(start_x, start_y),
                        self.point(end_x, end_y),
                        2
                    )

            else:

                self.curve(surface, [
                    (46, -67 + head_bob),
                    (52, -71 + head_bob),
                    (59, -67 + head_bob)
                ])

        else:

            # Expressão normal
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

        # Pata traseira distante
        self.draw_leg(
            surface,
            -43,
            -38,
            self.phase + math.pi,
            bob,
            front=False,
            far=True
        )

        # Pata dianteira distante
        self.draw_leg(
            surface,
            4,
            -40,
            self.phase,
            bob,
            front=True,
            far=True
        )

        # Corpo
        self.draw_body(surface, bob)

        # Pata traseira próxima
        self.draw_leg(
            surface,
            -57,
            -40,
            self.phase,
            bob,
            front=False
        )

        # Pata dianteira próxima
        self.draw_leg(
            surface,
            -10,
            -37,
            self.phase + math.pi,
            bob,
            front=True
        )

        # Cabeça e expressões
        self.draw_head(surface, bob)
