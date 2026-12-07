from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .combatente import Combatente
    from .fase import Fase


class Arma(ABC):
    def __init__(self, cooldown: float, municao: int | None = None) -> None:
        self._cooldown: float = cooldown
        self._tempo_recarga: float = 0.0
        self._municao: int | None = None
        self.municao = municao

    @property
    def cooldown(self) -> float:
        return self._cooldown

    @property
    def municao(self) -> int | None:
        return self._municao

    @municao.setter
    def municao(self, valor: int | None) -> None:
        if valor is not None and valor < 0:
            raise ValueError("Munição não pode ser negativa.")
        self._municao = valor

    @property
    def pronta(self) -> bool:
        tem_municao = self._municao is None or self._municao > 0
        return self._tempo_recarga <= 0 and tem_municao

    @property
    def expirada(self) -> bool:
        """Se True, o Combatente descarta esta arma e volta para a arma base."""
        return False

    def atualizar(self, dt: float) -> None:
        if self._tempo_recarga > 0:
            self._tempo_recarga = max(0.0, self._tempo_recarga - dt)

    @abstractmethod
    def disparar(self, combatente: Combatente, fase: Fase) -> None:
        pass
