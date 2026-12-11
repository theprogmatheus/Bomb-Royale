from __future__ import annotations

import math
from typing import ClassVar, TYPE_CHECKING

import pygame

from .colisor import Colisor
from .configuracoes import TAMANHO_CELULA
from .entidade import Entidade

if TYPE_CHECKING:
    from .fase import Fase


class RastroMissil(Entidade):
    """Rastro visual do Míssil da Rússia (fogo + ogiva + faísca se bloqueado pelo muro)."""

    DURACAO: ClassVar[float] = 0.38

    def __init__(
        self,
        celulas: list[tuple[int, int]],
        direcao: tuple[int, int],
        bloqueado_por_muro: bool = False,
        celula_bloqueio: tuple[int, int] | None = None,
    ) -> None:
        origem = celulas[0] if celulas else (celula_bloqueio or (0, 0))
        super().__init__(
            origem[0] * TAMANHO_CELULA,
            origem[1] * TAMANHO_CELULA,
            TAMANHO_CELULA,
            TAMANHO_CELULA,
        )
        self._celulas: list[tuple[int, int]] = celulas
        self._direcao: tuple[int, int] = direcao
        self._bloqueado_por_muro: bool = bloqueado_por_muro
        self._celula_bloqueio: tuple[int, int] | None = celula_bloqueio
        self._tempo_restante: float = self.DURACAO

    @property
    def celulas(self) -> list[tuple[int, int]]:
        return self._celulas

    @property
    def bloqueado_por_muro(self) -> bool:
        return self._bloqueado_por_muro

    def atualizar(self, dt: float, fase: Fase) -> None:
        self._tempo_restante = max(0.0, self._tempo_restante - dt)
        if self._tempo_restante <= 0:
            self.desativar()

    def _desenhar_ogiva(self, tela: pygame.Surface, cx: int, cy: int) -> None:
        dx, dy = self._direcao
        if dx != 0:
            corpo = pygame.Rect(cx - 14, cy - 8, 28, 16)
            pygame.draw.rect(tela, (215, 220, 228), corpo)
            pygame.draw.rect(tela, (28, 24, 24), corpo, 2)
            # Faixa vermelha
            pygame.draw.rect(tela, (210, 42, 42), (cx - 4, cy - 6, 8, 12))
            # Ponta ogiva
            ponta_x = cx + 14 if dx > 0 else cx - 14
            bico_x = cx + 26 if dx > 0 else cx - 26
            pygame.draw.polygon(
                tela,
                (224, 48, 48),
                [(ponta_x, cy - 8), (bico_x, cy), (ponta_x, cy + 8)],
            )
            pygame.draw.polygon(
                tela,
                (28, 24, 24),
                [(ponta_x, cy - 8), (bico_x, cy), (ponta_x, cy + 8)],
                2,
            )
        else:
            corpo = pygame.Rect(cx - 8, cy - 14, 16, 28)
            pygame.draw.rect(tela, (215, 220, 228), corpo)
            pygame.draw.rect(tela, (28, 24, 24), corpo, 2)
            pygame.draw.rect(tela, (210, 42, 42), (cx - 6, cy - 4, 12, 8))
            ponta_y = cy + 14 if dy > 0 else cy - 14
            bico_y = cy + 26 if dy > 0 else cy - 26
            pygame.draw.polygon(
                tela,
                (224, 48, 48),
                [(cx - 8, ponta_y), (cx, bico_y), (cx + 8, ponta_y)],
            )
            pygame.draw.polygon(
                tela,
                (28, 24, 24),
                [(cx - 8, ponta_y), (cx, bico_y), (cx + 8, ponta_y)],
                2,
            )

    def desenhar(self, tela: pygame.Surface) -> None:
        progresso = max(0.0, self._tempo_restante / self.DURACAO)
        espessura_ext = max(6, int(24 * progresso))
        espessura_int = max(3, int(12 * progresso))
        dx, dy = self._direcao

        for i, (coluna, linha) in enumerate(self._celulas):
            cx, cy = Colisor.centro_da_celula(coluna, linha)
            icx, icy = int(cx), int(cy)
            if dx != 0:
                pygame.draw.rect(
                    tela,
                    (224, 64, 34),
                    (coluna * TAMANHO_CELULA, icy - espessura_ext // 2, TAMANHO_CELULA, espessura_ext),
                )
                pygame.draw.rect(
                    tela,
                    (255, 214, 86),
                    (coluna * TAMANHO_CELULA, icy - espessura_int // 2, TAMANHO_CELULA, espessura_int),
                )
            else:
                pygame.draw.rect(
                    tela,
                    (224, 64, 34),
                    (icx - espessura_ext // 2, linha * TAMANHO_CELULA, espessura_ext, TAMANHO_CELULA),
                )
                pygame.draw.rect(
                    tela,
                    (255, 214, 86),
                    (icx - espessura_int // 2, linha * TAMANHO_CELULA, espessura_int, TAMANHO_CELULA),
                )

            if i == len(self._celulas) - 1 and progresso > 0.25:
                self._desenhar_ogiva(tela, icx, icy)

        # Efeito de escudo/faísca quando bloqueado pelo Muro do Trump
        if self._bloqueado_por_muro and self._celula_bloqueio is not None:
            bx, by = Colisor.centro_da_celula(*self._celula_bloqueio)
            ibx, iby = int(bx), int(by)
            raio = int(14 + (1.0 - progresso) * 18)
            pygame.draw.circle(tela, (110, 210, 255), (ibx, iby), raio, 4)
            for ang in range(0, 360, 45):
                rad = math.radians(ang)
                x1 = ibx + int(math.cos(rad) * (raio - 6))
                y1 = iby + int(math.sin(rad) * (raio - 6))
                x2 = ibx + int(math.cos(rad) * (raio + 6))
                y2 = iby + int(math.sin(rad) * (raio + 6))
                pygame.draw.line(tela, (255, 240, 140), (x1, y1), (x2, y2), 2)
