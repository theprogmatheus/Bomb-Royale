from __future__ import annotations

from typing import ClassVar, TYPE_CHECKING

import pygame

from .animacao import Animacao
from .entidade import Entidade
from .configuracoes import SPRITE_ENTITY_EXPLOSION
from .spritesheet_explosao import SpritesheetExplosao
from .colisor import Colisor
from .bloco import Bloco
from .som import GerenciadorSom

if TYPE_CHECKING:
    from .bomba import Bomba
    from .combatente import Combatente
    from .fase import Fase


class Explosao(Entidade):

    LARGURA: int = 36
    ALTURA: int = 36
    QUADROS: ClassVar[dict[str, list[pygame.Surface]] | None] = None

    def __init__(self, bomba: Bomba, x: float, y: float, raio: int) -> None:
        super().__init__(x, y, self.LARGURA, self.ALTURA)
        self.__bomba: Bomba = bomba
        self.__raio: int = raio
        self.__celulas: list[tuple[int, int, str, int]] = [] # (coluna, linha, tipo, angulo)
        self.__lifetime: float = 0.4

        quadros = self.carregar_quadros()
        self.__animacoes: dict[tuple[str, int], Animacao] = {
            ("centro", -1): Animacao(quadros["centro"], 0.1),
            ("lado", 0): Animacao(quadros["lado_h"], 0.1),
            ("lado", 1): Animacao(quadros["lado_v"], 0.1),
            ("lado", 2): Animacao(quadros["lado_h"], 0.1),
            ("lado", 3): Animacao(quadros["lado_v"], 0.1),
            ("ponta", 0): Animacao(quadros["ponta_esq"], 0.1),
            ("ponta", 1): Animacao(quadros["ponta_cima"], 0.1),
            ("ponta", 2): Animacao(quadros["ponta_dir"], 0.1),
            ("ponta", 3): Animacao(quadros["ponta_baixo"], 0.1),
        }

    @classmethod
    def carregar_quadros(cls) -> dict[str, list[pygame.Surface]]:
        if (cls.QUADROS is None):

            sprite_sheet = SpritesheetExplosao(SPRITE_ENTITY_EXPLOSION, 3, 4)
            quadros_lado = sprite_sheet.obter_linha(1)
            quadros_ponta = sprite_sheet.obter_linha(2)

            cls.QUADROS = {
                "centro": sprite_sheet.obter_linha(0),
                "lado_h": quadros_lado,
                "lado_v": [],
                "ponta_esq": [],
                "ponta_cima": [],
                "ponta_dir": [],
                "ponta_baixo": []
            }

            cls.QUADROS["lado_v"] = [pygame.transform.rotate(quadro, 90) for quadro in quadros_lado]
            cls.QUADROS["ponta_esq"] = [pygame.transform.rotate(quadro, 180) for quadro in quadros_ponta]
            cls.QUADROS["ponta_cima"] = [pygame.transform.rotate(quadro, 90) for quadro in quadros_ponta]
            cls.QUADROS["ponta_dir"] = [pygame.transform.rotate(quadro, 0) for quadro in quadros_ponta]
            cls.QUADROS["ponta_baixo"] = [pygame.transform.rotate(quadro, 270) for quadro in quadros_ponta]

        return cls.QUADROS

    def __checar_lifetime(self, dt: float, fase: Fase) -> None:
        self.__lifetime -= dt
        if (self.__lifetime <= 0):
            fase.remover_entidade(self)

    def atualizar(self, dt: float, fase: Fase) -> None:
        if (not self.__celulas):
            origem_coluna, origem_linha = Colisor.obter_celula_grid(self.x, self.y)
            self.__celulas.append((origem_coluna, origem_linha, "centro", -1))

            # Set de entidades que foram pego no raio da explosão...
            entidades = set(fase.obter_entidades(origem_coluna, origem_linha))
            for direcao in range(4): # 0 = esquerda, 1 = cima, 2 = direita, 3 = baixo
                for i in range(1, self.__raio + 1):
                    coluna, linha = self.__calcular_direcao(origem_coluna, origem_linha, direcao, i)
                    if (fase.mapa.eh_parede(coluna, linha)):
                        # Corrige o anterior para ponta se não for o centro
                        if (i > 1):
                            self.__celulas[-1] = (self.__celulas[-1][0], self.__celulas[-1][1], "ponta", self.__celulas[-1][3])
                        break

                    entidades_celula = fase.obter_entidades(coluna, linha)
                    entidades.update(entidades_celula)

                    tem_bloco_destrutivel = any(
                        isinstance(e, Bloco) and e.destrutivel for e in entidades_celula
                    )
                    if tem_bloco_destrutivel:
                        self.__celulas.append((coluna, linha, "ponta", direcao))
                        break

                    tipo = "lado"
                    if i == self.__raio:
                        tipo = "ponta"
                    self.__celulas.append((coluna, linha, tipo, direcao))

            autor: Combatente | None = getattr(self.__bomba, "combatente", None)
            for entidade in entidades:
                receber_dano = getattr(entidade, "receber_dano", None)
                if not entidade.ativo or not callable(receber_dano):
                    continue
                receber_dano(1)
                if autor is None or entidade is autor:
                    continue
                if isinstance(entidade, Bloco) and entidade.destrutivel:
                    autor.pontuacao += 10
                elif hasattr(entidade, "vida"):
                    autor.pontuacao += 50
                    if not entidade.ativo:
                        autor.pontuacao += 100
                        GerenciadorSom.instancia().tocar_fala(autor.id_presidente, "vitoria")

        for celula in self.__celulas:
            coluna, linha, tipo, direcao = celula
            animacao = self.__animacoes[(tipo, direcao)]
            animacao.atualizar(dt)

        self.__checar_lifetime(dt, fase)

    def __calcular_direcao(self, coluna: int, linha: int, direcao: int, i: int) -> tuple[int, int]:
        if direcao == 0:  # esquerda
            return coluna - i, linha
        elif direcao == 1:  # cima
            return coluna, linha - i
        elif direcao == 2:  # direita
            return coluna + i, linha
        elif direcao == 3:  # baixo
            return coluna, linha + i
        raise ValueError(f"Direção inválida: {direcao}")

    def desenhar(self, tela: pygame.Surface) -> None:
        for celula in self.__celulas:
            coluna, linha, tipo, direcao = celula
            animacao = self.__animacoes[(tipo, direcao)]
            quadro = animacao.quadro_atual
            x, y = Colisor.centro_da_celula(coluna, linha)
            posicao = quadro.get_rect(center=(x, y))
            tela.blit(quadro, posicao)
