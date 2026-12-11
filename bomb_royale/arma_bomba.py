from __future__ import annotations

from typing import TYPE_CHECKING

from .arma import Arma
from .bomba import Bomba
from .colisor import Colisor
from .som import GerenciadorSom

if TYPE_CHECKING:
    from .combatente import Combatente
    from .fase import Fase


class ArmaBomba(Arma):

    def __init__(self, raio: int) -> None:
        self.__raio: int = 1
        self.raio = raio

        super().__init__(cooldown=0, municao=3)

    @property
    def raio(self) -> int:
        return self.__raio

    @raio.setter
    def raio(self, novo_raio: int) -> None:
        if (novo_raio < 1):
            novo_raio = 1
        self.__raio = novo_raio

    def disparar(self, combatente: Combatente, fase: Fase) -> None:
        if self.municao is None or self.municao < 1:
            return

        proibidoColocarBomba = False

        coluna, linha = Colisor.obter_celula_grid(*combatente.retangulo.center)
        bombas = [entidade for entidade in fase.entidades if isinstance(entidade, Bomba)]
        for bomba in bombas:
            if bomba.celula == (coluna, linha):
                proibidoColocarBomba = True
                break

        if (proibidoColocarBomba):
            return

        self.municao -= 1

        x, y = fase.posicao_na_celula(coluna, linha, Bomba.LARGURA, Bomba.ALTURA)
        fase.adicionar_entidade(Bomba(self, combatente, fase, x, y, 3))
        GerenciadorSom.instancia().tocar("bomba")
