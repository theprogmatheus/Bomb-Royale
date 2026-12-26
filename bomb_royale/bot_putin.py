from __future__ import annotations

from typing import TYPE_CHECKING

from .configuracoes import COOLDOWN_HABILIDADE_PUTIN, SPRITE_PUTIN
from .inimigo_bot import InimigoBot
from .poderes import executar_missil_putin

if TYPE_CHECKING:
    from .fase import Fase


class BotPutin(InimigoBot):
    def __init__(self, x: float, y: float) -> None:
        super().__init__("Putin", x, y, SPRITE_PUTIN, pais="RU", id_presidente="putin")
        self._tempo_recarga_habilidade: float = 4.5

    @property
    def poder_roubavel(self) -> str:
        return "putin"

    @property
    def habilidade_pronta(self) -> bool:
        return self._tempo_recarga_habilidade <= 0

    def tomar_decisao(self, fase: Fase) -> None:
        self.escolher_direcao_aleatoria()

    def usar_habilidade(self, fase: Fase) -> None:
        if not self.habilidade_pronta:
            return
        if executar_missil_putin(self, fase):
            self._tempo_recarga_habilidade = COOLDOWN_HABILIDADE_PUTIN

    def atualizar(self, dt: float, fase: Fase) -> None:
        self._tempo_recarga_habilidade = max(0.0, self._tempo_recarga_habilidade - dt)
        if self.habilidade_pronta and not self.mirando:
            direcao_alvo = self._direcao_para_rival_em_linha(fase, atravessar_muro_trump=True)
            if direcao_alvo is not None:
                self._comecar_mira(fase, direcao_alvo, lambda: self.usar_habilidade(fase))
        super().atualizar(dt, fase)
