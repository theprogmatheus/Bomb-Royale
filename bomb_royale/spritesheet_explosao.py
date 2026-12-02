from __future__ import annotations

from typing import TYPE_CHECKING

from .spritesheet import SpriteSheet

if TYPE_CHECKING:
    import pygame


class SpritesheetExplosao(SpriteSheet):

    def _calcular_posicao(self, recorte: pygame.Surface, quadro: pygame.Surface) -> pygame.Rect:
        return recorte.get_rect(center=quadro.get_rect().center)
