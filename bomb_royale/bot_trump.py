from __future__ import annotations

import random
from typing import TYPE_CHECKING

from .bloco import Bloco
from .configuracoes import COOLDOWN_HABILIDADE_TRUMP, MAX_MUROS_TRUMP, SPRITE_TRUMP
from .inimigo_bot import InimigoBot
from .poderes import executar_muro_trump

if TYPE_CHECKING:
    from .fase import Fase


class BotTrump(InimigoBot):
    CHANCE_USAR_HABILIDADE = 0.55

    def __init__(self, x: float, y: float) -> None:
        super().__init__("Trump", x, y, SPRITE_TRUMP, pais="EUA", id_presidente="trump")
        self._tempo_recarga_habilidade: float = 2.0
        self._blocos_criados: list[Bloco] = []

    @property
    def poder_roubavel(self) -> str:
        return "trump"

    @property
    def habilidade_pronta(self) -> bool:
        return self._tempo_recarga_habilidade <= 0

    @property
    def muros_ativos(self) -> int:
        self._blocos_criados = [b for b in self._blocos_criados if b.ativo]
        return len(self._blocos_criados)

    def tomar_decisao(self, fase: Fase) -> None:
        self.escolher_direcao_aleatoria()
        if self.habilidade_pronta and random.random() < self.CHANCE_USAR_HABILIDADE:
            self.usar_habilidade(fase)

    def usar_habilidade(self, fase: Fase) -> None:
        if not self.habilidade_pronta:
            return
        if executar_muro_trump(
            self,
            fase,
            self._blocos_criados,
            checar_auto_prisao=True,
            max_muros=MAX_MUROS_TRUMP,
        ):
            self._tempo_recarga_habilidade = COOLDOWN_HABILIDADE_TRUMP

    def atualizar(self, dt: float, fase: Fase) -> None:
        self._tempo_recarga_habilidade = max(0.0, self._tempo_recarga_habilidade - dt)
        super().atualizar(dt, fase)
