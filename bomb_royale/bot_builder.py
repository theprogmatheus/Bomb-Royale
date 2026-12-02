from __future__ import annotations

from typing import TYPE_CHECKING

from .configuracoes import SPRITE_BOT_BUILDER
from .inimigo_bot import InimigoBot

if TYPE_CHECKING:
    from .fase import Fase


class BotBuilder(InimigoBot):
    def __init__(self, x: float, y: float) -> None:
        super().__init__("BotBuilder", x, y, SPRITE_BOT_BUILDER)

    def tomar_decisao(self, fase: Fase) -> None:
        self.escolher_direcao_aleatoria()

    def usar_habilidade(self, fase: Fase) -> None:
        pass
