
import math
import pygame

from .states import DogState, DogStateMachine


class Dog:

    def __init__(self, x, y):

        # Posição
        self.x = float(x)
        self.y = float(y)

        # Máquina de estados
        self.state_machine = DogStateMachine()

        # Movimento
        self.speed = 100.0
        self.food_speed = 145.0
        self.rest_speed = 65.0
        self.rest_distance = 120.0
        self.rest_target_x = None
        self.rest_amount = 0.0

        self.phase = 0.0
        self.elapsed = 0.0

        self.walking = True

        # Posição do botão
        self.target_x = 510.0
        self.button_x = 585.0

        self.button_height = 25.0
        self.pressed_height = 18.0

        # Posição da tigela
        self.bowl_x = 780.0
        self.bowl_y = y

        self.food_target_x = (
            self.bowl_x - 68
        )

        # Ponto de observação
        self.look_target = None

        # Animação corporal
        self.climb_amount = 0.0
        self.body_angle = 0.0
        self.body_shift = 0.0
        self.paw_height = 0.0

        # Animação da cabeça
        self.head_angle = 0.0
        self.head_drop = 0.0

        # Identidade visual
        self.color = (230, 230, 230)
        self.background = (18, 18, 18)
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

    @property
    def can_request_food(self):

        return self.state_machine.can_request_food

    @property
    def is_eating(self):

        return self.state == DogState.EATING

    def watch_food(self):

        return self.state_machine.watch_food()

    def look_at(self, x, y):

        self.look_target = (
            float(x),
            float(y)
        )

    def clear_look_target(self):

        self.look_target = None

    def set_bowl_position(self, x, y):

        self.bowl_x = float(x)
        self.bowl_y = float(y)

        self.food_target_x = (
            self.bowl_x - 68
        )

    def feed(self, bowl_x=None, bowl_y=None):

        if bowl_x is not None:

            self.set_bowl_position(
                bowl_x,
                self.y if bowl_y is None else bowl_y
            )

        self.clear_look_target()

        return self.state_machine.feed()

    def finish_eating(self):

        return self.state_machine.finish_eating()

    def notify_bowl_removed(self):

        return self.state_machine.notify_bowl_removed()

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

    def update_movement(self, dt):

        reached_target = False

        self.walking = self.state in (
            DogState.WALKING,
            DogState.APPROACHING_BOWL,
            DogState.WALKING_TO_REST
        )

        if self.state == DogState.WALKING:

            self.x = min(
                self.x + self.speed * dt,
                self.target_x
            )

            reached_target = (
                self.x >= self.target_x
            )

        elif self.state == DogState.APPROACHING_BOWL:

            distance = (
                self.food_target_x - self.x
            )

            movement = (
                self.food_speed * dt
            )

            if abs(distance) <= movement:

                self.x = self.food_target_x
                reached_target = True

            else:

                self.x += math.copysign(
                    movement,
                    distance
                )

        elif self.state == DogState.WALKING_TO_REST:

            if self.rest_target_x is None:
                self.rest_target_x = min(self.x + self.rest_distance, 850.0)
                self.rest_target_x = max(self.x, self.rest_target_x)

            self.x = min(self.x + self.rest_speed * dt, self.rest_target_x)
            reached_target = self.x >= self.rest_target_x

        if self.walking:

            frequency = (
                11.0
                if self.state == DogState.APPROACHING_BOWL
                else 8.0
            )

            self.phase += dt * frequency

        return reached_target

    def update_pose(self, dt):

        target_climb = 0.0
        target_angle = 0.0
        target_shift = 0.0
        target_height = 0.0

        if self.state == DogState.CLIMBING:

            p = self.smoothstep(
                self.progress
            )

            target_climb = p
            target_angle = -0.20 * p
            target_shift = 20.0 * p
            target_height = self.button_height * p

        elif self.state == DogState.PRESSING:

            target_climb = 1.0
            target_angle = -0.10
            target_shift = 24.0
            target_height = self.pressed_height

        elif self.state in (
            DogState.WAITING,
            DogState.WATCHING
        ):

            target_climb = 1.0
            target_angle = -0.20
            target_shift = 20.0
            target_height = self.button_height

        elif self.state == DogState.IMPATIENT:

            phase = self.state_machine.impatient_phase
            pulse = math.sin(phase * math.tau)

            target_climb = 1.0
            target_angle = (
                -0.10 if self.button_pressed else -0.20
            ) + pulse * 0.025

            target_shift = (
                24.0 if self.button_pressed else 20.0
            )

            target_height = (
                self.pressed_height
                if self.button_pressed
                else self.button_height
            )

        elif self.state == DogState.ANGRY:

            pulse = math.sin(
                self.elapsed * 14
            )

            target_climb = 1.0
            target_angle = -0.20 + pulse * 0.04
            target_shift = 20.0 + pulse * 2
            target_height = self.button_height

        elif self.state == DogState.DESCENDING:

            p = 1.0 - self.smoothstep(
                self.progress
            )

            target_climb = p
            target_angle = -0.20 * p
            target_shift = 20.0 * p
            target_height = self.button_height * p

        elif self.state == DogState.EATING:

            target_angle = 0.12
            target_shift = 3.0

        blend = 1.0 - math.exp(
            -18.0 * dt
        )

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

        # Durante a sequência rápida, manter as patas
        # exatamente na altura atual do botão.
        if self.state == DogState.IMPATIENT:
            self.climb_amount = 1.0
            self.paw_height = target_height
            return

        self.paw_height = self.lerp(
            self.paw_height,
            target_height,
            blend
        )

    def update_head(self, dt):

        target_angle = 0.0
        target_drop = 0.0

        if self.state == DogState.CURIOUS:

            target_angle = (
                math.sin(
                    self.progress * math.pi
                ) * 0.12
            )

        elif self.state == DogState.WAITING:

            target_angle = -0.08

        elif self.state == DogState.WATCHING:

            if self.look_target is not None:

                target_x, target_y = (
                    self.look_target
                )

                dx = target_x - (
                    self.x + 35
                )

                dy = target_y - (
                    self.y - 90
                )

                angle = math.atan2(
                    dy,
                    max(1.0, dx)
                )

                target_angle = max(
                    -0.35,
                    min(0.35, angle)
                )

        elif self.state == DogState.IMPATIENT:

            phase = self.state_machine.impatient_phase

            target_angle = (
                0.06 + math.sin(phase * math.tau) * 0.10
            )

        elif self.state == DogState.ANGRY:

            target_angle = math.sin(
                self.elapsed * 16
            ) * 0.04

        elif self.state == DogState.EATING:

            target_angle = (
                0.52
                + math.sin(
                    self.elapsed * 12
                ) * 0.025
            )

            target_drop = 6.0

        elif self.state in (DogState.LYING_DOWN, DogState.SLEEPING):

            p = self.smoothstep(self.progress) if self.state == DogState.LYING_DOWN else 1.0
            target_angle = 0.85 * p
            target_drop = 12.0 * p

        blend = 1.0 - math.exp(
            -10.0 * dt
        )

        self.head_angle = self.lerp(
            self.head_angle,
            target_angle,
            blend
        )

        self.head_drop = self.lerp(
            self.head_drop,
            target_drop,
            blend
        )

    def update(self, dt):

        self.elapsed += dt

        reached_target = (
            self.update_movement(dt)
        )

        self.state_machine.update(
            dt,
            reached_target=reached_target
        )

        self.walking = self.state in (
            DogState.WALKING,
            DogState.APPROACHING_BOWL,
            DogState.WALKING_TO_REST
        )

        self.update_pose(dt)
        self.update_head(dt)

        if self.state == DogState.LYING_DOWN:
            self.rest_amount = self.smoothstep(self.progress)
        elif self.state == DogState.SLEEPING:
            self.rest_amount = 1.0
        else:
            self.rest_amount = 0.0

    def point(
        self,
        x,
        y,
        transform=True
    ):

        if transform:

            pivot_x = -50
            pivot_y = -40

            dx = x - pivot_x
            dy = y - pivot_y

            cosine = math.cos(
                self.body_angle
            )

            sine = math.sin(
                self.body_angle
            )

            x = (
                pivot_x
                + dx * cosine
                - dy * sine
            )

            y = (
                pivot_y
                + dx * sine
                + dy * cosine
            )

            x += self.body_shift
            y += 30.0 * self.rest_amount

        return (
            round(self.x + x),
            round(self.y + y)
        )

    def head_point(self, x, y):

        # Rotação da cabeça em torno
        # da região do pescoço.
        pivot_x = 5
        pivot_y = -40

        dx = x - pivot_x
        dy = y - pivot_y

        cosine = math.cos(
            self.head_angle
        )

        sine = math.sin(
            self.head_angle
        )

        rotated_x = (
            pivot_x
            + dx * cosine
            - dy * sine
        )

        rotated_y = (
            pivot_y
            + dx * sine
            + dy * cosine
            + self.head_drop
        )

        return (
            rotated_x,
            rotated_y
        )

    def curve_points(
        self,
        points,
        transform=True
    ):

        if len(points) < 2:
            return []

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
                    self.point(
                        x,
                        y,
                        transform
                    )
                )

        result.append(
            self.point(
                *points[-1],
                transform=transform
            )
        )

        return result

    def curve(self, surface, points, transform=True):

        result = self.curve_points(points, transform)

        if len(result) >= 2:
            pygame.draw.lines(
                surface,
                self.color,
                False,
                result,
                self.thickness
            )

    def head_fill(self, surface, points):

        transformed = [
            self.head_point(x, y)
            for x, y in points
        ]

        contour = self.curve_points(transformed)

        if len(contour) >= 3:
            pygame.draw.polygon(
                surface,
                self.background,
                contour
            )

    def head_curve(self, surface, points):

        transformed = [
            self.head_point(x, y)
            for x, y in points
        ]

        self.curve(
            surface,
            transformed
        )

    def head_screen_point(self, x, y):

        return self.point(
            *self.head_point(x, y)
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

            swing = math.sin(
                phase
            ) * 12

            lift = max(
                0.0,
                math.cos(phase)
            ) * 9

        shoulder = self.point(
            x,
            y + bob
        )

        shoulder_x = (
            shoulder[0] - self.x
        )

        shoulder_y = (
            shoulder[1] - self.y
        )

        foot_x = x + swing
        foot_y = -lift

        if front:

            target_x = (
                self.button_x
                - self.x
                + (5 if far else -9)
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

            if self.state == DogState.CLIMBING:

                foot_y -= math.sin(
                    self.progress * math.pi
                ) * 12

            elif self.state == DogState.DESCENDING:

                foot_y -= math.sin(
                    self.progress * math.pi
                ) * 8

        else:

            foot_x += (
                self.body_shift * 0.3
            )

        if self.rest_amount > 0.0:
            p = self.rest_amount
            resting_x = (36 if far else 28) if front else (-24 if far else -34)
            foot_x = self.lerp(foot_x, resting_x, p)
            foot_y = self.lerp(foot_y, -2.0, p)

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

        if self.rest_amount > 0.0:
            knee_x = self.lerp(knee_x, shoulder_x - (5 if front else 12), self.rest_amount)
            knee_y = self.lerp(knee_y, -5.0, self.rest_amount)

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

        frequency = 6.0
        amplitude = 7.0

        if self.state == DogState.HAPPY:

            frequency = 18.0
            amplitude = 15.0

        elif self.state == DogState.WALKING_TO_REST:

            frequency = 9.0
            amplitude = 8.0

        elif self.state == DogState.WAITING:

            frequency = 10.0
            amplitude = 10.0

        elif self.state == DogState.WATCHING:

            frequency = 16.0
            amplitude = 13.0

        elif self.state == DogState.APPROACHING_BOWL:

            frequency = 17.0
            amplitude = 12.0

        elif self.state == DogState.EATING:

            frequency = 14.0
            amplitude = 10.0

        elif self.state == DogState.IMPATIENT:

            frequency = 24.0
            amplitude = 5.0

        elif self.state == DogState.ANGRY:

            frequency = 14.0
            amplitude = 4.0

        elif self.state == DogState.SLEEPING:

            frequency = 1.0
            amplitude = 1.0

        wag = math.sin(
            self.elapsed * frequency
        ) * amplitude

        p = self.rest_amount
        self.curve(surface, [
            (-63, -59 + bob),
            (-77, self.lerp(-68 + bob, -49, p)),
            (-87, self.lerp(-84 + wag, -35, p)),
            (self.lerp(-89, -72, p), self.lerp(-96 + wag, -32, p))
        ])

    def draw_body(self, surface, bob):

        self.curve(surface, [
            (-63, -59 + bob),
            (-45, -69 + bob),
            (-20, -68 + bob),
            (5, -59 + bob)
        ])

        self.curve(surface, [
            (-63, -59 + bob),
            (-65, -47 + bob),
            (-48, -36 + bob),
            (-20, -34 + bob),
            (5, -40 + bob)
        ])

    def draw_head(self, surface, bob):

        head_bob = bob * 0.7

        if self.state == DogState.CURIOUS:

            head_bob += math.sin(
                self.progress * math.pi
            ) * 12

        elif self.state == DogState.WAITING:

            head_bob -= 6

        elif self.state == DogState.IMPATIENT:

            head_bob += math.sin(
                self.state_machine.impatient_phase * math.tau
            ) * 3

        elif self.state == DogState.ANGRY:

            head_bob += math.sin(
                self.elapsed * 16
            ) * 3

        elif self.state == DogState.EATING:

            head_bob += math.sin(
                self.elapsed * 12
            ) * 2

        # Contorno da cabeça
        head_outline = [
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
        ]

        # Movimento da orelha
        ear_swing = 0.0

        if self.walking:

            ear_swing = math.sin(
                self.phase
            ) * 3

        elif self.state == DogState.IMPATIENT:

            ear_swing = math.sin(
                self.state_machine.impatient_phase * math.tau
            ) * 5

        elif self.state == DogState.ANGRY:

            ear_swing = math.sin(
                self.elapsed * 16
            ) * 4

        elif self.state == DogState.EATING:

            ear_swing = math.sin(
                self.elapsed * 12
            ) * 2

        # Orelha
        ear_outline = [
            (12, -104 + head_bob),
            (-2, -107 + head_bob),
            (-10, -94 + head_bob),
            (-7 + ear_swing, -78 + head_bob),
            (3 + ear_swing, -73 + head_bob),
            (12, -86 + head_bob),
            (12, -104 + head_bob)
        ]

        # Preencher antes de desenhar os contornos.
        # A mesma curva define a máscara e o traço.
        self.head_fill(surface, head_outline)
        self.head_fill(surface, ear_outline)

        self.head_curve(surface, head_outline)
        self.head_curve(surface, ear_outline)

        # Olhos
        blink = (
            self.elapsed % 4.5 < 0.12
            or self.state == DogState.SLEEPING
        )

        if self.state == DogState.HAPPY:

            self.head_curve(surface, [
                (30, -89 + head_bob),
                (35, -94 + head_bob),
                (40, -89 + head_bob)
            ])

        elif blink:

            pygame.draw.line(
                surface,
                self.color,
                self.head_screen_point(
                    32,
                    -90 + head_bob
                ),
                self.head_screen_point(
                    38,
                    -90 + head_bob
                ),
                2
            )

        else:

            pygame.draw.circle(
                surface,
                self.color,
                self.head_screen_point(
                    35,
                    -90 + head_bob
                ),
                2
            )

        # Sobrancelha de irritação
        if self.state in (
            DogState.ANGRY,
            DogState.IMPATIENT
        ):

            self.head_curve(surface, [
                (29, -99 + head_bob),
                (36, -96 + head_bob),
                (41, -94 + head_bob)
            ])

        # Nariz
        pygame.draw.circle(
            surface,
            self.color,
            self.head_screen_point(
                64,
                -75 + head_bob
            ),
            3
        )

        self.draw_mouth(
            surface,
            head_bob
        )

    BARK_INTERVAL = 0.75
    BARK_DURATION = 0.45

    @property
    def is_barking(self):

        if self.state != DogState.ANGRY:
            return False

        phase = (
            self.state_machine.elapsed
            % self.BARK_INTERVAL
        )

        return phase < self.BARK_DURATION

    def draw_mouth(self, surface, head_bob):

        if self.state == DogState.ANGRY:

            mouth_open = self.is_barking

            if mouth_open:

                self.head_curve(surface, [
                    (46, -69 + head_bob),
                    (49, -58 + head_bob),
                    (57, -59 + head_bob),
                    (61, -69 + head_bob),
                    (46, -69 + head_bob)
                ])

                self.draw_bark(
                    surface,
                    head_bob
                )

            else:

                self.head_curve(surface, [
                    (46, -67 + head_bob),
                    (52, -71 + head_bob),
                    (59, -67 + head_bob)
                ])

        elif self.state == DogState.IMPATIENT:

            # Expressão tensa durante os acionamentos.
            # Os latidos ficam para a pausa ANGRY.
            self.head_curve(surface, [
                (46, -67 + head_bob),
                (52, -71 + head_bob),
                (59, -67 + head_bob)
            ])

        elif self.state == DogState.EATING:

            chew = (
                math.sin(
                    self.elapsed * 15
                ) + 1.0
            ) * 2.0

            self.head_curve(surface, [
                (46, -69 + head_bob),
                (52, -65 + head_bob + chew),
                (59, -69 + head_bob)
            ])

        else:

            self.head_curve(surface, [
                (46, -69 + head_bob),
                (52, -65 + head_bob),
                (59, -69 + head_bob)
            ])

    def draw_bark(self, surface, head_bob):

        for index in range(3):

            angle = (
                index - 1
            ) * 0.45

            start_x = (
                76
                + math.cos(angle) * 3
            )

            start_y = (
                -70
                + head_bob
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
                self.head_screen_point(
                    start_x,
                    start_y
                ),
                self.head_screen_point(
                    end_x,
                    end_y
                ),
                2
            )

    def draw_sleep_symbols(self, surface):

        if self.state != DogState.SLEEPING:
            return

        for index in range(3):
            p = (self.state_machine.elapsed / 2.8 + index / 3.0) % 1.0
            size = 5.0 + 7.0 * p
            x = self.x + 45 + 25 * p
            y = self.y - 60 - 55 * p
            alpha = math.sin(math.pi * p)
            color = tuple(round(self.lerp(bg, fg, alpha)) for bg, fg in zip(self.background, self.color))
            pygame.draw.lines(surface, color, False, [
                (round(x), round(y)),
                (round(x + size), round(y)),
                (round(x), round(y + size)),
                (round(x + size), round(y + size))
            ], 2)

    def draw(self, surface):

        if self.walking:

            bob = math.sin(
                self.phase * 2
            ) * 2

        else:

            bob = math.sin(
                self.elapsed * 2.5
            ) * 1.2

        if self.state == DogState.SLEEPING:
            bob = math.sin(self.state_machine.elapsed * 2.0) * 1.3

        # Rabo
        self.draw_tail(
            surface,
            bob
        )

        # Patas traseiras da perspectiva
        self.draw_leg(
            surface,
            -43,
            -38,
            self.phase + math.pi,
            bob,
            front=False,
            far=True
        )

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
        self.draw_body(
            surface,
            bob
        )

        # Patas dianteiras da perspectiva
        self.draw_leg(
            surface,
            -57,
            -40,
            self.phase,
            bob,
            front=False
        )

        self.draw_leg(
            surface,
            -10,
            -37,
            self.phase + math.pi,
            bob,
            front=True
        )

        # Cabeça
        self.draw_head(
            surface,
            bob
        )

        self.draw_sleep_symbols(surface)
