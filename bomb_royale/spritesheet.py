from __future__ import annotations

from pathlib import Path
from typing import ClassVar

import pygame

from .configuracoes import (
    ALTURA_SPRITE,
    AREA_MINIMA_RUIDO,
    COLUNAS_SPRITE,
    LINHAS_SPRITE,
    TOLERANCIA_FUNDO,
)


class SpriteSheet:
    _CACHE: ClassVar[dict[tuple[str, int, int], list[list[pygame.Surface]]]] = {}

    def __init__(
        self,
        caminho: str | Path,
        linhas: int = LINHAS_SPRITE,
        colunas: int = COLUNAS_SPRITE,
    ) -> None:
        self._linhas: int = linhas
        self._colunas: int = colunas
        chave = (str(Path(caminho).resolve()), linhas, colunas)
        if chave in self._CACHE:
            self._quadros: list[list[pygame.Surface]] = self._CACHE[chave]
            return

        imagem = pygame.image.load(caminho).convert_alpha()
        mascara_personagem = self._remover_fundo(imagem)
        regioes = self._encontrar_regioes(mascara_personagem, imagem.get_size())
        if len(regioes) == self._linhas * self._colunas:
            quadros = self._recortar_quadros(imagem, regioes)
        else:
            quadros = self._recortar_por_grade(imagem, mascara_personagem)
        self._CACHE[chave] = quadros
        self._quadros = quadros

    def obter_linha(self, linha: int) -> list[pygame.Surface]:
        return self._quadros[linha]

    @staticmethod
    def espelhar(quadros: list[pygame.Surface]) -> list[pygame.Surface]:
        return [pygame.transform.flip(quadro, True, False) for quadro in quadros]

    def _remover_fundo(self, imagem: pygame.Surface) -> pygame.Mask:
        cor_fundo = imagem.get_at((0, 0))
        if cor_fundo.a < 20:
            return pygame.mask.from_surface(imagem, threshold=20)
        tolerancia = (TOLERANCIA_FUNDO, TOLERANCIA_FUNDO, TOLERANCIA_FUNDO, 255)
        pixels_parecidos = pygame.mask.from_threshold(imagem, cor_fundo, tolerancia)
        # Limpa fundo conectado a partir dos quatro cantos
        largura, altura = imagem.get_size()
        mascara_fundo = pygame.Mask((largura, altura), fill=False)
        for canto in ((0, 0), (largura - 1, 0), (0, altura - 1), (largura - 1, altura - 1)):
            if pixels_parecidos.get_at(canto):
                comp = pixels_parecidos.connected_component(canto)
                mascara_fundo.draw(comp, (0, 0))
        mascara_fundo.to_surface(imagem, setcolor=(0, 0, 0, 0), unsetcolor=None)
        mascara_fundo.invert()
        return mascara_fundo

    def _encontrar_regioes(
        self, mascara_personagem: pygame.Mask, tamanho_imagem: tuple[int, int]
    ) -> dict[tuple[int, int], pygame.Rect]:
        largura, altura = tamanho_imagem
        regioes: dict[tuple[int, int], pygame.Rect] = {}
        for area in mascara_personagem.get_bounding_rects():
            if area.width * area.height < AREA_MINIMA_RUIDO:
                continue
            linha = min(self._linhas - 1, area.centery * self._linhas // altura)
            coluna = min(self._colunas - 1, area.centerx * self._colunas // largura)
            if (linha, coluna) in regioes:
                regioes[(linha, coluna)] = regioes[(linha, coluna)].union(area)
            else:
                regioes[(linha, coluna)] = area
        return regioes

    def _calcular_posicao(self, recorte: pygame.Surface, quadro: pygame.Surface) -> pygame.Rect:
        return recorte.get_rect(midbottom=quadro.get_rect().midbottom)

    def _recortar_quadros(
        self, imagem: pygame.Surface, regioes: dict[tuple[int, int], pygame.Rect]
    ) -> list[list[pygame.Surface]]:
        maior_largura = max(area.width for area in regioes.values())
        maior_altura = max(area.height for area in regioes.values())
        escala = ALTURA_SPRITE / max(1, maior_altura)
        largura_final = max(1, int(maior_largura * escala))

        quadros: list[list[pygame.Surface]] = []
        for linha in range(self._linhas):
            quadros_da_linha: list[pygame.Surface] = []
            for coluna in range(self._colunas):
                area = regioes[(linha, coluna)]
                recorte = imagem.subsurface(area)
                nova_largura = max(1, int(area.width * escala))
                nova_altura = max(1, int(area.height * escala))
                recorte = pygame.transform.smoothscale(recorte, (nova_largura, nova_altura))
                quadro = pygame.Surface((largura_final, ALTURA_SPRITE), pygame.SRCALPHA)
                posicao = self._calcular_posicao(recorte, quadro)
                quadro.blit(recorte, posicao)
                quadros_da_linha.append(quadro)
            quadros.append(quadros_da_linha)
        return quadros

    def _recortar_por_grade(
        self, imagem: pygame.Surface, mascara_personagem: pygame.Mask
    ) -> list[list[pygame.Surface]]:
        """Fallback robusto: recorta em grade uniforme e centraliza o conteúdo de cada célula."""
        largura, altura = imagem.get_size()
        cel_w = largura / self._colunas
        cel_h = altura / self._linhas

        regioes: dict[tuple[int, int], pygame.Rect] = {}
        for linha in range(self._linhas):
            for coluna in range(self._colunas):
                x0 = int(round(coluna * cel_w))
                y0 = int(round(linha * cel_h))
                x1 = int(round((coluna + 1) * cel_w))
                y1 = int(round((linha + 1) * cel_h))
                sub = imagem.subsurface(pygame.Rect(x0, y0, max(1, x1 - x0), max(1, y1 - y0)))
                bounds = sub.get_bounding_rect(min_alpha=20)
                if bounds.width > 4 and bounds.height > 4:
                    regioes[(linha, coluna)] = pygame.Rect(
                        x0 + bounds.x, y0 + bounds.y, bounds.width, bounds.height
                    )
                else:
                    regioes[(linha, coluna)] = pygame.Rect(x0, y0, max(1, x1 - x0), max(1, y1 - y0))
        return self._recortar_quadros(imagem, regioes)
