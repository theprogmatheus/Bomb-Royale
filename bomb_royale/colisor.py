from __future__ import annotations

from typing import Protocol, TYPE_CHECKING

from .configuracoes import TAMANHO_CELULA

if TYPE_CHECKING:
    import pygame


class PossuiRetangulo(Protocol):
    @property
    def retangulo(self) -> pygame.Rect: ...


class Colisor:

    @staticmethod
    def verificar(a: PossuiRetangulo, b: PossuiRetangulo) -> bool:
        return a.retangulo.colliderect(b.retangulo)

    @staticmethod
    def obter_celula_grid(x: float, y: float) -> tuple[int, int]:
        return int(x // TAMANHO_CELULA), int(y // TAMANHO_CELULA)

    @staticmethod
    def centro_da_celula(coluna: int, linha: int) -> tuple[float, float]:
        x = coluna * TAMANHO_CELULA + (TAMANHO_CELULA / 2)
        y = linha * TAMANHO_CELULA + (TAMANHO_CELULA / 2)
        return x, y
