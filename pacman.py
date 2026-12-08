
import tkinter as tk
import random

TILE_SIZE = 26
GRID_SIZE = 21

WINDOW_WIDTH = TILE_SIZE * GRID_SIZE
WINDOW_HEIGHT = TILE_SIZE * GRID_SIZE

PACMAN_SPEED = 120
GHOST_SPEED = 300

class PacManGame:

    def __init__(self, root):

        self.root = root
        self.root.title("Pac-Man Game")
        self.root.resizable(False, False)

        self.score = 0
        self.score_label = tk.Label(
            root,
            text="Score: 0",
            font=("Arial", 16, "bold"),
            bg="black",
            fg="white"
        )
        self.score_label.pack(fill="x")

        self.canvas = tk.Canvas(
            root,
            width=WINDOW_WIDTH,
            height=WINDOW_HEIGHT,
            bg="black",
            highlightthickness=0
        )
        self.canvas.pack()

        self.pacman_pos = [1, 1]
        self.direction = (0, 0)

        self.ghost_positions = [
            [19, 1],
            [19, 19],
            [1, 19]
        ]

        self.ghost_colors = [
            "red",
            "pink",
            "cyan"
        ]

        self.game_over = False

        self.create_maze()
        self.create_food()
        self.create_pacman()
        self.create_ghosts()

        self.root.bind(
            "<KeyPress-Up>",
            lambda event: self.set_direction(0, -1)
        )
        self.root.bind(
            "<KeyPress-Down>",
            lambda event: self.set_direction(0, 1)
        )
        self.root.bind(
            "<KeyPress-Left>",
            lambda event: self.set_direction(-1, 0)
        )
        self.root.bind(
            "<KeyPress-Right>",
            lambda event: self.set_direction(1, 0)
        )

        self.move_pacman()
        self.move_ghosts()

    def create_maze(self):

        self.walls = set()

        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):

                if (
                    row == 0
                    or col == 0
                    or row == GRID_SIZE - 1
                    or col == GRID_SIZE - 1
                ):
                    self.walls.add((col, row))

        for row in [4, 8, 12, 16]:

            for col in range(2, 19):

                if col not in [5, 10, 15]:
                    self.walls.add((col, row))

        for col in [4, 8, 12, 16]:

            for row in range(2, 19):

                if row not in [5, 10, 15]:
                    self.walls.add((col, row))

        for col, row in self.walls:

            x = col * TILE_SIZE
            y = row * TILE_SIZE

            self.canvas.create_rectangle(
                x,
                y,
                x + TILE_SIZE,
                y + TILE_SIZE,
                fill="blue",
                outline="darkblue"
            )

    def create_food(self):

        self.food = {}

        for row in range(1, GRID_SIZE - 1):
            for col in range(1, GRID_SIZE - 1):

                if (col, row) not in self.walls:

                    if [col, row] == self.pacman_pos:
                        continue

                    if [col, row] in self.ghost_positions:
                        continue

                    x = col * TILE_SIZE
                    y = row * TILE_SIZE

                    food_id = self.canvas.create_oval(
                        x + 10,
                        y + 10,
                        x + 16,
                        y + 16,
                        fill="white",
                        outline="white"
                    )

                    self.food[(col, row)] = food_id

    def create_pacman(self):

        x, y = self.pacman_pos

        self.pacman = self.canvas.create_oval(
            x * TILE_SIZE + 3,
            y * TILE_SIZE + 3,
            (x + 1) * TILE_SIZE - 3,
            (y + 1) * TILE_SIZE - 3,
            fill="yellow",
            outline="yellow"
        )

    def set_direction(self, dx, dy):

        if not self.game_over:
            self.direction = (dx, dy)

    def move_pacman(self):

        if self.game_over:
            return

        dx, dy = self.direction

        new_x = self.pacman_pos[0] + dx
        new_y = self.pacman_pos[1] + dy

        if (new_x, new_y) not in self.walls:

            self.pacman_pos = [new_x, new_y]

            self.canvas.move(
                self.pacman,
                dx * TILE_SIZE,
                dy * TILE_SIZE
            )

            self.check_food()
            self.check_ghost_collision()

        self.root.after(
            PACMAN_SPEED,
            self.move_pacman
        )

    def create_ghosts(self):

        self.ghosts = []

        for i, position in enumerate(self.ghost_positions):

            x, y = position

            ghost = self.canvas.create_rectangle(
                x * TILE_SIZE + 3,
                y * TILE_SIZE + 3,
                (x + 1) * TILE_SIZE - 3,
                (y + 1) * TILE_SIZE - 3,
                fill=self.ghost_colors[i],
                outline="white"
            )

            self.ghosts.append(ghost)

    def move_ghosts(self):

        if self.game_over:
            return

        directions = [
            (0, -1),
            (0, 1),
            (-1, 0),
            (1, 0)
        ]

        for i, position in enumerate(self.ghost_positions):

            possible_moves = []

            for dx, dy in directions:

                new_x = position[0] + dx
                new_y = position[1] + dy

                if (new_x, new_y) not in self.walls:
                    possible_moves.append((dx, dy))

            if possible_moves:

                dx, dy = random.choice(possible_moves)

                self.ghost_positions[i] = [
                    position[0] + dx,
                    position[1] + dy
                ]

                self.canvas.move(
                    self.ghosts[i],
                    dx * TILE_SIZE,
                    dy * TILE_SIZE
                )

        self.check_ghost_collision()

        self.root.after(
            GHOST_SPEED,
            self.move_ghosts
        )

    def check_food(self):

        position = tuple(self.pacman_pos)

        if position in self.food:

            self.canvas.delete(self.food[position])
            del self.food[position]

            self.score += 10

            self.score_label.config(
                text="Score: " + str(self.score)
            )

            if len(self.food) == 0:
                self.end_game("You Win!")

    def check_ghost_collision(self):

        for position in self.ghost_positions:

            if position == self.pacman_pos:

                self.end_game("Game Over!")
                return

    def end_game(self, message):

        if self.game_over:
            return

        self.game_over = True

        self.canvas.create_text(
            WINDOW_WIDTH // 2,
            WINDOW_HEIGHT // 2,
            text=message,
            fill="yellow",
            font=("Arial", 30, "bold")
        )


if __name__ == "__main__":

    root = tk.Tk()

    game = PacManGame(root)

    root.mainloop()
