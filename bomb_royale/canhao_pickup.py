from __future__ import annotations

import math
from typing import TYPE_CHECKING

import pygame

from .arma_canhao import ArmaCanhao
from .colisor import Colisor
from .combatente import Combatente
from .configuracoes import TAMANHO_CELULA
from .entidade import Entidade
from .som import GerenciadorSom

if TYPE_CHECKING:
    from .fase import Fase


class CanhaoPickup(Entidade):
    TAMANHO: int = TAMANHO_CELULA // 2
    COR: tuple[int, int, int] = (82, 216, 255)

    def __init__(self, x: float, y: float) -> None:
        super().__init__(x, y, self.TAMANHO, self.TAMANHO)
        self._tempo: float = 0.0

    def atualizar(self, dt: float, fase: Fase) -> None:
        self._tempo += dt
        for e in fase.entidades:
            if isinstance(e, Combatente) and e.ativo and Colisor.verificar(self, e):
                self._coletar(e, fase)
                break

    def _coletar(self, combatente: Combatente, fase: Fase | None = None) -> None:
        combatente.arma = ArmaCanhao()
        self.desativar()
        GerenciadorSom.instancia().tocar("coletar")
        if fase is not None:
            fase.adicionar_texto_flutuante(
                "CANHÃO!", combatente.x, combatente.y - 30, (92, 228, 255)
            )

    def desenhar(self, tela: pygame.Surface) -> None:
        cx = int(self.x + self.TAMANHO / 2)
        flutuacao = int(math.sin(self._tempo * 5.0) * 3.5)
        cy = int(self.y + self.TAMANHO / 2) + flutuacao

        # Sombra no chão + halo ciano pulsante
        sombra = pygame.Surface((32, 12), pygame.SRCALPHA)
        pygame.draw.ellipse(sombra, (0, 0, 0, 110), (0, 0, 32, 12))
        tela.blit(sombra, (cx - 16, int(self.y + self.TAMANHO - 3)))

        raio_halo = int(17 + math.sin(self._tempo * 6.5) * 2.5)
        halo = pygame.Surface((raio_halo * 2 + 4, raio_halo * 2 + 4), pygame.SRCALPHA)
        pygame.draw.circle(halo, (82, 216, 255, 70), (raio_halo + 2, raio_halo + 2), raio_halo)
        pygame.draw.circle(halo, (180, 245, 255, 160), (raio_halo + 2, raio_halo + 2), raio_halo, 2)
        tela.blit(halo, (cx - raio_halo - 2, cy - raio_halo - 2))

        # Mini canhão pixel-art 16-bit
        pygame.draw.rect(tela, (20, 16, 14), (cx - 12, cy - 7, 24, 14))
        pygame.draw.rect(tela, (72, 206, 248), (cx - 10, cy - 5, 18, 10))
        pygame.draw.rect(tela, (220, 250, 255), (cx - 8, cy - 4, 12, 3))
        pygame.draw.rect(tela, (40, 112, 164), (cx - 10, cy + 2, 18, 3))
        # Boca do canhão + rodinha dourada
        pygame.draw.rect(tela, (20, 16, 14), (cx + 8, cy - 6, 6, 12))
        pygame.draw.rect(tela, (255, 214, 66), (cx + 9, cy - 4, 3, 8))
        pygame.draw.circle(tela, (20, 16, 14), (cx - 5, cy + 7), 5)
        pygame.draw.circle(tela, (232, 168, 56), (cx - 5, cy + 7), 3)
