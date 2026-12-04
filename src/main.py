
import pygame

from character.dog import Dog
from character.states import DogState


WIDTH = 1000
HEIGHT = 600
GROUND_Y = 450

# Identidade visual
BACKGROUND = (18, 18, 18)
GROUND_COLOR = (80, 80, 80)

# Cores do botão
BUTTON_BASE = (120, 120, 120)
BUTTON_COLOR = (196, 76, 76)
BUTTON_PRESSED = (130, 40, 40)


def main():

    pygame.init()

    screen = pygame.display.set_mode(
        (WIDTH, HEIGHT)
    )

    pygame.display.set_caption("Doodle Dog")

    clock = pygame.time.Clock()

    dog = Dog(-100, GROUND_Y)

    running = True

    try:

        while running:

            dt = clock.tick(60) / 1000.0

            # Eventos
            for event in pygame.event.get():

                if event.type == pygame.QUIT:
                    running = False

                if event.type == pygame.KEYDOWN:

                    # Encerrar aplicação
                    if event.key == pygame.K_ESCAPE:
                        running = False

                    # Reiniciar personagem
                    elif event.key == pygame.K_r:
                        dog = Dog(-100, GROUND_Y)

                    # Simular alimentação
                    elif event.key == pygame.K_f:

                        if dog.feed():
                            print("[SYSTEM] Food released")

            if not running:
                break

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

            # Estado do botão
            pressed = dog.state == DogState.PRESSING

            button_color = (
                BUTTON_PRESSED
                if pressed
                else BUTTON_COLOR
            )

            button_height = 8 if pressed else 15

            button_y = (
                GROUND_Y - 10 - button_height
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
                button_color,
                (565, button_y, 40, button_height),
                border_radius=5
            )

            # Renderização do personagem
            dog.draw(screen)

            pygame.display.flip()

    except KeyboardInterrupt:

        print("\n[SYSTEM] Application interrupted")

    finally:

        pygame.quit()

        print("[SYSTEM] Application closed")


if __name__ == "__main__":
    main()
