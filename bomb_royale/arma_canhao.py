from __future__ import annotations

from typing import TYPE_CHECKING

from .arma import Arma
from .bloco import Bloco
from .bomba import Bomba
from .colisor import Colisor
from .combatente import Combatente
from .rastro_canhao import RastroCanhao
from .som import GerenciadorSom

if TYPE_CHECKING:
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
        dx, dy = combatente.direcao_olhando
        coluna, linha = combatente.celula
        celulas_atingidas: list[tuple[int, int]] = []
        while True:
            coluna += dx
            linha += dy
            if fase.mapa.eh_parede(coluna, linha):
                break
            celulas_atingidas.append((coluna, linha))
            if self._atingir_celula(coluna, linha, combatente, fase):
                break
        if celulas_atingidas:
            fase.adicionar_entidade(RastroCanhao(celulas_atingidas, (dx, dy)))
            fase.tremer(6.5, 0.24)
            GerenciadorSom.instancia().tocar("canhao")

    def _atingir_celula(
        self, coluna: int, linha: int, atirador: Combatente, fase: Fase
    ) -> bool:
        """Aplica o tiro em tudo que está na célula.

        Retorna True se o tiro deve parar nesta célula.
        """
        parar = False
        for entidade in fase.obter_entidades(coluna, linha):
            if not entidade.ativo or entidade is atirador:
                continue

            if isinstance(entidade, Bloco) and entidade.destrutivel:
                entidade.receber_dano(1)
                atirador.pontuacao += 10
                parar = True

            elif isinstance(entidade, Bomba):
                entidade.receber_dano(1)

            elif isinstance(entidade, Combatente):
                entidade.receber_dano(entidade.vida)
                atirador.pontuacao += 150
                if not entidade.ativo:
                    GerenciadorSom.instancia().tocar_fala(atirador.id_presidente, "vitoria")
        return parar
