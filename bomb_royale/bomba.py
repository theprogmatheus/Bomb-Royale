from __future__ import annotations

from typing import ClassVar, TYPE_CHECKING

from .entidade import Entidade
from .colisor import Colisor
from .spritesheet import SpriteSheet
from .animacao import Animacao
from .configuracoes import SPRITE_ENTITY_BOMB
from .explosao import Explosao

if TYPE_CHECKING:
    import pygame
    from .arma_bomba import ArmaBomba
    from .combatente import Combatente
    from .fase import Fase


class Bomba(Entidade):

    LARGURA: int = 36
    ALTURA: int = 36

    QUADROS: ClassVar[list[pygame.Surface] | None] = None

    def __init__(
        self,
        arma: ArmaBomba,
        combatente: Combatente,
        fase: Fase,
        x: float,
        y: float,
        delay: float,
    ) -> None:
        super().__init__(x, y, self.LARGURA, self.ALTURA)
        self.__arma: ArmaBomba = arma
        self.__combatente: Combatente = combatente
        self.__fase: Fase = fase
        self.__delay: float = delay
        self.__direcao_x: int = 0
        self.__direcao_y: int = 0
        self.__animacoes: dict[str, Animacao] = {
            "normal": Animacao(self.carregar_quadros()[:3], 0.15),
            "boom": Animacao(self.carregar_quadros()[3:], 0.15)
        }

    def receber_dano(self, quantidade: int) -> None:
        self._explodir()

    def chutar(self, direcao_x: int, direcao_y: int) -> None:
        self.__direcao_x = direcao_x
        self.__direcao_y = direcao_y

    @classmethod
    def carregar_quadros(cls) -> list[pygame.Surface]:
        if (cls.QUADROS is None):
            cls.QUADROS = SpriteSheet(SPRITE_ENTITY_BOMB, 1, 6).obter_linha(0)
        return cls.QUADROS

    @property
    def combatente(self) -> Combatente:
        return self.__combatente

    @property
    def celula(self) -> tuple[int, int]:
        return Colisor.obter_celula_grid(*self.retangulo.center)

    def _explodir(self) -> None:
        if not self.ativo:
            return
        self.desativar()
        self.__fase.remover_entidade(self)
        self.__fase.adicionar_entidade(Explosao(self, self.x, self.y, self.__arma.raio))
        if self.__arma.municao is not None:
            self.__arma.municao += 1

    def _get_tipo(self) -> str:
        tipo = "normal"
        if (self.__delay <= 1.1):
            tipo = "boom"
        return tipo

    def atualizar(self, dt: float, fase: Fase) -> None:
        self.__delay -= dt

        self.__animacoes[self._get_tipo()].atualizar(dt)

        if (self.__delay <= 0):
            self._explodir()

    def desenhar(self, tela: pygame.Surface) -> None:
        quadro = self.__animacoes[self._get_tipo()].quadro_atual
        posicao = quadro.get_rect(midbottom=self.retangulo.midbottom)
        tela.blit(quadro, posicao)
