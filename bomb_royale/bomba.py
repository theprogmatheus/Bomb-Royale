from __future__ import annotations

from typing import ClassVar, TYPE_CHECKING

from .entidade import Entidade
from .colisor import Colisor
from .spritesheet import SpriteSheet
from .animacao import Animacao
from .configuracoes import SPRITE_ENTITY_BOMB, VELOCIDADE_BOMBA_CHUTADA
from .explosao import Explosao
from .som import GerenciadorSom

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

    @classmethod
    def carregar_quadros(cls) -> list[pygame.Surface]:
        if (cls.QUADROS is None):
            cls.QUADROS = SpriteSheet(SPRITE_ENTITY_BOMB, 1, 6).obter_linha(0)
        return cls.QUADROS

    @property
    def combatente(self) -> Combatente:
        return self.__combatente

    @property
    def raio(self) -> int:
        return self.__arma.raio

    @property
    def celula(self) -> tuple[int, int]:
        return Colisor.obter_celula_grid(*self.retangulo.center)

    @property
    def deslizando(self) -> bool:
        return self.__direcao_x != 0 or self.__direcao_y != 0

    def chutar(self, direcao_x: int, direcao_y: int) -> None:
        """Faz a bomba deslizar em linha reta até o primeiro obstáculo sólido.

        Aceita (1, 0), (-1, 0), (0, 1) ou (0, -1). (0, 0) é ignorado, assim
        como um chute numa bomba que já está deslizando.
        """
        if direcao_x == 0 and direcao_y == 0:
            return
        if abs(direcao_x) + abs(direcao_y) != 1:
            raise ValueError("O chute deve ser em linha reta: (±1, 0) ou (0, ±1).")
        if self.deslizando:
            return
        self.__direcao_x = direcao_x
        self.__direcao_y = direcao_y

    def _centralizar_na_celula(self) -> None:
        coluna, linha = self.celula
        self.x, self.y = self.__fase.posicao_na_celula(
            coluna, linha, self.LARGURA, self.ALTURA
        )

    def _parar_deslize(self) -> None:
        self.__direcao_x = 0
        self.__direcao_y = 0
        self._centralizar_na_celula()

    def _deslizar(self, dt: float) -> None:
        passo = VELOCIDADE_BOMBA_CHUTADA * dt
        origem_x, origem_y = self.x, self.y
        self.x += self.__direcao_x * passo
        self.y += self.__direcao_y * passo
        if self.__fase.colide_com_obstaculo(self, ignorar=[self]):
            # Ao encostar no obstáculo, o centro ainda está na última casa livre.
            self.x, self.y = origem_x, origem_y
            self._parar_deslize()

    def _explodir(self) -> None:
        if not self.ativo:
            return
        self._centralizar_na_celula()
        self.__direcao_x = 0
        self.__direcao_y = 0
        self.desativar()
        self.__fase.remover_entidade(self)
        self.__fase.adicionar_entidade(Explosao(self, self.x, self.y, self.__arma.raio))
        self.__fase.tremer(3.5, 0.14)
        GerenciadorSom.instancia().tocar("explosao")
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
        elif self.deslizando:
            self._deslizar(dt)

    def desenhar(self, tela: pygame.Surface) -> None:
        quadro = self.__animacoes[self._get_tipo()].quadro_atual
        posicao = quadro.get_rect(midbottom=self.retangulo.midbottom)
        tela.blit(quadro, posicao)
