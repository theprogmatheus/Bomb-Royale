from __future__ import annotations

import random
from abc import abstractmethod
from typing import ClassVar, TYPE_CHECKING

from .arma_bomba import ArmaBomba
from .combatente import Combatente
from .configuracoes import VELOCIDADE_INIMIGO
from .navegacao import Celula, Navegacao

if TYPE_CHECKING:
    from pathlib import Path
    from .fase import Fase


class InimigoBot(Combatente):
    DIRECOES: ClassVar[list[tuple[int, int]]] = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    INTERVALO_DECISAO: ClassVar[float] = 1.0
    # Espera aleatória entre uma bomba e a próxima, para o bot não sair bombardeando.
    INTERVALO_BOMBA: ClassVar[tuple[float, float]] = (2.0, 5.0)
    # Só solta a bomba se houver rota de fuga com no máximo este número de células.
    MAX_PASSOS_FUGA: ClassVar[int] = 4

    def __init__(
        self, nome: str, x: float, y: float, caminho_sprite: str | Path
    ) -> None:
        super().__init__(nome, x, y, VELOCIDADE_INIMIGO, caminho_sprite)
        self._direcao_x: int = 0
        self._direcao_y: int = 0
        self._tempo_desde_decisao: float = self.INTERVALO_DECISAO
        self._tempo_ate_bomba: float = random.uniform(*self.INTERVALO_BOMBA)

    @abstractmethod
    def tomar_decisao(self, fase: Fase) -> None:
        pass

    def escolher_direcao_aleatoria(self) -> None:
        self._direcao_x, self._direcao_y = random.choice(self.DIRECOES)
        self._tempo_desde_decisao = 0.0

    # --- percepção -------------------------------------------------------

    def _vizinha(self, direcao: tuple[int, int]) -> Celula:
        coluna, linha = self.celula
        return coluna + direcao[0], linha + direcao[1]

    def _evitar_perigo(self, fase: Fase, perigo: set[Celula]) -> None:
        """Se a direção atual leva a uma célula de explosão, troca por outra segura."""
        direcao = (self._direcao_x, self._direcao_y)
        if direcao == (0, 0) or self._vizinha(direcao) not in perigo:
            return
        bloqueadas = fase.celulas_bloqueadas()
        seguras = [
            d
            for d in self.DIRECOES
            if self._vizinha(d) not in perigo
            and self._vizinha(d) not in bloqueadas
            and Navegacao.dentro_do_grid(*self._vizinha(d))
        ]
        if seguras:
            self._direcao_x, self._direcao_y = random.choice(seguras)
        else:
            self._direcao_x, self._direcao_y = 0, 0

    def _fugir(self, fase: Fase, perigo: set[Celula]) -> None:
        """Anda pelo menor caminho até a célula segura mais próxima."""
        caminho = Navegacao.caminho_ate_seguranca(
            self.celula, fase.celulas_bloqueadas(), perigo, max_passos=12
        )
        if not caminho:
            self.escolher_direcao_aleatoria()
            return
        coluna, linha = self.celula
        proxima_coluna, proxima_linha = caminho[0]
        self._direcao_x = proxima_coluna - coluna
        self._direcao_y = proxima_linha - linha

    # --- ataque ----------------------------------------------------------

    def _vale_soltar_bomba(self, fase: Fase, alcance: list[Celula]) -> bool:
        """True se a explosão atingiria um bloco destrutível ou um rival."""
        origem = self.celula
        destrutiveis = fase.celulas_destrutiveis()
        if any(c in destrutiveis for c in alcance if c != origem):
            return True
        rivais = (
            e.celula
            for e in fase.entidades
            if isinstance(e, Combatente) and e.ativo and e is not self
        )
        return any(celula in alcance for celula in rivais)

    def _tentar_soltar_bomba(self, fase: Fase, perigo: set[Celula]) -> None:
        if self._tempo_ate_bomba > 0:
            return
        arma = self.arma
        if not isinstance(arma, ArmaBomba) or not arma.pronta:
            return
        origem = self.celula
        alcance = fase.celulas_de_alcance(*origem, arma.raio)
        if not self._vale_soltar_bomba(fase, alcance):
            return
        rota = Navegacao.caminho_ate_seguranca(
            origem, fase.celulas_bloqueadas(), perigo | set(alcance), self.MAX_PASSOS_FUGA
        )
        if rota is None:
            return
        arma.disparar(self, fase)
        self._tempo_ate_bomba = random.uniform(*self.INTERVALO_BOMBA)

    # --- laço principal --------------------------------------------------

    def atualizar(self, dt: float, fase: Fase) -> None:
        self._atualizar_arma(dt)
        self._tempo_ate_bomba = max(0.0, self._tempo_ate_bomba - dt)
        perigo = fase.zona_de_perigo()
        fugindo = self.celula in perigo

        if fugindo:
            self._fugir(fase, perigo)
        else:
            self._tempo_desde_decisao += dt
            if self._tempo_desde_decisao >= self.INTERVALO_DECISAO:
                self.tomar_decisao(fase)
            self._evitar_perigo(fase, perigo)
            self._tentar_soltar_bomba(fase, perigo)

        moveu = self.mover(self._direcao_x, self._direcao_y, dt, fase)
        if not moveu and not fugindo:
            self.tomar_decisao(fase)
            self._evitar_perigo(fase, perigo)

        self._atualizar_animacao(dt)
