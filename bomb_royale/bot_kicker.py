from __future__ import annotations
from typing import TYPE_CHECKING
from .inimigo_bot import InimigoBot
from .configuracoes import SPRITE_BOT_KICKER, COOLDOWN_HABILIDADE_KICKER
from .colisor import Colisor
from .bomba import Bomba

if TYPE_CHECKING:
    from .fase import Fase


class BotKicker(InimigoBot):
    def __init__(self, x: float, y: float) -> None:
        super().__init__("BotKicker", x, y, SPRITE_BOT_KICKER)
        self._tempo_recarga_habilidade: float = 0.0

    @property
    def habilidade_pronta(self) -> bool:
        return self._tempo_recarga_habilidade <= 0

    def tomar_decisao(self, fase: Fase) -> None:
        if self.habilidade_pronta and self.bomba_na_frente(fase):
            self.usar_habilidade(fase)
            self._tempo_desde_decisao = 0.0
        else:
            self.escolher_direcao_aleatoria()

    def usar_habilidade(self, fase: Fase) -> None:
        if not self.habilidade_pronta:
            return

        bomba = self.bomba_na_frente(fase)
        if bomba is None:
            return

        bomba.chutar(self._direcao_x, self._direcao_y)
        self._tempo_recarga_habilidade = COOLDOWN_HABILIDADE_KICKER

    def atualizar(self, dt: float, fase: Fase) -> None:
        super().atualizar(dt, fase)
        self._tempo_recarga_habilidade = max(0.0, self._tempo_recarga_habilidade - dt)

    def bomba_na_frente(self, fase: Fase): 
        coluna, linha = Colisor.obter_celula_grid(self.x, self.y)
        coluna_vizinha = coluna + self._direcao_x
        linha_vizinha = linha + self._direcao_y

        for entidade in fase.obter_entidades(coluna_vizinha, linha_vizinha):
            if isinstance(entidade, Bomba):
                return entidade
        return None
