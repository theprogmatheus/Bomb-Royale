from __future__ import annotations

import pygame


class TextoFlutuante:
    """Popup de texto pixel-art que sobe e desaparece sobre a arena."""

    _fonte: pygame.font.Font | None = None

    def __init__(
        self,
        texto: str,
        x: float,
        y: float,
        cor: tuple[int, int, int] = (255, 224, 96),
        duracao: float = 1.05,
    ) -> None:
        self.texto: str = texto
        self.x: float = x
        self.y: float = y
        self.cor: tuple[int, int, int] = cor
        self.duracao: float = duracao
        self.tempo_restante: float = duracao

    @classmethod
    def _obter_fonte(cls) -> pygame.font.Font:
        if cls._fonte is None:
            cls._fonte = pygame.font.SysFont("consolas", 15, bold=True)
        return cls._fonte

    @property
    def ativo(self) -> bool:
        return self.tempo_restante > 0

    def atualizar(self, dt: float) -> None:
        self.tempo_restante = max(0.0, self.tempo_restante - dt)
        self.y -= 36.0 * dt

    def desenhar(self, tela: pygame.Surface) -> None:
        if not self.ativo:
            return
        fonte = self._obter_fonte()
        alpha = int(255 * min(1.0, (self.tempo_restante / max(0.01, self.duracao)) * 1.4))
        sombra = fonte.render(self.texto, False, (16, 12, 10))
        principal = fonte.render(self.texto, False, self.cor)
        sombra.set_alpha(alpha)
        principal.set_alpha(alpha)
        rect = principal.get_rect(center=(int(self.x), max(58, int(self.y))))
        rect.clamp_ip(tela.get_rect().inflate(-12, -12))
        tela.blit(sombra, (rect.x + 2, rect.y + 2))
        tela.blit(principal, rect)
