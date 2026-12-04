
import pygame

from character.dog import Dog


WIDTH = 1000
HEIGHT = 600
GROUND_Y = 450

# Identidade visual
BACKGROUND = (18, 18, 18)
GROUND_COLOR = (80, 80, 80)
BUTTON_BASE = (120, 120, 120)
BUTTON_COLOR = (196, 76, 76)


def main():

    pygame.init()

    screen = pygame.display.set_mode(
        (WIDTH, HEIGHT)
    )

    pygame.display.set_caption("Doodle Dog")

    clock = pygame.time.Clock()

    dog = Dog(-100, GROUND_Y)

    running = True

    while running:

        dt = clock.tick(60) / 1000.0

        # Eventos
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    running = False

                if event.key == pygame.K_r:
                    dog = Dog(-100, GROUND_Y)

        # Atualização do personagem
        dog.update(dt)

        # Fundo escuro
        screen.fill(BACKGROUND)

        # Linha do chão
        pygame.draw.line(
            screen,
            GROUND_COLOR,
            (0, GROUND_Y + 2),
            (WIDTH, GROUND_Y + 2),
            1
        )

        # Base do botão
        pygame.draw.rect(
            screen,
            BUTTON_BASE,
            (555, GROUND_Y - 10, 60, 12),
            2,
            border_radius=3
        )

        # Botão virtual
        pygame.draw.rect(
            screen,
            BUTTON_COLOR,
            (565, GROUND_Y - 25, 40, 15),
            border_radius=5
        )

        # Renderização do personagem
        dog.draw(screen)

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
