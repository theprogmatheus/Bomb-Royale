from __future__ import annotations

from typing import ClassVar, TYPE_CHECKING

import pygame

from .configuracoes import TAMANHO_CELULA
from .entidade import Entidade

if TYPE_CHECKING:
    from .fase import Fase


class Fumaca(Entidade):
    """Cobre uma área de 3x3 células em volta de onde foi solta e esconde o que
    estiver embaixo (bombas, jogadores, bots) por DURACAO segundos.
    """

    DURACAO: ClassVar[float] = 5.0
    TAMANHO: ClassVar[int] = TAMANHO_CELULA * 3
    COR_BORDA: ClassVar[tuple[int, int, int]] = (70, 70, 75)
    COR_MIOLO: ClassVar[tuple[int, int, int]] = (120, 120, 128)

    def __init__(self, coluna: int, linha: int) -> None:
        # (coluna, linha) é a célula do centro; a área começa uma célula antes.
        super().__init__(
            (coluna - 1) * TAMANHO_CELULA,
            (linha - 1) * TAMANHO_CELULA,
            self.TAMANHO,
            self.TAMANHO,
        )
        self._tempo_restante: float = self.DURACAO

    def atualizar(self, dt: float, fase: Fase) -> None:
        self._tempo_restante -= dt
        if self._tempo_restante<=0:
            self.desativar()

    def desenhar(self, tela: pygame.Surface) -> None:
        # Uma "nuvem": um círculo grande no meio e quatro menores em volta,
        # primeiro na cor da borda (maiores) e depois no miolo (menores).
        cx, cy = self.retangulo.center
        meio = self.TAMANHO // 2
        nuvem = [(0, 0, meio), (-meio // 2, -meio // 3, meio * 2 // 3),
                 (meio // 2, -meio // 3, meio * 2 // 3),
                 (-meio // 2, meio // 3, meio * 2 // 3),
                 (meio // 2, meio // 3, meio * 2 // 3)]
        for cor, encolher in ((self.COR_BORDA, 0), (self.COR_MIOLO, 8)):
            for dx, dy, raio in nuvem:
                pygame.draw.circle(tela, cor, (cx + dx, cy + dy), raio - encolher)
