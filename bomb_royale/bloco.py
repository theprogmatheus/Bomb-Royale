from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

from .configuracoes import (
    COR_BLOCO,
    COR_BLOCO_DESTRUTIVEL,
    COR_BLOCO_DESTRUTIVEL_BORDA,
    COR_BLOCO_DESTRUTIVEL_DESTAQUE,
    TAMANHO_CELULA,
)
from .entidade import Entidade

if TYPE_CHECKING:
    from .fase import Fase


class Bloco(Entidade):
    def __init__(
        self,
        x: float,
        y: float,
        destrutivel: bool = False,
        estilo: str = "padrao",
    ) -> None:
        super().__init__(x, y, TAMANHO_CELULA, TAMANHO_CELULA)
        self._destrutivel: bool = destrutivel
        self._estilo: str = estilo

    @property
    def destrutivel(self) -> bool:
        return self._destrutivel

    @property
    def estilo(self) -> str:
        return self._estilo

    @property
    def eh_muro_trump(self) -> bool:
        return self._estilo == "muro_trump"

    def destruir(self) -> None:
        if self._destrutivel:
            self.desativar()

    def receber_dano(self, quantidade: int) -> None:
        if quantidade > 0:
            self.destruir()

    def atualizar(self, dt: float, fase: Fase) -> None:
        pass

    def _desenhar_parede_pedra(self, tela: pygame.Surface, rect: pygame.Rect) -> None:
        # Parede de pedra 16-bit com chanfro e rejunte
        pygame.draw.rect(tela, COR_BLOCO, rect)
        pygame.draw.line(tela, (132, 134, 146), rect.topleft, (rect.right - 2, rect.top), 3)
        pygame.draw.line(tela, (132, 134, 146), rect.topleft, (rect.left, rect.bottom - 2), 3)
        pygame.draw.line(tela, (56, 58, 66), (rect.left, rect.bottom - 2), (rect.right - 1, rect.bottom - 2), 3)
        pygame.draw.line(tela, (56, 58, 66), (rect.right - 2, rect.top), (rect.right - 2, rect.bottom - 1), 3)
        meio_y = rect.top + rect.height // 2
        pygame.draw.line(tela, (64, 66, 74), (rect.left + 3, meio_y), (rect.right - 4, meio_y), 2)
        pygame.draw.line(tela, (64, 66, 74), (rect.centerx, rect.top + 3), (rect.centerx, meio_y), 2)
        pygame.draw.line(tela, (64, 66, 74), (rect.left + rect.width // 4, meio_y), (rect.left + rect.width // 4, rect.bottom - 4), 2)
        pygame.draw.line(tela, (64, 66, 74), (rect.right - rect.width // 4, meio_y), (rect.right - rect.width // 4, rect.bottom - 4), 2)
        pygame.draw.rect(tela, (32, 32, 38), rect, 2)

    def _desenhar_parede_coliseu(self, tela: pygame.Surface, rect: pygame.Rect) -> None:
        # Mármore romano clássico com frisos e moldura talhada
        pygame.draw.rect(tela, (218, 208, 186), rect)
        pygame.draw.line(tela, (244, 238, 222), rect.topleft, (rect.right - 2, rect.top), 3)
        pygame.draw.line(tela, (244, 238, 222), rect.topleft, (rect.left, rect.bottom - 2), 3)
        pygame.draw.line(tela, (148, 134, 112), (rect.left, rect.bottom - 2), (rect.right - 1, rect.bottom - 2), 3)
        pygame.draw.line(tela, (148, 134, 112), (rect.right - 2, rect.top), (rect.right - 2, rect.bottom - 1), 3)
        interno = rect.inflate(-14, -14)
        pygame.draw.rect(tela, (204, 192, 168), interno)
        pygame.draw.rect(tela, (158, 144, 120), interno, 2)
        # Caneluras clássicas no centro da coluna
        for offset_x in (-10, 0, 10):
            x = rect.centerx + offset_x
            pygame.draw.line(tela, (164, 150, 128), (x, interno.top + 4), (x, interno.bottom - 4), 2)
            pygame.draw.line(tela, (236, 228, 210), (x + 2, interno.top + 4), (x + 2, interno.bottom - 4), 1)
        pygame.draw.rect(tela, (64, 52, 40), rect, 2)

    def _desenhar_parede_corredores(self, tela: pygame.Surface, rect: pygame.Rect) -> None:
        # Concreto urbano escuro com placa metálica e rebites
        pygame.draw.rect(tela, (76, 84, 100), rect)
        pygame.draw.line(tela, (122, 132, 152), rect.topleft, (rect.right - 2, rect.top), 3)
        pygame.draw.line(tela, (122, 132, 152), rect.topleft, (rect.left, rect.bottom - 2), 3)
        pygame.draw.line(tela, (42, 48, 60), (rect.left, rect.bottom - 2), (rect.right - 1, rect.bottom - 2), 3)
        pygame.draw.line(tela, (42, 48, 60), (rect.right - 2, rect.top), (rect.right - 2, rect.bottom - 1), 3)
        placa = rect.inflate(-12, -12)
        pygame.draw.rect(tela, (64, 72, 86), placa)
        pygame.draw.rect(tela, (46, 52, 64), placa, 2)
        pygame.draw.line(tela, (98, 108, 126), (placa.left + 2, placa.centery), (placa.right - 3, placa.centery), 2)
        for rx in (rect.left + 8, rect.right - 10):
            for ry in (rect.top + 8, rect.bottom - 10):
                pygame.draw.rect(tela, (148, 158, 176), (rx, ry, 3, 3))
        pygame.draw.rect(tela, (24, 28, 36), rect, 2)

    def _desenhar_parede_fortaleza(self, tela: pygame.Surface, rect: pygame.Rect) -> None:
        # Aço blindado ártico azul-petróleo escuro com geada no topo e rebites
        pygame.draw.rect(tela, (48, 76, 96), rect)
        pygame.draw.line(tela, (124, 174, 202), rect.topleft, (rect.right - 2, rect.top), 3)
        pygame.draw.line(tela, (92, 136, 164), rect.topleft, (rect.left, rect.bottom - 2), 3)
        pygame.draw.line(tela, (24, 42, 58), (rect.left, rect.bottom - 2), (rect.right - 1, rect.bottom - 2), 3)
        pygame.draw.line(tela, (24, 42, 58), (rect.right - 2, rect.top), (rect.right - 2, rect.bottom - 1), 3)
        # Chapa interna blindada
        chapa = rect.inflate(-14, -14)
        pygame.draw.rect(tela, (38, 62, 80), chapa)
        pygame.draw.rect(tela, (76, 114, 138), chapa, 2)
        # Rebites metálicos
        for rx in (rect.left + 8, rect.right - 11):
            for ry in (rect.top + 8, rect.bottom - 11):
                pygame.draw.rect(tela, (166, 212, 232), (rx, ry, 3, 3))
        # Detalhe sutil de neve/geada na borda superior
        pygame.draw.rect(tela, (214, 238, 250), (rect.left + 6, rect.top + 3, 16, 4))
        pygame.draw.rect(tela, (214, 238, 250), (rect.right - 20, rect.top + 3, 12, 3))
        pygame.draw.rect(tela, (18, 30, 42), rect, 2)

    def _desenhar_parede_ruinas(self, tela: pygame.Surface, rect: pygame.Rect) -> None:
        # Pedra talhada antiga de templo com entalhe e musgo verde
        pygame.draw.rect(tela, (78, 86, 76), rect)
        pygame.draw.line(tela, (114, 124, 110), rect.topleft, (rect.right - 2, rect.top), 3)
        pygame.draw.line(tela, (114, 124, 110), rect.topleft, (rect.left, rect.bottom - 2), 3)
        pygame.draw.line(tela, (44, 50, 44), (rect.left, rect.bottom - 2), (rect.right - 1, rect.bottom - 2), 3)
        pygame.draw.line(tela, (44, 50, 44), (rect.right - 2, rect.top), (rect.right - 2, rect.bottom - 1), 3)
        # Glifo esculpido no centro
        glifo = rect.inflate(-18, -18)
        pygame.draw.rect(tela, (56, 62, 54), glifo, 2)
        nucleo = rect.inflate(-32, -32)
        pygame.draw.rect(tela, (94, 104, 90), nucleo)
        pygame.draw.rect(tela, (48, 54, 46), nucleo, 2)
        # Tufos de musgo pixel-art nos cantos
        pygame.draw.rect(tela, (62, 118, 54), (rect.left + 3, rect.top + 3, 14, 7))
        pygame.draw.rect(tela, (94, 158, 74), (rect.left + 5, rect.top + 4, 8, 4))
        pygame.draw.rect(tela, (62, 118, 54), (rect.left + 3, rect.top + 10, 7, 6))
        pygame.draw.rect(tela, (62, 118, 54), (rect.right - 15, rect.bottom - 10, 12, 7))
        pygame.draw.rect(tela, (94, 158, 74), (rect.right - 12, rect.bottom - 8, 6, 3))
        pygame.draw.rect(tela, (28, 34, 28), rect, 2)

    def _desenhar_parede_fabrica(self, tela: pygame.Surface, rect: pygame.Rect) -> None:
        # Aço pesado industrial com faixa de alerta amarelo/preto
        pygame.draw.rect(tela, (64, 68, 76), rect)
        pygame.draw.line(tela, (110, 116, 128), rect.topleft, (rect.right - 2, rect.top), 3)
        pygame.draw.line(tela, (110, 116, 128), rect.topleft, (rect.left, rect.bottom - 2), 3)
        pygame.draw.line(tela, (36, 38, 44), (rect.left, rect.bottom - 2), (rect.right - 1, rect.bottom - 2), 3)
        pygame.draw.line(tela, (36, 38, 44), (rect.right - 2, rect.top), (rect.right - 2, rect.bottom - 1), 3)
        # Faixa de segurança industrial no topo
        faixa = pygame.Rect(rect.left + 3, rect.top + 3, rect.width - 6, 8)
        pygame.draw.rect(tela, (230, 186, 42), faixa)
        for sx in range(faixa.left, faixa.right, 10):
            pygame.draw.polygon(
                tela,
                (34, 34, 38),
                [
                    (sx, faixa.bottom),
                    (min(sx + 5, faixa.right), faixa.bottom),
                    (min(sx + 9, faixa.right), faixa.top),
                    (min(sx + 4, faixa.right), faixa.top),
                ],
            )
        # Chapa metálica inferior com parafusos
        corpo = pygame.Rect(rect.left + 7, rect.top + 15, rect.width - 14, rect.height - 22)
        pygame.draw.rect(tela, (52, 56, 64), corpo)
        pygame.draw.rect(tela, (88, 94, 104), corpo, 2)
        for rx in (corpo.left + 4, corpo.right - 7):
            for ry in (corpo.top + 4, corpo.bottom - 7):
                pygame.draw.rect(tela, (152, 158, 170), (rx, ry, 3, 3))
        pygame.draw.rect(tela, (24, 26, 30), rect, 2)

    def _desenhar_destrutivel_padrao(self, tela: pygame.Surface, rect: pygame.Rect) -> None:
        # Caixote/tijolo rústico destrutível (16-bit)
        pygame.draw.rect(tela, COR_BLOCO_DESTRUTIVEL, rect)
        pygame.draw.line(tela, COR_BLOCO_DESTRUTIVEL_DESTAQUE, rect.topleft, (rect.right - 2, rect.top), 3)
        pygame.draw.line(tela, COR_BLOCO_DESTRUTIVEL_DESTAQUE, rect.topleft, (rect.left, rect.bottom - 2), 3)
        pygame.draw.line(tela, COR_BLOCO_DESTRUTIVEL_BORDA, (rect.left, rect.bottom - 2), (rect.right - 1, rect.bottom - 2), 3)
        pygame.draw.line(tela, COR_BLOCO_DESTRUTIVEL_BORDA, (rect.right - 2, rect.top), (rect.right - 2, rect.bottom - 1), 3)
        pygame.draw.rect(tela, (42, 26, 16), rect, 2)
        interno = rect.inflate(-14, -14)
        pygame.draw.rect(tela, COR_BLOCO_DESTRUTIVEL_BORDA, interno, 2)
        pygame.draw.line(tela, COR_BLOCO_DESTRUTIVEL_BORDA, interno.topleft, interno.bottomright, 2)

    def _desenhar_destrutivel_coliseu(self, tela: pygame.Surface, rect: pygame.Rect) -> None:
        # Bloco de terracota/arenito rachado
        pygame.draw.rect(tela, (186, 98, 62), rect)
        pygame.draw.line(tela, (222, 136, 96), rect.topleft, (rect.right - 2, rect.top), 3)
        pygame.draw.line(tela, (222, 136, 96), rect.topleft, (rect.left, rect.bottom - 2), 3)
        pygame.draw.line(tela, (118, 56, 34), (rect.left, rect.bottom - 2), (rect.right - 1, rect.bottom - 2), 3)
        pygame.draw.line(tela, (118, 56, 34), (rect.right - 2, rect.top), (rect.right - 2, rect.bottom - 1), 3)
        # Fiadas de arenito
        y1 = rect.top + 19
        y2 = rect.top + 37
        pygame.draw.line(tela, (124, 62, 38), (rect.left + 3, y1), (rect.right - 4, y1), 2)
        pygame.draw.line(tela, (124, 62, 38), (rect.left + 3, y2), (rect.right - 4, y2), 2)
        pygame.draw.line(tela, (124, 62, 38), (rect.centerx, rect.top + 3), (rect.centerx, y1), 2)
        pygame.draw.line(tela, (124, 62, 38), (rect.left + 16, y1), (rect.left + 16, y2), 2)
        pygame.draw.line(tela, (124, 62, 38), (rect.right - 16, y2), (rect.right - 16, rect.bottom - 3), 2)
        # Rachadura central destacando que é quebrável
        pygame.draw.lines(
            tela,
            (72, 34, 20),
            False,
            [
                (rect.left + 18, rect.top + 10),
                (rect.left + 26, rect.top + 22),
                (rect.left + 22, rect.top + 34),
                (rect.left + 34, rect.bottom - 10),
            ],
            2,
        )
        pygame.draw.rect(tela, (56, 26, 16), rect, 2)

    def _desenhar_destrutivel_corredores(self, tela: pygame.Surface, rect: pygame.Rect) -> None:
        # Parede de tijolinho vermelho urbano
        pygame.draw.rect(tela, (170, 68, 56), rect)
        pygame.draw.line(tela, (212, 108, 92), rect.topleft, (rect.right - 2, rect.top), 3)
        pygame.draw.line(tela, (212, 108, 92), rect.topleft, (rect.left, rect.bottom - 2), 3)
        pygame.draw.line(tela, (104, 38, 32), (rect.left, rect.bottom - 2), (rect.right - 1, rect.bottom - 2), 3)
        pygame.draw.line(tela, (104, 38, 32), (rect.right - 2, rect.top), (rect.right - 2, rect.bottom - 1), 3)
        # Argamassa em 3 fileiras alternadas
        cor_argamassa = (206, 186, 166)
        for offset_y in (18, 36):
            y = rect.top + offset_y
            pygame.draw.line(tela, cor_argamassa, (rect.left + 3, y), (rect.right - 4, y), 2)
        pygame.draw.line(tela, cor_argamassa, (rect.centerx, rect.top + 3), (rect.centerx, rect.top + 18), 2)
        pygame.draw.line(tela, cor_argamassa, (rect.left + 14, rect.top + 18), (rect.left + 14, rect.top + 36), 2)
        pygame.draw.line(tela, cor_argamassa, (rect.right - 14, rect.top + 18), (rect.right - 14, rect.top + 36), 2)
        pygame.draw.line(tela, cor_argamassa, (rect.centerx, rect.top + 36), (rect.centerx, rect.bottom - 3), 2)
        pygame.draw.rect(tela, (48, 22, 18), rect, 2)

    def _desenhar_destrutivel_fortaleza(self, tela: pygame.Surface, rect: pygame.Rect) -> None:
        # Bloco de gelo cristalino rachado
        pygame.draw.rect(tela, (102, 198, 228), rect)
        pygame.draw.line(tela, (206, 246, 255), rect.topleft, (rect.right - 2, rect.top), 3)
        pygame.draw.line(tela, (206, 246, 255), rect.topleft, (rect.left, rect.bottom - 2), 3)
        pygame.draw.line(tela, (54, 134, 170), (rect.left, rect.bottom - 2), (rect.right - 1, rect.bottom - 2), 3)
        pygame.draw.line(tela, (54, 134, 170), (rect.right - 2, rect.top), (rect.right - 2, rect.bottom - 1), 3)
        # Reflexos cristalinos diagonais
        pygame.draw.line(tela, (216, 248, 255), (rect.left + 9, rect.top + 22), (rect.left + 22, rect.top + 9), 4)
        pygame.draw.line(tela, (176, 234, 252), (rect.left + 14, rect.bottom - 10), (rect.right - 10, rect.top + 14), 3)
        # Trincas de gelo
        pygame.draw.lines(
            tela,
            (46, 114, 148),
            False,
            [
                (rect.right - 14, rect.top + 12),
                (rect.centerx + 2, rect.centery - 2),
                (rect.left + 16, rect.bottom - 12),
            ],
            2,
        )
        pygame.draw.line(tela, (46, 114, 148), (rect.centerx + 2, rect.centery - 2), (rect.right - 12, rect.bottom - 14), 2)
        pygame.draw.rect(tela, (32, 82, 112), rect, 2)

    def _desenhar_destrutivel_ruinas(self, tela: pygame.Surface, rect: pygame.Rect) -> None:
        # Bloco antigo de barro/pedra ocre rachado
        pygame.draw.rect(tela, (166, 132, 78), rect)
        pygame.draw.line(tela, (204, 172, 112), rect.topleft, (rect.right - 2, rect.top), 3)
        pygame.draw.line(tela, (204, 172, 112), rect.topleft, (rect.left, rect.bottom - 2), 3)
        pygame.draw.line(tela, (108, 82, 44), (rect.left, rect.bottom - 2), (rect.right - 1, rect.bottom - 2), 3)
        pygame.draw.line(tela, (108, 82, 44), (rect.right - 2, rect.top), (rect.right - 2, rect.bottom - 1), 3)
        # Blocos irregulares desgastados e rachaduras
        meio_y = rect.top + rect.height // 2
        pygame.draw.line(tela, (112, 86, 48), (rect.left + 3, meio_y), (rect.right - 4, meio_y), 2)
        pygame.draw.line(tela, (112, 86, 48), (rect.left + 22, rect.top + 3), (rect.left + 22, meio_y), 2)
        pygame.draw.line(tela, (112, 86, 48), (rect.right - 18, meio_y), (rect.right - 18, rect.bottom - 3), 2)
        pygame.draw.lines(
            tela,
            (66, 48, 26),
            False,
            [
                (rect.left + 12, rect.top + 12),
                (rect.centerx - 2, meio_y),
                (rect.centerx + 8, rect.bottom - 12),
            ],
            2,
        )
        # Pequeno detalhe de musgo
        pygame.draw.rect(tela, (76, 132, 58), (rect.right - 13, rect.top + 4, 9, 5))
        pygame.draw.rect(tela, (52, 38, 22), rect, 2)

    def _desenhar_destrutivel_fabrica(self, tela: pygame.Surface, rect: pygame.Rect) -> None:
        # Caixote metálico de carga ferrugem/laranja industrial
        pygame.draw.rect(tela, (194, 102, 42), rect)
        pygame.draw.line(tela, (234, 148, 82), rect.topleft, (rect.right - 2, rect.top), 3)
        pygame.draw.line(tela, (234, 148, 82), rect.topleft, (rect.left, rect.bottom - 2), 3)
        pygame.draw.line(tela, (124, 58, 20), (rect.left, rect.bottom - 2), (rect.right - 1, rect.bottom - 2), 3)
        pygame.draw.line(tela, (124, 58, 20), (rect.right - 2, rect.top), (rect.right - 2, rect.bottom - 1), 3)
        # Moldura reforçada + nervuras horizontais de container
        interno = rect.inflate(-14, -14)
        pygame.draw.rect(tela, (168, 82, 32), interno)
        pygame.draw.rect(tela, (110, 50, 18), interno, 2)
        for ry in (interno.top + 9, interno.centery, interno.bottom - 9):
            pygame.draw.line(tela, (110, 50, 18), (interno.left + 3, ry), (interno.right - 4, ry), 2)
            pygame.draw.line(tela, (224, 138, 74), (interno.left + 3, ry + 2), (interno.right - 4, ry + 2), 1)
        pygame.draw.rect(tela, (46, 24, 12), rect, 2)

    def _desenhar_muro_trump(self, tela: pygame.Surface, rect: pygame.Rect) -> None:
        # Muro da Fronteira (concreto reforçado + arame metálico + faixa EUA)
        pygame.draw.rect(tela, (148, 152, 162), rect)
        # Tijolos de concreto
        for offset_y in (14, 28, 42):
            y = rect.top + offset_y
            pygame.draw.line(tela, (96, 100, 112), (rect.left + 3, y), (rect.right - 4, y), 2)
        pygame.draw.line(tela, (96, 100, 112), (rect.centerx, rect.top + 14), (rect.centerx, rect.top + 28), 2)
        pygame.draw.line(tela, (96, 100, 112), (rect.left + 16, rect.top + 28), (rect.left + 16, rect.top + 42), 2)
        pygame.draw.line(tela, (96, 100, 112), (rect.right - 16, rect.top + 28), (rect.right - 16, rect.top + 42), 2)
        # Topo metálico reforçado
        pygame.draw.rect(tela, (192, 198, 210), (rect.left + 2, rect.top + 2, rect.width - 4, 10))
        for rx in range(rect.left + 6, rect.right - 6, 10):
            pygame.draw.line(tela, (62, 66, 76), (rx, rect.top + 3), (rx + 5, rect.top + 10), 2)
        # Faixa de fronteira (azul + vermelho + branco no rodapé do muro)
        faixa_y = rect.bottom - 12
        pygame.draw.rect(tela, (34, 74, 156), (rect.left + 3, faixa_y, 16, 9))
        pygame.draw.rect(tela, (216, 46, 52), (rect.left + 19, faixa_y, rect.width - 22, 3))
        pygame.draw.rect(tela, (245, 245, 245), (rect.left + 19, faixa_y + 3, rect.width - 22, 3))
        pygame.draw.rect(tela, (216, 46, 52), (rect.left + 19, faixa_y + 6, rect.width - 22, 3))
        # Borda 16-bit
        pygame.draw.rect(tela, (28, 30, 38), rect, 2)

    def desenhar(self, tela: pygame.Surface) -> None:
        rect = self.retangulo
        if not self._destrutivel:
            desenhadores_parede = {
                "coliseu": self._desenhar_parede_coliseu,
                "corredores": self._desenhar_parede_corredores,
                "fortaleza": self._desenhar_parede_fortaleza,
                "ruinas": self._desenhar_parede_ruinas,
                "fabrica": self._desenhar_parede_fabrica,
            }
            desenhador = desenhadores_parede.get(self._estilo, self._desenhar_parede_pedra)
            desenhador(tela, rect)
            return

        if self._estilo == "muro_trump":
            self._desenhar_muro_trump(tela, rect)
            return

        desenhadores_destrutivel = {
            "coliseu": self._desenhar_destrutivel_coliseu,
            "corredores": self._desenhar_destrutivel_corredores,
            "fortaleza": self._desenhar_destrutivel_fortaleza,
            "ruinas": self._desenhar_destrutivel_ruinas,
            "fabrica": self._desenhar_destrutivel_fabrica,
        }
        desenhador = desenhadores_destrutivel.get(self._estilo, self._desenhar_destrutivel_padrao)
        desenhador(tela, rect)
