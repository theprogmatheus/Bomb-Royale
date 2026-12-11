from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

from .configuracoes import (
    COR_BLOCO,
    COR_BLOCO_DESTRUTIVEL,
    COR_BLOCO_DESTRUTIVEL_BORDA,
    COR_BLOCO_DESTRUTIVEL_DESTAQUE,
    TAMANHO_CELULA,
)
from .entidade import Entidade

if TYPE_CHECKING:
    from .fase import Fase


class Bloco(Entidade):
    def __init__(
        self,
        x: float,
        y: float,
        destrutivel: bool = False,
        estilo: str = "padrao",
    ) -> None:
        super().__init__(x, y, TAMANHO_CELULA, TAMANHO_CELULA)
        self._destrutivel: bool = destrutivel
        self._estilo: str = estilo

    @property
    def destrutivel(self) -> bool:
        return self._destrutivel

    @property
    def estilo(self) -> str:
        return self._estilo

    @property
    def eh_muro_trump(self) -> bool:
        return self._estilo == "muro_trump"

    def destruir(self) -> None:
        if self._destrutivel:
            self.desativar()

    def receber_dano(self, quantidade: int) -> None:
        if quantidade > 0:
            self.destruir()

    def atualizar(self, dt: float, fase: Fase) -> None:
        pass

    def _desenhar_parede_pedra(self, tela: pygame.Surface, rect: pygame.Rect) -> None:
        # Parede de pedra 16-bit com chanfro e rejunte
        pygame.draw.rect(tela, COR_BLOCO, rect)
        pygame.draw.line(tela, (132, 134, 146), rect.topleft, (rect.right - 2, rect.top), 3)
        pygame.draw.line(tela, (132, 134, 146), rect.topleft, (rect.left, rect.bottom - 2), 3)
        pygame.draw.line(tela, (56, 58, 66), (rect.left, rect.bottom - 2), (rect.right - 1, rect.bottom - 2), 3)
        pygame.draw.line(tela, (56, 58, 66), (rect.right - 2, rect.top), (rect.right - 2, rect.bottom - 1), 3)
        meio_y = rect.top + rect.height // 2
        pygame.draw.line(tela, (64, 66, 74), (rect.left + 3, meio_y), (rect.right - 4, meio_y), 2)
        pygame.draw.line(tela, (64, 66, 74), (rect.centerx, rect.top + 3), (rect.centerx, meio_y), 2)
        pygame.draw.line(tela, (64, 66, 74), (rect.left + rect.width // 4, meio_y), (rect.left + rect.width // 4, rect.bottom - 4), 2)
        pygame.draw.line(tela, (64, 66, 74), (rect.right - rect.width // 4, meio_y), (rect.right - rect.width // 4, rect.bottom - 4), 2)
        pygame.draw.rect(tela, (32, 32, 38), rect, 2)

    def _desenhar_muro_trump(self, tela: pygame.Surface, rect: pygame.Rect) -> None:
        # Muro da Fronteira (concreto reforçado + arame metálico + faixa EUA)
        pygame.draw.rect(tela, (148, 152, 162), rect)
        # Tijolos de concreto
        for offset_y in (14, 28, 42):
            y = rect.top + offset_y
            pygame.draw.line(tela, (96, 100, 112), (rect.left + 3, y), (rect.right - 4, y), 2)
        pygame.draw.line(tela, (96, 100, 112), (rect.centerx, rect.top + 14), (rect.centerx, rect.top + 28), 2)
        pygame.draw.line(tela, (96, 100, 112), (rect.left + 16, rect.top + 28), (rect.left + 16, rect.top + 42), 2)
        pygame.draw.line(tela, (96, 100, 112), (rect.right - 16, rect.top + 28), (rect.right - 16, rect.top + 42), 2)
        # Topo metálico reforçado
        pygame.draw.rect(tela, (192, 198, 210), (rect.left + 2, rect.top + 2, rect.width - 4, 10))
        for rx in range(rect.left + 6, rect.right - 6, 10):
            pygame.draw.line(tela, (62, 66, 76), (rx, rect.top + 3), (rx + 5, rect.top + 10), 2)
        # Faixa de fronteira (azul + vermelho + branco no rodapé do muro)
        faixa_y = rect.bottom - 12
        pygame.draw.rect(tela, (34, 74, 156), (rect.left + 3, faixa_y, 16, 9))
        pygame.draw.rect(tela, (216, 46, 52), (rect.left + 19, faixa_y, rect.width - 22, 3))
        pygame.draw.rect(tela, (245, 245, 245), (rect.left + 19, faixa_y + 3, rect.width - 22, 3))
        pygame.draw.rect(tela, (216, 46, 52), (rect.left + 19, faixa_y + 6, rect.width - 22, 3))
        # Borda 16-bit
        pygame.draw.rect(tela, (28, 30, 38), rect, 2)

    def desenhar(self, tela: pygame.Surface) -> None:
        rect = self.retangulo
        if not self._destrutivel:
            self._desenhar_parede_pedra(tela, rect)
            return
        if self._estilo == "muro_trump":
            self._desenhar_muro_trump(tela, rect)
            return

        # Caixote/tijolo rústico destrutível (16-bit)
        pygame.draw.rect(tela, COR_BLOCO_DESTRUTIVEL, rect)
        pygame.draw.line(tela, COR_BLOCO_DESTRUTIVEL_DESTAQUE, rect.topleft, (rect.right - 2, rect.top), 3)
        pygame.draw.line(tela, COR_BLOCO_DESTRUTIVEL_DESTAQUE, rect.topleft, (rect.left, rect.bottom - 2), 3)
        pygame.draw.line(tela, COR_BLOCO_DESTRUTIVEL_BORDA, (rect.left, rect.bottom - 2), (rect.right - 1, rect.bottom - 2), 3)
        pygame.draw.line(tela, COR_BLOCO_DESTRUTIVEL_BORDA, (rect.right - 2, rect.top), (rect.right - 2, rect.bottom - 1), 3)
        pygame.draw.rect(tela, (42, 26, 16), rect, 2)
        interno = rect.inflate(-14, -14)
        pygame.draw.rect(tela, COR_BLOCO_DESTRUTIVEL_BORDA, interno, 2)
        pygame.draw.line(tela, COR_BLOCO_DESTRUTIVEL_BORDA, interno.topleft, interno.bottomright, 2)
