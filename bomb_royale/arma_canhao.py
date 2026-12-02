from __future__ import annotations

from typing import TYPE_CHECKING

from .arma import Arma

if TYPE_CHECKING:
    from .combatente import Combatente
    from .fase import Fase


class ArmaCanhao(Arma):
    COOLDOWN: float = 0.5
    MUNICAO_INICIAL: int = 1
    TEMPO_DESCARTE: float = 70.0

    def __init__(self) -> None:
        super().__init__(self.COOLDOWN, self.MUNICAO_INICIAL)
        self._tempo_restante: float = self.TEMPO_DESCARTE

    @property
    def tempo_restante(self) -> float:
        return self._tempo_restante

    @property
    def expirada(self) -> bool:
        return self.municao == 0 or self.tempo_restante == 0

    def atualizar(self, dt: float) -> None:
        super().atualizar(dt)
        self._tempo_restante = max(0.0, self._tempo_restante - dt)

    def disparar(self, combatente: Combatente, fase: Fase) -> None:
        if not self.pronta or self.municao is None:
            return
        self.municao -= 1
        self._tempo_recarga = self.cooldown
        print("Disparou Canhão")
