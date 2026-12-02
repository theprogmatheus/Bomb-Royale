from __future__ import annotations

from typing import TYPE_CHECKING

from .inimigo_bot import InimigoBot
from .configuracoes import SPRITE_BOT_JUMPER, COOLDOWN_HABILIDADE_JUMPER

if TYPE_CHECKING:
    from .fase import Fase


class BotJumper(InimigoBot):
    def __init__(self, x: float, y: float) -> None:
        super().__init__("BotJumper", x, y, SPRITE_BOT_JUMPER)
        self._tempo_recarga_habilidade: float = 0.0

    @property
    def habilidade_pronta(self) -> bool:
        return self._tempo_recarga_habilidade <= 0

    def tomar_decisao(self, fase: Fase) -> None:
        self.escolher_direcao_aleatoria()
        self.usar_habilidade(fase)

    def usar_habilidade(self, fase: Fase) -> None:
        if not self.habilidade_pronta:
            return
        print("Jumper usou a habilidade")
        self._tempo_recarga_habilidade = COOLDOWN_HABILIDADE_JUMPER

    def atualizar(self, dt: float, fase: Fase) -> None:
        super().atualizar(dt, fase)
        self._tempo_recarga_habilidade = max(0.0, self._tempo_recarga_habilidade - dt)
