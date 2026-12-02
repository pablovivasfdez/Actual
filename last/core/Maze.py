from __future__ import annotations
from pathlib import Path

from mazegen import MazeGenerator
from mazegen.model import Maze as MazeModel, MazeError  # MazeError por si lo capturas fuera
from config import MazeConfig
from themes import MAZE_THEMES, MazeTheme


class Maze:
    """App-level maze: config + theme + generator + output."""

    def __init__(self, maze_conf: MazeConfig) -> None:
        self._maze_config: MazeConfig = maze_conf
        #quitar theme
        self._theme: MazeTheme = MAZE_THEMES[maze_conf.maze_theme]
        self._generator: MazeGenerator = self._build_generator()
        self.model: MazeModel = self._generator.generate()
        self.shortest_path: str = self._generator.solve()

    def _build_generator(self) -> MazeGenerator:
        cfg = self._maze_config
        return MazeGenerator(
            width=cfg.maze_width,
            height=cfg.maze_height,
            entry=cfg.maze_entry,
            exit=cfg.maze_exit,
            perfect=cfg.perfect,
            seed=cfg.maze_seed,
            algorithm=cfg.maze_algorithm_gen,
        )
    #Aqui habria que meter el solver tmb pero si tuvieramos 2 diferentes, sino tira de BFS

    @property
    def warning(self) -> str | None:
        return self._generator.last_warning

    def regenerate_maze(self) -> None:
        # nueva seed para que salga un laberinto distinto, igual tiene que devolver un string que es la solucion
        self._maze_config.maze_seed = None
        self._generator = self._build_generator()
        self.model = self._generator.generate()
        self.shortest_path = self._generator.solve()

    def get_maze_config(self) -> MazeConfig: return self._maze_config
    def set_maze_config(self, c: MazeConfig) -> None: self._maze_config = c
    def get_maze_theme(self) -> MazeTheme: return self._theme
    def set_maze_theme(self, t: MazeTheme) -> None: self._theme = t

    def to_hex_grid(self) -> list[str]:
        return ["".join(c.to_hex() for c in row) for row in self.model.grid]

    def build_output(self) -> str:
        ex, ey = self.model.entry
        xx, xy = self.model.exit
        lines = [*self.to_hex_grid(), "", f"{ex},{ey}", f"{xx},{xy}",
                 self.shortest_path]
        return "\n".join(lines) + "\n"

    def write_maze(self) -> Path:
        path = Path(self._maze_config.output_file)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8", newline="\n") as f:
            f.write(self.build_output())
        return path

    def display_maze(self) -> None:
        ...  # renderer según self._theme.renderer_type, leyendo self.model
