
from enum import Enum, auto

from character.cursor import Cursor
from environment.bowl import Bowl
from environment.food_bag import FoodBag, FoodBagState

from .particles import ParticleSystem


class FeedingState(Enum):

    IDLE = auto()

    BRINGING_BOWL = auto()
    BOWL_SETTLING = auto()

    FETCHING_FOOD = auto()
    BRINGING_FOOD = auto()

    TILTING_BAG = auto()
    POURING_FOOD = auto()
    WAITING_PARTICLES = auto()

    RETURNING_BAG = auto()
    REMOVING_BAG = auto()

    FOOD_READY = auto()
    EATING = auto()
    MEAL_FINISHED = auto()
    FETCHING_BOWL = auto()
    REMOVING_BOWL = auto()
    FINISHED = auto()


class FeedingScene:

    def __init__(
        self,
        screen_width=1000,
        ground_y=450
    ):

        self.screen_width = screen_width
        self.ground_y = ground_y

        # Personagens e objetos
        self.cursor = Cursor()

        self.bowl = Bowl(
            screen_width + 100,
            ground_y
        )

        self.food_bag = FoodBag()

        self.particles = ParticleSystem(
            ground_y
        )

        # Estado da cena
        self.state = FeedingState.IDLE
        self.previous_state = None

        self.elapsed = 0.0
        self.state_elapsed = 0.0

        # Posição final da tigela
        self.bowl_target_x = 780

        # Posição do pacote
        self.bag_target_x = (
            self.bowl_target_x - 30
        )

        self.bag_target_y = (
            ground_y - 180
        )

        # Emissão de ração
        self.emit_interval = 0.065
        self.emit_elapsed = 0.0

        # Controle da alimentação
        self.food_ready = False
        self.food_requested = False

    @property
    def active(self):

        return self.state not in (
            FeedingState.IDLE,
            FeedingState.FINISHED
        )

    @property
    def is_food_ready(self):

        return (
            self.state == FeedingState.FOOD_READY
            and self.food_ready
        )

    @property
    def bowl_position(self):

        return self.bowl.position

    @property
    def eating_finished(self):

        return self.state in (
            FeedingState.MEAL_FINISHED,
            FeedingState.FETCHING_BOWL,
            FeedingState.REMOVING_BOWL,
            FeedingState.FINISHED
        )

    @property
    def bowl_removed(self):

        return self.state == FeedingState.FINISHED

    def change(self, new_state):

        if self.state == new_state:
            return

        self.previous_state = self.state
        self.state = new_state

        self.state_elapsed = 0.0

        print(
            f"[FEEDING] {self.previous_state.name}"
            f" -> {self.state.name}"
        )

        self.on_enter(new_state)

    def start(self):

        if self.state != FeedingState.IDLE:
            return False

        self.food_requested = True

        self.change(
            FeedingState.BRINGING_BOWL
        )

        return True

    def on_enter(self, state):

        # Cursor empurrando a tigela
        if state == FeedingState.BRINGING_BOWL:

            start_x = (
                self.screen_width + 100
            )

            self.bowl.set_position(
                start_x,
                self.ground_y
            )

            self.bowl.show()

            self.cursor.set_position(
                self.bowl.right_edge,
                self.ground_y - 20
            )

            self.cursor.show()

            self.cursor.push_to(
                self.bowl_target_x
                + self.bowl.width / 2,
                self.ground_y - 20,
                duration=1.8
            )

        # Tigela chega ao destino
        elif state == FeedingState.BOWL_SETTLING:

            self.bowl.wobble()

            self.cursor.idle()

        # Cursor sai para buscar a ração
        elif state == FeedingState.FETCHING_FOOD:

            self.cursor.exit(
                self.screen_width,
                duration=0.8
            )

        # Cursor retorna com o pacote
        elif state == FeedingState.BRINGING_FOOD:

            self.cursor.set_position(
                self.screen_width + 100,
                self.bag_target_y
                - self.food_bag.cursor_offset_y
            )

            self.food_bag.refill()
            self.food_bag.carry()

            self.food_bag.follow_cursor(
                self.cursor
            )

            self.cursor.carry_to(
                self.bag_target_x
                - self.food_bag.cursor_offset_x,

                self.bag_target_y
                - self.food_bag.cursor_offset_y,

                duration=1.5
            )

        # Inclinar o pacote
        elif state == FeedingState.TILTING_BAG:

            self.cursor.pour()

            self.food_bag.start_pouring(
                angle=155,
                duration=0.8
            )

        # Despejar a ração
        elif state == FeedingState.POURING_FOOD:

            self.emit_elapsed = 0.0

        # Esperar os últimos grãos caírem
        elif state == FeedingState.WAITING_PARTICLES:

            pass

        # Retornar o pacote à posição normal
        elif state == FeedingState.RETURNING_BAG:

            self.food_bag.stop_pouring(
                duration=0.7
            )

        # Cursor leva o pacote embora
        elif state == FeedingState.REMOVING_BAG:

            self.food_bag.carry()

            self.cursor.carry_to(
                self.screen_width + 120,
                self.cursor.y,
                duration=1.2
            )

        # Comida disponível para o cachorro
        elif state == FeedingState.FOOD_READY:

            self.cursor.hide()
            self.food_bag.hide()

            self.food_ready = (
                not self.bowl.is_empty
            )

            print(
                f"[FEEDING] Food ready: "
                f"{self.bowl.food_count} grains"
            )

        # Cachorro começa a comer
        elif state == FeedingState.EATING:

            self.food_ready = False

            self.bowl.start_eating()

        # Último grão consumido
        elif state == FeedingState.MEAL_FINISHED:

            self.bowl.stop_eating()
            self.food_ready = False

            print("[FEEDING] Meal finished")

        # Cursor retorna para buscar a tigela vazia
        elif state == FeedingState.FETCHING_BOWL:

            self.cursor.enter(
                self.bowl.right_edge,
                self.ground_y - 20,
                screen_width=self.screen_width,
                duration=1.0
            )

        # Cursor arrasta a tigela para fora da tela
        elif state == FeedingState.REMOVING_BOWL:

            self.cursor.click()

            self.cursor.carry_to(
                self.screen_width + self.bowl.width + 100,
                self.ground_y - 20,
                duration=1.5
            )

        # Alimentação e recolhimento concluídos
        elif state == FeedingState.FINISHED:

            self.cursor.hide()
            self.bowl.hide()


            self.bowl.stop_eating()

            self.food_ready = False
            self.food_requested = False

            print("[FEEDING] Scene finished")

    def start_eating(self):

        if not self.is_food_ready:
            return False

        self.change(
            FeedingState.EATING
        )

        return True

    def update_emission(self, dt):

        if not self.food_bag.is_pouring:
            return

        self.emit_elapsed += dt

        while (
            self.emit_elapsed >= self.emit_interval
            and not self.food_bag.is_empty
        ):

            self.emit_elapsed -= (
                self.emit_interval
            )

            if (
                self.particles.active_count
                >= self.particles.max_particles
            ):
                break

            released = (
                self.food_bag.release_food(1)
            )

            if not released:
                break

            x, y = (
                self.food_bag.opening_position
            )

            direction = (
                self.food_bag.pouring_direction
            )

            self.particles.emit(
                x,
                y,
                direction,
                amount=released
            )

    def update_objects(self, dt):

        # Atualizar o cursor primeiro
        self.cursor.update(dt)

        # Tigela acompanha o cursor na entrada e na saída
        if self.state in (
            FeedingState.BRINGING_BOWL,
            FeedingState.REMOVING_BOWL
        ):

            self.bowl.follow_cursor(
                self.cursor
            )

        # Pacote acompanha o cursor
        if self.state in (
            FeedingState.BRINGING_FOOD,
            FeedingState.TILTING_BAG,
            FeedingState.POURING_FOOD,
            FeedingState.WAITING_PARTICLES,
            FeedingState.RETURNING_BAG,
            FeedingState.REMOVING_BAG
        ):

            self.food_bag.follow_cursor(
                self.cursor
            )

        self.bowl.update(dt)

        self.food_bag.update(dt)

        self.particles.update(
            dt,
            self.bowl
        )

    def update(self, dt):

        self.elapsed += dt
        self.state_elapsed += dt

        self.update_objects(dt)

        # Cursor trazendo a tigela
        if self.state == FeedingState.BRINGING_BOWL:

            if self.cursor.arrived:

                self.bowl.set_position(
                    self.bowl_target_x
                )

                self.change(
                    FeedingState.BOWL_SETTLING
                )

        # Esperar a tigela parar de balançar
        elif self.state == FeedingState.BOWL_SETTLING:

            if self.state_elapsed >= 0.8:

                self.change(
                    FeedingState.FETCHING_FOOD
                )

        # Cursor saiu da tela
        elif self.state == FeedingState.FETCHING_FOOD:

            if self.cursor.arrived:

                self.cursor.hide()

                self.change(
                    FeedingState.BRINGING_FOOD
                )

        # Cursor chegou carregando o pacote
        elif self.state == FeedingState.BRINGING_FOOD:

            if self.cursor.arrived:

                self.change(
                    FeedingState.TILTING_BAG
                )

        # Pacote terminou de inclinar
        elif self.state == FeedingState.TILTING_BAG:

            if self.food_bag.is_pouring:

                self.change(
                    FeedingState.POURING_FOOD
                )

        # Emitir partículas de ração
        elif self.state == FeedingState.POURING_FOOD:

            self.update_emission(dt)

            if self.food_bag.is_empty:

                self.change(
                    FeedingState.WAITING_PARTICLES
                )

        # Esperar a física terminar
        elif self.state == FeedingState.WAITING_PARTICLES:

            if self.particles.is_empty:

                self.change(
                    FeedingState.RETURNING_BAG
                )

        # Pacote retornou à posição vertical
        elif self.state == FeedingState.RETURNING_BAG:

            if self.food_bag.state == FoodBagState.IDLE:

                self.change(
                    FeedingState.REMOVING_BAG
                )

        # Cursor saiu levando o pacote
        elif self.state == FeedingState.REMOVING_BAG:

            if self.cursor.arrived:

                self.change(
                    FeedingState.FOOD_READY
                )

        # Esperar o cachorro chegar à tigela
        elif self.state == FeedingState.FOOD_READY:

            pass

        # Consumir a ração
        elif self.state == FeedingState.EATING:

            if self.bowl.is_empty:

                self.change(
                    FeedingState.MEAL_FINISHED
                )

        # Pequena pausa para o cachorro levantar a cabeça
        elif self.state == FeedingState.MEAL_FINISHED:

            if self.state_elapsed >= 0.8:

                self.change(
                    FeedingState.FETCHING_BOWL
                )

        elif self.state == FeedingState.FETCHING_BOWL:

            if self.cursor.arrived:

                self.change(
                    FeedingState.REMOVING_BOWL
                )

        elif self.state == FeedingState.REMOVING_BOWL:

            if self.cursor.arrived:

                self.change(
                    FeedingState.FINISHED
                )

    def draw(self, surface):

        # Ordem das camadas
        self.bowl.draw(surface)

        self.particles.draw(surface)

        self.food_bag.draw(surface)

        self.cursor.draw(surface)

    def reset(self):

        self.cursor.hide()

        self.bowl.clear()
        self.bowl.hide()

        self.bowl.set_position(
            self.screen_width + 100,
            self.ground_y
        )

        self.food_bag.reset()

        self.particles.reset()

        self.state = FeedingState.IDLE
        self.previous_state = None

        self.elapsed = 0.0
        self.state_elapsed = 0.0
        self.emit_elapsed = 0.0

        self.food_ready = False
        self.food_requested = False

        print("[FEEDING] Scene reset")
