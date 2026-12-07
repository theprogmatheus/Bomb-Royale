from __future__ import annotations

from typing import ClassVar, TYPE_CHECKING

from .configuracoes import SPRITE_BOT_SMOKER
from .fumaca import Fumaca
from .inimigo_bot import InimigoBot

if TYPE_CHECKING:
    from .fase import Fase


class BotSmoker(InimigoBot):
    COOLDOWN_HABILIDADE: ClassVar[float] = 60.0

    def __init__(self, x: float, y: float) -> None:
        super().__init__("BotSmoker", x, y, SPRITE_BOT_SMOKER)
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
        coluna, linha = self.celula
        fase.adicionar_entidade(Fumaca(coluna, linha))
        self._tempo_recarga_habilidade = self.COOLDOWN_HABILIDADE

    def atualizar(self, dt: float, fase: Fase) -> None:
        super().atualizar(dt, fase)
        self._tempo_recarga_habilidade = max(0.0, self._tempo_recarga_habilidade - dt)
