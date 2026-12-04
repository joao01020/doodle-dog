
import pygame


class Button:

    def __init__(self, x=585, y=450):

        # Posição
        self.x = float(x)
        self.y = float(y)

        # Dimensões da base
        self.base_width = 60
        self.base_height = 12

        # Dimensões do botão
        self.width = 40
        self.normal_height = 15
        self.pressed_height = 8

        # Identidade visual
        self.base_color = (120, 120, 120)
        self.normal_color = (196, 76, 76)
        self.pressed_color = (130, 40, 40)

        # Estado
        self.pressed = False
        self.previous_pressed = False

        # Eventos
        self.just_pressed = False
        self.just_released = False

        # Contador
        self.press_count = 0

    @property
    def position(self):

        return self.x, self.y

    @property
    def is_pressed(self):

        return self.pressed

    @property
    def height(self):

        return (
            self.pressed_height
            if self.pressed
            else self.normal_height
        )

    @property
    def top_y(self):

        return (
            self.y
            - 10
            - self.height
        )

    @property
    def contact_position(self):

        return self.x, self.top_y

    def update(self, pressed):

        self.previous_pressed = self.pressed
        self.pressed = bool(pressed)

        # Detectar início da pressão
        self.just_pressed = (
            self.pressed
            and not self.previous_pressed
        )

        # Detectar quando foi solto
        self.just_released = (
            not self.pressed
            and self.previous_pressed
        )

        if self.just_pressed:

            self.press_count += 1

            print(
                f"[BUTTON] Pressed "
                f"({self.press_count})"
            )

        elif self.just_released:

            print("[BUTTON] Released")

    def press(self):

        self.update(True)

    def release(self):

        self.update(False)

    def reset(self):

        self.pressed = False
        self.previous_pressed = False

        self.just_pressed = False
        self.just_released = False

        self.press_count = 0

    def draw_base(self, surface):

        rect = pygame.Rect(
            round(self.x - self.base_width / 2),
            round(self.y - 10),
            self.base_width,
            self.base_height
        )

        pygame.draw.rect(
            surface,
            self.base_color,
            rect,
            2,
            border_radius=3
        )

    def draw_top(self, surface):

        color = (
            self.pressed_color
            if self.pressed
            else self.normal_color
        )

        rect = pygame.Rect(
            round(self.x - self.width / 2),
            round(self.top_y),
            self.width,
            self.height
        )

        pygame.draw.rect(
            surface,
            color,
            rect,
            border_radius=5
        )

    def draw(self, surface):

        self.draw_base(surface)
        self.draw_top(surface)
