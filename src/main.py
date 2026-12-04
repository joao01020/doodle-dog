
import pygame

from audio.sound_manager import SoundManager

from communication.serial_manager import SerialManager

from character.dog import Dog
from character.states import DogState

from environment.button import Button

from animation.feeding_scene import (
    FeedingScene,
    FeedingState
)


# Dimensões da janela
WIDTH = 1000
HEIGHT = 600

# Configuração do ambiente
GROUND_Y = 450
FPS = 60

# Identidade visual
BACKGROUND = (18, 18, 18)
GROUND_COLOR = (80, 80, 80)


def draw_ground(screen):

    pygame.draw.line(
        screen,
        GROUND_COLOR,
        (0, GROUND_Y + 2),
        (WIDTH, GROUND_Y + 2),
        1
    )


def request_food(dog, feeding_scene):

    # Só permite alimentar o cachorro
    # quando ele estiver sobre o botão.
    if not dog.can_request_food:

        return False

    if feeding_scene.state != FeedingState.IDLE:

        return False

    if not feeding_scene.start():

        return False

    dog.watch_food()

    print("[SYSTEM] Feeding requested")

    return True


def update_dog_observation(
    dog,
    feeding_scene
):

    if dog.state != DogState.WATCHING:

        return

    # Priorizar o pacote quando
    # estiver visível.
    if feeding_scene.food_bag.visible:

        x, y = (
            feeding_scene.food_bag.position
        )

        dog.look_at(x, y)

    # Caso contrário, observar o cursor.
    elif feeding_scene.cursor.visible:

        x, y = (
            feeding_scene.cursor.position
        )

        dog.look_at(x, y)

    # Observar a tigela.
    elif feeding_scene.bowl.visible:

        x, y = (
            feeding_scene.bowl.opening_position
        )

        dog.look_at(x, y)

    else:

        dog.clear_look_target()


def synchronize_feeding(
    dog,
    feeding_scene
):

    # A ração está pronta.
    # O cachorro pode descer do botão.
    if (
        feeding_scene.is_food_ready
        and dog.state == DogState.WATCHING
    ):

        bowl_x, bowl_y = (
            feeding_scene.bowl_position
        )

        dog.feed(
            bowl_x,
            bowl_y
        )

        print("[SYSTEM] Food is ready")

    # O cachorro chegou à tigela.
    if (
        dog.state == DogState.EATING
        and feeding_scene.is_food_ready
    ):

        if feeding_scene.start_eating():

            print("[SYSTEM] Dog started eating")

    # Todos os grãos foram consumidos.
    # O cachorro levanta a cabeça e fica feliz.
    if (
        feeding_scene.eating_finished
        and dog.state == DogState.EATING
    ):

        if dog.finish_eating():

            print("[SYSTEM] Dog finished eating")

    # O cursor terminou de recolher a tigela.
    # Liberar o cachorro para caminhar
    # até o local de descanso.
    if (
        feeding_scene.bowl_removed
        and dog.state == DogState.HAPPY
    ):

        if dog.notify_bowl_removed():

            print(
                "[SYSTEM] Bowl removed"
            )

            print(
                "[SYSTEM] Resting path cleared"
            )


def draw_scene(
    screen,
    dog,
    feeding_scene,
    button
):

    # Camada 1: Fundo
    screen.fill(BACKGROUND)

    # Camada 2: Chão
    draw_ground(screen)

    # Camada 3: Botão virtual
    button.draw(screen)

    # Camada 4: Parte traseira da tigela
    # e ração armazenada.
    feeding_scene.bowl.draw_back(screen)

    # Camada 5: Partículas de ração
    feeding_scene.particles.draw(screen)

    # Camada 6: Cachorro
    # Inclui as animações de caminhada,
    # alimentação, descanso e sono.
    dog.draw(screen)

    # Camada 7: Parte dianteira da tigela
    # Oculta parcialmente o focinho
    # durante a alimentação.
    feeding_scene.bowl.draw_front(screen)

    # Camada 8: Pacote de ração
    feeding_scene.food_bag.draw(screen)

    # Camada 9: Cursor virtual
    feeding_scene.cursor.draw(screen)

    # Atualizar tela
    pygame.display.flip()


def main():

    pygame.init()

    sound_manager = SoundManager()

    screen = pygame.display.set_mode(
        (WIDTH, HEIGHT)
    )

    pygame.display.set_caption(
        "Doodle Dog"
    )

    clock = pygame.time.Clock()

    # Ocultar o cursor real.
    pygame.mouse.set_visible(False)

    # Criar personagem
    dog = Dog(
        -100,
        GROUND_Y
    )

    # Criar botão virtual
    button = Button(
        x=585,
        y=GROUND_Y
    )

    # Criar controlador de alimentação
    feeding_scene = FeedingScene(
        screen_width=WIDTH,
        ground_y=GROUND_Y
    )

    serial_manager = SerialManager(
        port="/dev/ttyACM0",
        baudrate=115200
    )

    running = True

    print("[SYSTEM] Doodle Dog started")
    print("[SYSTEM] F: Request food")
    print("[SYSTEM] R: Restart")
    print("[SYSTEM] ESC: Exit")

    try:

        while running:

            dt = min(
                clock.tick(FPS) / 1000.0,
                0.05
            )

            # Processar eventos
            for event in pygame.event.get():

                if event.type == pygame.QUIT:

                    running = False

                elif event.type == pygame.KEYDOWN:

                    if event.key == pygame.K_ESCAPE:

                        running = False

                    elif event.key == pygame.K_r:

                        # Reiniciar cachorro,
                        # incluindo o estado de sono.
                        dog = Dog(
                            -100,
                            GROUND_Y
                        )

                        # Reiniciar botão
                        button.reset()
                        sound_manager.reset()
                        serial_manager.set_led(False)

                        # Reiniciar alimentação
                        feeding_scene.reset()

                        print("[SYSTEM] Restarted")

                    elif event.key == pygame.K_f:

                        request_food(
                            dog,
                            feeding_scene
                        )

            if not running:
                break

            # Atualizar a cena de alimentação,
            # incluindo o recolhimento da tigela.
            for message in serial_manager.update():
                if message == "FEED":
                    print("[HARDWARE] Physical button pressed")
                    request_food(dog, feeding_scene)

            feeding_scene.update(dt)

            # Cachorro observa os objetos
            update_dog_observation(
                dog,
                feeding_scene
            )

            # Sincronizar estados antes
            # de atualizar o personagem.
            synchronize_feeding(
                dog,
                feeding_scene
            )

            # Atualizar personagem.
            # A máquina de estados controla
            # caminhada, descanso e sono.
            dog.update(dt)

            # Sincronizar novamente após
            # possíveis mudanças de estado.
            synchronize_feeding(
                dog,
                feeding_scene
            )

            # Atualizar estado do botão
            button.update(
                dog.button_pressed
            )

            serial_manager.set_led(button.is_pressed)

            sound_manager.update(
                dt,
                dog,
                feeding_scene,
                button
            )

            # Renderizar todos os objetos
            draw_scene(
                screen,
                dog,
                feeding_scene,
                button
            )

    except KeyboardInterrupt:

        print(
            "\n[SYSTEM] Application interrupted"
        )

    finally:

        sound_manager.close()
        serial_manager.close()

        # Restaurar cursor real
        pygame.mouse.set_visible(True)

        pygame.quit()

        print(
            "[SYSTEM] Application closed"
        )


if __name__ == "__main__":

    main()
