from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

import pygame

if TYPE_CHECKING:
    from .fase import Fase


class Entidade(ABC):
    def __init__(self, x: float, y: float, largura: int, altura: int) -> None:
        self._x: float = x
        self._y: float = y
        self._largura: int = largura
        self._altura: int = altura
        self._ativo: bool = True

    @property
    def x(self) -> float:
        return self._x

    @x.setter
    def x(self, valor: float) -> None:
        self._x = valor

    @property
    def y(self) -> float:
        return self._y

    @y.setter
    def y(self, valor: float) -> None:
        self._y = valor

    @property
    def largura(self) -> int:
        return self._largura

    @property
    def altura(self) -> int:
        return self._altura

    @property
    def ativo(self) -> bool:
        return self._ativo

    @property
    def retangulo(self) -> pygame.Rect:
        return pygame.Rect(int(self._x), int(self._y), self._largura, self._altura)

    def desativar(self) -> None:
        self._ativo = False

    @abstractmethod
    def atualizar(self, dt: float, fase: Fase) -> None:
        pass

    @abstractmethod
    def desenhar(self, tela: pygame.Surface) -> None:
        pass
