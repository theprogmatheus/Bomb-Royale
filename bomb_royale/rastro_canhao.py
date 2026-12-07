from __future__ import annotations

from typing import ClassVar, TYPE_CHECKING

import pygame

from .animacao import Animacao
from .colisor import Colisor
from .configuracoes import TAMANHO_CELULA
from .entidade import Entidade
from .explosao import Explosao

if TYPE_CHECKING:
    from .fase import Fase


class RastroCanhao(Entidade):
    """Raio visual do tiro da ArmaCanhao.
    Usa os mesmos sprites da Explosao e some depois de DURACAO segundos.
    Só desenha.
    """

    DURACAO: ClassVar[float] = 0.3

    # (dx, dy) -> nome do sprite de ponta da explosão naquela direção
    PONTAS: ClassVar[dict[tuple[int, int], str]] = {
        (-1, 0): "ponta_esq",
        (0, -1): "ponta_cima",
        (1, 0): "ponta_dir",
        (0, 1): "ponta_baixo",
    }

    def __init__(self, celulas: list[tuple[int, int]], direcao: tuple[int, int]) -> None:
        coluna, linha = celulas[0]
        super().__init__(
            coluna * TAMANHO_CELULA, linha * TAMANHO_CELULA, TAMANHO_CELULA, TAMANHO_CELULA
        )
        self._celulas: list[tuple[int, int]] = celulas
        self._tempo_restante: float = self.DURACAO

        quadros = Explosao.carregar_quadros()
        horizontal = direcao[0] != 0
        self._animacao_lado: Animacao = Animacao(
            quadros["lado_h" if horizontal else "lado_v"], 0.1
        )
        self._animacao_ponta: Animacao = Animacao(quadros[self.PONTAS[direcao]], 0.1)

    def atualizar(self, dt: float, fase: Fase) -> None:
        self._animacao_lado.atualizar(dt)
        self._animacao_ponta.atualizar(dt)
        self._tempo_restante = max(0.0, self._tempo_restante - dt)
        if self._tempo_restante <= 0:
            self.desativar()

    def desenhar(self, tela: pygame.Surface) -> None:
        for i, (coluna, linha) in enumerate(self._celulas):
            if i == len(self._celulas) - 1:
                animacao = self._animacao_ponta
            else:
                animacao = self._animacao_lado
            quadro = animacao.quadro_atual
            x, y = Colisor.centro_da_celula(coluna, linha)
            tela.blit(quadro, quadro.get_rect(center=(x, y)))