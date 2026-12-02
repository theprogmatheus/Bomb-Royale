from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

from .colisor import Colisor
from .combatente import Combatente
from .configuracoes import TAMANHO_CELULA
from .entidade import Entidade
from .arma_canhao import ArmaCanhao

if TYPE_CHECKING:
    from .fase import Fase


class CanhaoPickup(Entidade):
    TAMANHO: int = TAMANHO_CELULA // 2
    COR: tuple[int, int, int] = (220, 60, 60)

    def __init__(self, x: float, y: float) -> None:
        super().__init__(x, y, self.TAMANHO, self.TAMANHO)

    def atualizar(self, dt: float, fase: Fase) -> None:
        for e in fase.entidades:
            if isinstance(e, Combatente) and Colisor.verificar(self, e):
                self._coletar(e)
                break

    def _coletar(self, combatente: Combatente) -> None:
        print("Coletado por", combatente.nome)
        combatente.arma = ArmaCanhao()
        self.desativar()

    def desenhar(self, tela: pygame.Surface) -> None:
        pygame.draw.circle(tela, self.COR, (self.x + self.TAMANHO//2, self.y + self.TAMANHO//2), self.TAMANHO//2)
