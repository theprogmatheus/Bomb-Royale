from __future__ import annotations

import random
from enum import Enum
from pathlib import Path
from typing import ClassVar

import pygame

from .configuracoes import (
    COLUNAS,
    COR_MAPA_DESTRUTIVEL,
    COR_MAPA_LIVRE,
    COR_MAPA_PAREDE,
    LINHAS,
    MIN_CELULAS_SPAWN,
    PASTA_MAPAS,
)
from .navegacao import Celula, Navegacao


class TipoCelula(Enum):
    PAREDE = "parede"
    DESTRUTIVEL = "destrutivel"
    LIVRE = "livre"


class MapaInvalidoError(ValueError):
    """O layout do mapa não respeita as regras da arena."""


class Mapa:
    """Layout fixo da arena: um bitmap com um pixel por célula.

    Preto = parede, cinza = bloco destrutível, branco = chão livre. Os quatro
    cantos jogáveis são os pontos de nascimento (jogador + 3 bots).
    """

    PALETA: ClassVar[dict[tuple[int, int, int], TipoCelula]] = {
        COR_MAPA_PAREDE: TipoCelula.PAREDE,
        COR_MAPA_DESTRUTIVEL: TipoCelula.DESTRUTIVEL,
        COR_MAPA_LIVRE: TipoCelula.LIVRE,
    }

    def __init__(self, celulas: list[list[TipoCelula]], nome: str = "mapa") -> None:
        self._nome: str = nome
        self._celulas: list[list[TipoCelula]] = [list(linha) for linha in celulas]
        self._validar()

    # --- criação ---------------------------------------------------------

    @classmethod
    def carregar(cls, caminho: str | Path) -> Mapa:
        caminho = Path(caminho)
        try:
            imagem = pygame.image.load(str(caminho))
        except pygame.error as erro:
            raise MapaInvalidoError(f"{caminho.name}: não foi possível ler a imagem ({erro}).") from erro
        largura, altura = imagem.get_size()
        celulas: list[list[TipoCelula]] = []
        for linha in range(altura):
            linha_celulas: list[TipoCelula] = []
            for coluna in range(largura):
                cor = tuple(imagem.get_at((coluna, linha)))[:3]
                tipo = cls.PALETA.get((cor[0], cor[1], cor[2]))
                if tipo is None:
                    raise MapaInvalidoError(
                        f"{caminho.name}: cor {cor} desconhecida na célula (coluna {coluna}, linha {linha})."
                    )
                linha_celulas.append(tipo)
            celulas.append(linha_celulas)
        return cls(celulas, nome=caminho.stem)

    @classmethod
    def listar(cls, pasta: Path = PASTA_MAPAS) -> list[Path]:
        return sorted(pasta.glob("*.png"))

    @classmethod
    def sortear(cls, pasta: Path = PASTA_MAPAS) -> Mapa:
        arquivos = cls.listar(pasta)
        if not arquivos:
            raise MapaInvalidoError(f"Nenhum mapa .png encontrado em {pasta}.")
        return cls.carregar(random.choice(arquivos))

    # --- validação -------------------------------------------------------

    def _validar(self) -> None:
        if len(self._celulas) != LINHAS or any(len(linha) != COLUNAS for linha in self._celulas):
            altura = len(self._celulas)
            largura = len(self._celulas[0]) if self._celulas else 0
            raise MapaInvalidoError(
                f"{self._nome}: o mapa deve ter {COLUNAS}x{LINHAS} células, mas tem {largura}x{altura}."
            )
        for coluna in range(COLUNAS):
            for linha in range(LINHAS):
                borda = coluna in (0, COLUNAS - 1) or linha in (0, LINHAS - 1)
                if borda and self._celulas[linha][coluna] is not TipoCelula.PAREDE:
                    raise MapaInvalidoError(
                        f"{self._nome}: a borda deve ser parede (coluna {coluna}, linha {linha})."
                    )
        bloqueadas = {
            (coluna, linha)
            for linha in range(LINHAS)
            for coluna in range(COLUNAS)
            if self._celulas[linha][coluna] is not TipoCelula.LIVRE
        }
        for coluna, linha in self.spawns:
            if (coluna, linha) in bloqueadas:
                raise MapaInvalidoError(
                    f"{self._nome}: o canto de nascimento (coluna {coluna}, linha {linha}) deve estar livre."
                )
            livres = Navegacao.contar_alcancaveis((coluna, linha), bloqueadas, MIN_CELULAS_SPAWN)
            if livres < MIN_CELULAS_SPAWN:
                raise MapaInvalidoError(
                    f"{self._nome}: o canto (coluna {coluna}, linha {linha}) precisa de pelo menos "
                    f"{MIN_CELULAS_SPAWN} células livres ligadas, mas tem {livres}."
                )
        if self.centro in bloqueadas:
            raise MapaInvalidoError(f"{self._nome}: o centro {self.centro} deve estar livre (nasce o canhão).")

    # --- consulta --------------------------------------------------------

    @property
    def nome(self) -> str:
        return self._nome

    @property
    def spawns(self) -> list[Celula]:
        """Os quatro cantos jogáveis: superior esquerdo, superior direito, inferior esquerdo, inferior direito."""
        return [
            (1, 1),
            (COLUNAS - 2, 1),
            (1, LINHAS - 2),
            (COLUNAS - 2, LINHAS - 2),
        ]

    @property
    def centro(self) -> Celula:
        return COLUNAS // 2, LINHAS // 2

    def tipo(self, coluna: int, linha: int) -> TipoCelula:
        """Tipo da célula; fora da grade conta como parede."""
        if 0 <= coluna < COLUNAS and 0 <= linha < LINHAS:
            return self._celulas[linha][coluna]
        return TipoCelula.PAREDE

    def eh_parede(self, coluna: int, linha: int) -> bool:
        """Parede indestrutível (a explosão para aqui)."""
        return self.tipo(coluna, linha) is TipoCelula.PAREDE
