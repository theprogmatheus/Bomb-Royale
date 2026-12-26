from __future__ import annotations

from typing import TYPE_CHECKING

from .configuracoes import COOLDOWN_HABILIDADE_BOLSONARO, SPRITE_BOLSONARO
from .inimigo_bot import InimigoBot
from .poderes import executar_modo_jacare

if TYPE_CHECKING:
    from .fase import Fase


class BotBolsonaro(InimigoBot):
    def __init__(self, x: float, y: float) -> None:
        super().__init__("Bolsonaro", x, y, SPRITE_BOLSONARO, pais="BR", id_presidente="bolsonaro")
        self._tempo_recarga_habilidade: float = 3.5

    @property
    def poder_roubavel(self) -> str:
        return "bolsonaro"

    @property
    def habilidade_pronta(self) -> bool:
        return self._tempo_recarga_habilidade <= 0

    def tomar_decisao(self, fase: Fase) -> None:
        self.escolher_direcao_aleatoria()

    def usar_habilidade(self, fase: Fase) -> None:
        if not self.habilidade_pronta:
            return
        if executar_modo_jacare(self, fase):
            self._tempo_recarga_habilidade = COOLDOWN_HABILIDADE_BOLSONARO

    def atualizar(self, dt: float, fase: Fase) -> None:
        self._tempo_recarga_habilidade = max(0.0, self._tempo_recarga_habilidade - dt)
        if self.habilidade_pronta and not self.em_modo_jacare:
            if self._tem_rival_perto(fase, distancia_max=6.5):
                self.usar_habilidade(fase)
        super().atualizar(dt, fase)
