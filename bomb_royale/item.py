from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

from .configuracoes import DURACAO_ITEM, TAMANHO_CELULA
from .entidade import Entidade

from .colisor import Colisor
from .combatente import Combatente
from .som import GerenciadorSom

if TYPE_CHECKING:
    from .fase import Fase

class Item(Entidade):
    TAMANHO = TAMANHO_CELULA // 2

    def __init__(self, coluna: int, linha: int, tipo: str) -> None:
        margem = (TAMANHO_CELULA - self.TAMANHO) // 2
        x = coluna * TAMANHO_CELULA + margem
        y = linha * TAMANHO_CELULA +  margem 
        super().__init__(x, y, self.TAMANHO, self.TAMANHO)
        self._tipo = tipo 
        self._tempo_restante = DURACAO_ITEM

    @property
    def tipo(self) -> str:
        return self._tipo

    def atualizar(self, dt: float, fase: Fase) -> None:
        self._tempo_restante -= dt
        if self._tempo_restante <= 0:
            self.desativar()
            return
        for entidade in fase.entidades:
            if not isinstance(entidade, Combatente) or not entidade.ativo:
                continue
            if Colisor.verificar(self, entidade):
                entidade.coletar_item(self._tipo)
                GerenciadorSom.instancia().tocar("coletar")
                texto = "+1 BOMBA" if self._tipo == "bomba" else "+1 ALCANCE"
                fase.adicionar_texto_flutuante(texto, entidade.x, entidade.y - 30)
                self.desativar()
                break

    def desenhar(self, tela: pygame.Surface) -> None:
        if self._tempo_restante < 3 and int(self._tempo_restante * 6) % 2 == 0:
            return
        if self._tipo == "bomba":
            cor = (240, 90, 60)
        else:
            cor = (255, 210, 60)
        centro = self.retangulo.center
        raio = self.TAMANHO // 2
        pygame.draw.circle(tela, cor, centro, raio)
        pygame.draw.circle(tela, (20, 16, 14), centro, raio, 2)

