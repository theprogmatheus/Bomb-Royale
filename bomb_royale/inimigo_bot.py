from __future__ import annotations

import random
from abc import abstractmethod
from typing import ClassVar, TYPE_CHECKING

from .combatente import Combatente
from .configuracoes import VELOCIDADE_INIMIGO

if TYPE_CHECKING:
    from pathlib import Path
    from .fase import Fase


class InimigoBot(Combatente):
    DIRECOES: ClassVar[list[tuple[int, int]]] = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    INTERVALO_DECISAO: ClassVar[float] = 1.0

    def __init__(
        self, nome: str, x: float, y: float, caminho_sprite: str | Path
    ) -> None:
        super().__init__(nome, x, y, VELOCIDADE_INIMIGO, caminho_sprite)
        self._direcao_x: int = 0
        self._direcao_y: int = 0
        self._tempo_desde_decisao: float = self.INTERVALO_DECISAO

    @abstractmethod
    def tomar_decisao(self, fase: Fase) -> None:
        pass

    def escolher_direcao_aleatoria(self) -> None:
        self._direcao_x, self._direcao_y = random.choice(self.DIRECOES)
        self._tempo_desde_decisao = 0.0

    def atualizar(self, dt: float, fase: Fase) -> None:
        self._atualizar_arma(dt)
        self._tempo_desde_decisao += dt
        if self._tempo_desde_decisao >= self.INTERVALO_DECISAO:
            self.tomar_decisao(fase)

        moveu = self.mover(self._direcao_x, self._direcao_y, dt, fase)
        if not moveu:
            self.tomar_decisao(fase)

        self._atualizar_animacao(dt)
