from __future__ import annotations

from typing import TYPE_CHECKING

from .configuracoes import DURACAO_QUADRO

if TYPE_CHECKING:
    import pygame


class Animacao:
    def __init__(self, quadros: list[pygame.Surface], duracao_quadro: float = DURACAO_QUADRO) -> None:
        self._quadros: list[pygame.Surface] = quadros
        self._duracao_quadro: float = duracao_quadro
        self._indice: int = 0
        self._tempo: float = 0.0

    @property
    def quadro_atual(self) -> pygame.Surface:
        return self._quadros[self._indice]

    def atualizar(self, dt: float) -> None:
        self._tempo += dt
        while self._tempo >= self._duracao_quadro:
            self._tempo -= self._duracao_quadro
            self._indice = (self._indice + 1) % len(self._quadros)

    def reiniciar(self) -> None:
        self._indice = 0
        self._tempo = 0.0
