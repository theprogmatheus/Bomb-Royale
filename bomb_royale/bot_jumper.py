from __future__ import annotations
from typing import TYPE_CHECKING
from .inimigo_bot import InimigoBot
from .configuracoes import SPRITE_BOT_JUMPER, COOLDOWN_HABILIDADE_JUMPER
from .colisor import Colisor
from .bloco import Bloco
from .bomba import Bomba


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
        if self.habilidade_pronta and self.destino_pulo(fase):
            self.usar_habilidade(fase)
            self._tempo_desde_decisao = 0.0
        else: 
            self.escolher_direcao_aleatoria()

    def usar_habilidade(self, fase: Fase) -> None:
        if not self.habilidade_pronta:
            return

        destino = self.destino_pulo(fase)
        if destino is None:
            return

        self.x, self.y = Colisor.centro_da_celula(destino[0], destino[1])
        self._tempo_recarga_habilidade = COOLDOWN_HABILIDADE_JUMPER

    def atualizar(self, dt: float, fase: Fase) -> None:
        super().atualizar(dt, fase)
        self._tempo_recarga_habilidade = max(0.0, self._tempo_recarga_habilidade - dt)

    def tem_obstaculo(self, fase: Fase, coluna: int, linha: int) -> bool:
        for entidade in fase.obter_entidades(coluna, linha):
            if isinstance(entidade, Bloco) or isinstance(entidade, Bomba):
                return True
        return False

    def destino_pulo(self, fase: Fase):
        coluna, linha = Colisor.obter_celula_grid(self.x, self.y)
        dx = self._direcao_x
        dy = self._direcao_y

        vizinha = (coluna + dx, linha + dy)
        destino = (coluna + 2 * dx, linha + 2 * dy)

        tem_algo_na_vizinha = self.tem_obstaculo(fase, vizinha[0], vizinha[1])
        tem_algo_no_destino = self.tem_obstaculo(fase, destino[0], destino[1])

        if tem_algo_na_vizinha and not tem_algo_no_destino and not fase.mapa.eh_parede(destino[0], destino[1]):
            return destino
        return None

