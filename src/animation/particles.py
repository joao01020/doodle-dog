
import math
import random
import pygame

from dataclasses import dataclass


@dataclass
class FoodParticle:

    x: float
    y: float

    vx: float
    vy: float

    radius: int
    color: tuple

    rotation: float
    angular_velocity: float

    age: float = 0.0
    lifetime: float = 5.0

    bounces: int = 0
    active: bool = True


class ParticleSystem:

    def __init__(self, ground_y=450):

        self.ground_y = ground_y

        # Física
        self.gravity = 650.0
        self.bounce_factor = 0.30
        self.friction = 0.65

        # Limites
        self.max_particles = 150

        # Identidade visual
        self.food_color = (174, 130, 84)

        # Partículas
        self.particles = []

        # Estatísticas
        self.total_emitted = 0
        self.total_collected = 0
        self.total_missed = 0

    @property
    def active_count(self):

        return len(self.particles)

    @property
    def is_empty(self):

        return len(self.particles) == 0

    def emit(
        self,
        x,
        y,
        direction=(0.0, 1.0),
        amount=1
    ):

        emitted = 0

        direction_x, direction_y = direction

        for _ in range(amount):

            if len(self.particles) >= self.max_particles:
                break

            speed = random.uniform(
                20.0,
                45.0
            )

            vx = (
                direction_x * speed
                + random.uniform(-12, 12)
            )

            vy = (
                direction_y * speed
                + random.uniform(-8, 8)
            )

            shade = random.randint(-18, 18)

            color = tuple(
                max(0, min(255, value + shade))
                for value in self.food_color
            )

            particle = FoodParticle(
                x=float(x) + random.uniform(-4, 4),
                y=float(y),
                vx=vx,
                vy=vy,
                radius=random.randint(2, 4),
                color=color,
                rotation=random.uniform(0, math.tau),
                angular_velocity=random.uniform(-8, 8)
            )

            self.particles.append(particle)

            emitted += 1
            self.total_emitted += 1

        return emitted

    def check_bowl_collision(
        self,
        particle,
        previous_y,
        bowl
    ):

        if bowl is None:
            return False

        if not bowl.visible:
            return False

        if particle.vy <= 0:
            return False

        opening_y = bowl.y - bowl.height

        half_width = bowl.width / 2

        left = (
            bowl.x
            - half_width
            + particle.radius
        )

        right = (
            bowl.x
            + half_width
            - particle.radius
        )

        # Verificar se cruzou a abertura
        crossed_opening = (
            previous_y + particle.radius <= opening_y
            and particle.y + particle.radius >= opening_y
        )

        inside_bowl = (
            left <= particle.x <= right
        )

        if not crossed_opening:
            return False

        if not inside_bowl:
            return False

        # Pequeno quique dentro da tigela
        if particle.bounces == 0:

            particle.y = (
                opening_y
                - particle.radius
            )

            particle.vy = (
                -abs(particle.vy)
                * self.bounce_factor
            )

            particle.vx *= 0.25

            particle.bounces += 1

            return True

        # Armazenar o grão na tigela
        added = bowl.add_food(1)

        if added:

            self.total_collected += 1

        else:

            self.total_missed += 1

        particle.active = False

        return True

    def check_ground_collision(self, particle):

        floor_y = (
            self.ground_y
            - particle.radius
        )

        if particle.y < floor_y:
            return

        particle.y = floor_y

        if abs(particle.vy) > 30:

            particle.vy = (
                -abs(particle.vy)
                * self.bounce_factor
            )

            particle.vx *= self.friction

            particle.bounces += 1

        else:

            particle.vy = 0.0
            particle.vx *= 0.5

        # Remover grãos que caíram fora
        if (
            particle.bounces >= 3
            or particle.age >= 3.0
        ):

            particle.active = False

            self.total_missed += 1

    def update_particle(
        self,
        particle,
        dt,
        bowl
    ):

        particle.age += dt

        if particle.age >= particle.lifetime:

            particle.active = False

            self.total_missed += 1

            return

        previous_y = particle.y

        # Aplicar gravidade
        particle.vy += (
            self.gravity * dt
        )

        # Atualizar posição
        particle.x += (
            particle.vx * dt
        )

        particle.y += (
            particle.vy * dt
        )

        # Rotação durante a queda
        particle.rotation += (
            particle.angular_velocity * dt
        )

        # Colisão com a tigela
        collided = self.check_bowl_collision(
            particle,
            previous_y,
            bowl
        )

        if collided:
            return

        # Colisão com o chão
        self.check_ground_collision(
            particle
        )

    def update(self, dt, bowl=None):

        if dt <= 0:
            return

        # Subdividir a física para evitar
        # atravessar objetos em FPS baixo.
        remaining = dt

        while remaining > 0:

            step = min(
                remaining,
                1.0 / 120.0
            )

            for particle in self.particles:

                if particle.active:

                    self.update_particle(
                        particle,
                        step,
                        bowl
                    )

            remaining -= step

        # Remover partículas inativas
        self.particles = [
            particle
            for particle in self.particles
            if particle.active
        ]

    def draw_particle(
        self,
        surface,
        particle
    ):

        # Formato irregular de um grão
        points = []

        for index in range(6):

            angle = (
                index * math.tau / 6
                + particle.rotation
            )

            radius = particle.radius

            if index % 2 == 0:
                radius *= 0.85

            x = (
                particle.x
                + math.cos(angle) * radius
            )

            y = (
                particle.y
                + math.sin(angle) * radius
            )

            points.append(
                (round(x), round(y))
            )

        pygame.draw.polygon(
            surface,
            particle.color,
            points
        )

    def draw(self, surface):

        for particle in self.particles:

            if particle.active:

                self.draw_particle(
                    surface,
                    particle
                )

    def clear(self):

        self.particles.clear()

    def reset(self):

        self.clear()

        self.total_emitted = 0
        self.total_collected = 0
        self.total_missed = 0
