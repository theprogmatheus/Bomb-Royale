from __future__ import annotations

import random
from typing import TYPE_CHECKING

from .bloco import Bloco
from .colisor import Colisor
from .combatente import Combatente
from .configuracoes import (
    COOLDOWN_HABILIDADE_BUILDER,
    MAX_BLOCOS_BUILDER,
    MIN_CELULAS_LIVRES_BUILDER,
    SPRITE_BOT_BUILDER,
    TAMANHO_CELULA,
)
from .inimigo_bot import InimigoBot
from .navegacao import Navegacao

if TYPE_CHECKING:
    from .fase import Fase


class BotBuilder(InimigoBot):
    # Chance de usar a habilidade a cada decisão em que ela está disponível.
    CHANCE_USAR_HABILIDADE = 0.5

    def __init__(self, x: float, y: float) -> None:
        super().__init__("BotBuilder", x, y, SPRITE_BOT_BUILDER)
        self._tempo_recarga_habilidade: float = 0.0
        self._blocos_criados: list[Bloco] = []

    @property
    def habilidade_pronta(self) -> bool:
        return self._tempo_recarga_habilidade <= 0

    @property
    def blocos_ativos(self) -> int:
        self._blocos_criados = [b for b in self._blocos_criados if b.ativo]
        return len(self._blocos_criados)

    def tomar_decisao(self, fase: Fase) -> None:
        self.escolher_direcao_aleatoria()
        if random.random() < self.CHANCE_USAR_HABILIDADE:
            self.usar_habilidade(fase)

    def _celula_alvo(self) -> tuple[int, int]:
        coluna, linha = self.celula
        return coluna + self._direcao_x, linha + self._direcao_y

    def _pode_construir_em(self, fase: Fase, coluna: int, linha: int) -> bool:
        if (coluna, linha) in fase.celulas_bloqueadas() or fase.mapa.eh_parede(coluna, linha):
            return False
        if fase.obter_entidades(coluna, linha):
            return False
        # Não pode se emparedar: depois do bloco, ainda precisa de espaço para andar.
        livres = Navegacao.contar_alcancaveis(
            self.celula,
            fase.celulas_bloqueadas() | {(coluna, linha)},
            MIN_CELULAS_LIVRES_BUILDER,
        )
        if livres < MIN_CELULAS_LIVRES_BUILDER:
            return False
        bloco = Bloco(coluna * TAMANHO_CELULA, linha * TAMANHO_CELULA, destrutivel=True)
        return not any(
            Colisor.verificar(bloco, e)
            for e in fase.entidades
            if isinstance(e, Combatente) and e.ativo
        )

    def usar_habilidade(self, fase: Fase) -> None:
        if not self.habilidade_pronta or self.blocos_ativos >= MAX_BLOCOS_BUILDER:
            return
        coluna, linha = self._celula_alvo()
        if not self._pode_construir_em(fase, coluna, linha):
            return
        bloco = Bloco(coluna * TAMANHO_CELULA, linha * TAMANHO_CELULA, destrutivel=True)
        fase.adicionar_entidade(bloco)
        self._blocos_criados.append(bloco)
        self._tempo_recarga_habilidade = COOLDOWN_HABILIDADE_BUILDER

    def atualizar(self, dt: float, fase: Fase) -> None:
        super().atualizar(dt, fase)
        self._tempo_recarga_habilidade = max(0.0, self._tempo_recarga_habilidade - dt)
