from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

from .combatente import Combatente
from .configuracoes import COOLDOWN_HABILIDADE_KICKER, SPRITE_JOGADOR, VELOCIDADE_JOGADOR

if TYPE_CHECKING:
    from .fase import Fase


class Jogador(Combatente):
    def __init__(self, x: float, y: float, nome: str = "Jogador") -> None:
        super().__init__(nome, x, y, VELOCIDADE_JOGADOR, SPRITE_JOGADOR)
        self._direcao_x: int = 0
        self._direcao_y: int = 0
        self._tempo_recarga_habilidade: float = 0.0

    @property
    def habilidade_pronta(self) -> bool:
        return self._tempo_recarga_habilidade <= 0

    def processar_input(self, fase: Fase) -> None:
        teclas = pygame.key.get_pressed()
        self._direcao_x = 0
        self._direcao_y = 0

        if teclas[pygame.K_a] or teclas[pygame.K_LEFT]:
            self._direcao_x = -1

        if teclas[pygame.K_d] or teclas[pygame.K_RIGHT]:
            self._direcao_x = 1

        if teclas[pygame.K_w] or teclas[pygame.K_UP]:
            self._direcao_y = -1

        if teclas[pygame.K_s] or teclas[pygame.K_DOWN]:
            self._direcao_y = 1

        if teclas[pygame.K_SPACE]:
            self.arma.disparar(self, fase)

        if teclas[pygame.K_e]:
            self.usar_habilidade(fase)

    def usar_habilidade(self, fase: Fase) -> None:
        """Habilidade do jogador (Kicker): chuta a bomba da célula à frente.

        A bomba desliza em linha reta até o primeiro obstáculo sólido. O
        cooldown só começa se houver uma bomba parada para chutar.
        """
        if not self.habilidade_pronta:
            return
        direcao_x, direcao_y = self.direcao_olhando
        coluna, linha = self.celula
        alvo = (coluna + direcao_x, linha + direcao_y)
        for bomba in fase.bombas:
            if bomba.celula == alvo and not bomba.deslizando:
                bomba.chutar(direcao_x, direcao_y)
                self._tempo_recarga_habilidade = COOLDOWN_HABILIDADE_KICKER
                return

    def atualizar(self, dt: float, fase: Fase) -> None:
        self._tempo_recarga_habilidade = max(0.0, self._tempo_recarga_habilidade - dt)
        self.processar_input(fase)
        self._atualizar_arma(dt)
        self.mover(self._direcao_x, self._direcao_y, dt, fase)
        self._atualizar_animacao(dt)
