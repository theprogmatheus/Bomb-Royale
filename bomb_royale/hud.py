from __future__ import annotations

import math
from typing import TYPE_CHECKING

import pygame

from .configuracoes import ALTURA_TELA, IMAGEM_MENU, LARGURA_TELA
from .jogador import Jogador
from .spritesheet import SpriteSheet

if TYPE_CHECKING:
    from .combatente import Combatente
    from .placar import Placar


class HUD:
    ALTURA_BARRA = 42
    MARGEM_X = 8
    MARGEM_Y = 5

    # Paleta rústica 16-bit (Bomberman / SNES old school)
    COR_PRETO = (20, 16, 14)
    COR_MADEIRA_ESCURA = (56, 40, 29)
    COR_MADEIRA_MEDIA = (84, 59, 41)
    COR_MADEIRA_CLARA = (132, 95, 64)
    COR_BEVEL_TOPO = (176, 134, 88)
    COR_PAINEL_FUNDO = (30, 24, 21)
    COR_PAINEL_BORDA = (104, 77, 54)
    COR_REBITE = (164, 152, 136)

    COR_CREME = (255, 244, 214)
    COR_AMARELO = (255, 210, 64)
    COR_LARANJA = (232, 122, 42)
    COR_VERMELHO = (224, 56, 56)
    COR_VERDE = (106, 224, 114)
    COR_CINZA = (146, 138, 128)
    COR_CIANO = (92, 224, 255)
    COR_PRATA = (206, 212, 220)
    COR_BRONZE = (212, 146, 86)
    COR_OVERLAY = (14, 10, 8, 195)

    NOMES_ARMAS = {
        "ArmaBomba": "BOMBA",
        "ArmaCanhao": "CANHÃO",
    }

    # Sprites pixel-art (desenhados em blocos 2x2)
    SPRITE_CORACAO_CHEIO = [
        "..KKK...KKK..",
        ".KRRRK.KRRRK.",
        "KRWWRRKRKRRRK",
        "KRWRRRRRRRRRK",
        "KRRRRRRRRRRRK",
        ".KRRRRRRRRRK.",
        "..KRRRRRRRK..",
        "...KRRRRRK...",
        "....KRRRK....",
        ".....KRK.....",
        "......K......",
    ]

    SPRITE_CORACAO_VAZIO = [
        "..KKK...KKK..",
        ".KDDDK.KDDDK.",
        "KDDDDDKDDDDDK",
        "KDDDDDDDDDDDK",
        "KDDDDDDDDDDDK",
        ".KDDDDDDDDDK.",
        "..KDDDDDDDK..",
        "...KDDDDDK...",
        "....KDDDK....",
        ".....KDK.....",
        "......K......",
    ]

    SPRITE_MOEDA = [
        "..KKKKK..",
        ".KYYYYYK.",
        "KYWWYOOYK",
        "KYWYYOOYK",
        "KYWYYOOYK",
        "KYWYYOOYK",
        "KYYYYOOYK",
        ".KOOOOOK.",
        "..KKKKK..",
    ]

    SPRITE_BOMBA = [
        "........FY.",
        ".......OFF.",
        "......KK...",
        "...KKKKKK..",
        "..KBBBBBBK.",
        ".KBWWBBBBBK",
        ".KBWBBBBBBK",
        ".KBBBBBBBBK",
        ".KBBBBBBBBK",
        "..KBBBBBBK.",
        "...KKKKKK..",
    ]

    SPRITE_CANHAO = [
        "....KKKKKK...",
        "..KKCCCCCCKK.",
        ".KCCWWWWCCCCK",
        "KCCCCCCCCCCCK",
        "KCCSSSSSSCCCK",
        ".KKCCCCCCKK..",
        "...KKKKKK....",
    ]

    SPRITE_BOMBER = [
        "....KK....",
        "...KYYK...",
        "..KKKKKK..",
        ".KWWWWWWK.",
        "KWKCCCCKWK",
        "KWKCKKCKWK",
        "KWKCCCCKWK",
        ".KWWWWWWK.",
        "..KKKKKK..",
    ]

    SPRITE_RAIO = [
        "....KKKK.",
        "...KYYYK.",
        "..KYYYK..",
        ".KYYYYKK.",
        "KYYYYYYK.",
        "KKKKYYYK.",
        "...KYYK..",
        "..KYYK...",
        "..KKK....",
    ]

    PALETA_PIXELS = {
        "K": (20, 16, 14),
        "R": (228, 52, 52),
        "W": (255, 250, 238),
        "D": (66, 54, 48),
        "Y": (255, 214, 66),
        "O": (214, 130, 36),
        "F": (255, 118, 36),
        "B": (46, 54, 72),
        "C": (82, 216, 255),
        "S": (52, 128, 178),
    }

    def __init__(self) -> None:
        self._fonte_valor: pygame.font.Font = pygame.font.SysFont("consolas", 18, bold=True)
        self._fonte_rotulo: pygame.font.Font = pygame.font.SysFont("consolas", 12, bold=True)
        self._fonte_titulo: pygame.font.Font = pygame.font.SysFont("consolas", 36, bold=True)
        self._fonte_ranking: pygame.font.Font = pygame.font.SysFont("consolas", 19, bold=True)
        self._barra_base: pygame.Surface = self._criar_barra_rustica()
        self._fundo_menu: pygame.Surface | None = self._carregar_fundo_menu()
        self._previews_classes: dict[str, pygame.Surface] = self._carregar_previews_classes()

    def _carregar_fundo_menu(self) -> pygame.Surface | None:
        if not IMAGEM_MENU.exists():
            return None
        imagem = pygame.image.load(IMAGEM_MENU).convert()
        if imagem.get_size() != (LARGURA_TELA, ALTURA_TELA):
            escala = max(LARGURA_TELA / imagem.get_width(), ALTURA_TELA / imagem.get_height())
            novo = (int(imagem.get_width() * escala) + 1, int(imagem.get_height() * escala) + 1)
            imagem = pygame.transform.smoothscale(imagem, novo)
            recorte = pygame.Rect(0, 0, LARGURA_TELA, ALTURA_TELA)
            recorte.center = imagem.get_rect().center
            return imagem.subsurface(recorte).copy()
        return imagem

    def _carregar_previews_classes(self) -> dict[str, pygame.Surface]:
        previews: dict[str, pygame.Surface] = {}
        for chave, (_, caminho_sprite, _) in Jogador.CLASSES.items():
            quadro = SpriteSheet(caminho_sprite).obter_linha(0)[0]
            escala = 76 / max(1, quadro.get_height())
            largura = max(1, int(quadro.get_width() * escala))
            previews[chave] = pygame.transform.scale(quadro, (largura, 76))
        return previews

    def _desenhar_pixel_art(
        self, tela: pygame.Surface, matriz: list[str], x: int, y: int, escala: int = 2
    ) -> None:
        for linha_idx, linha in enumerate(matriz):
            for col_idx, simbolo in enumerate(linha):
                cor = self.PALETA_PIXELS.get(simbolo)
                if cor is not None:
                    pygame.draw.rect(
                        tela,
                        cor,
                        (x + col_idx * escala, y + linha_idx * escala, escala, escala),
                    )

    def _desenhar_caixa_retro(
        self,
        tela: pygame.Surface,
        x: int,
        y: int,
        w: int,
        h: int,
        fundo: tuple[int, int, int] | None = None,
        bevel: bool = True,
    ) -> None:
        cor_fundo = fundo if fundo is not None else self.COR_PAINEL_FUNDO
        pygame.draw.rect(tela, cor_fundo, (x, y, w, h))
        if bevel:
            # Efeito rebaixado 16-bit (escuro em cima/esq, claro embaixo/dir)
            pygame.draw.line(tela, self.COR_PRETO, (x, y), (x + w - 1, y), 2)
            pygame.draw.line(tela, self.COR_PRETO, (x, y), (x, y + h - 1), 2)
            pygame.draw.line(tela, self.COR_PAINEL_BORDA, (x, y + h - 1), (x + w - 1, y + h - 1), 2)
            pygame.draw.line(tela, self.COR_PAINEL_BORDA, (x + w - 1, y), (x + w - 1, y + h - 1), 2)
        else:
            pygame.draw.rect(tela, self.COR_PRETO, (x, y, w, h), 2)

    def _criar_barra_rustica(self) -> pygame.Surface:
        largura = LARGURA_TELA - self.MARGEM_X * 2
        altura = self.ALTURA_BARRA
        surf = pygame.Surface((largura, altura + 3), pygame.SRCALPHA)

        # Sombra dura pixelada embaixo
        pygame.draw.rect(surf, (0, 0, 0, 120), (3, 3, largura - 3, altura))

        # Base de madeira/pedra rústica com tábuas sutis
        pygame.draw.rect(surf, self.COR_MADEIRA_MEDIA, (0, 0, largura, altura))
        for y in range(4, altura - 4, 6):
            pygame.draw.line(surf, self.COR_MADEIRA_ESCURA, (4, y), (largura - 5, y), 1)

        # Moldura chanfrada 16-bit (luz no topo/esq, sombra embaixo/dir)
        pygame.draw.rect(surf, self.COR_PRETO, (0, 0, largura, altura), 2)
        pygame.draw.line(surf, self.COR_BEVEL_TOPO, (2, 2), (largura - 3, 2), 2)
        pygame.draw.line(surf, self.COR_BEVEL_TOPO, (2, 2), (2, altura - 3), 2)
        pygame.draw.line(surf, self.COR_MADEIRA_ESCURA, (2, altura - 3), (largura - 3, altura - 3), 2)
        pygame.draw.line(surf, self.COR_MADEIRA_ESCURA, (largura - 3, 2), (largura - 3, altura - 3), 2)

        # 4 rebites de ferro nos cantos
        for rx, ry in [(6, 6), (largura - 10, 6), (6, altura - 10), (largura - 10, altura - 10)]:
            pygame.draw.rect(surf, self.COR_PRETO, (rx, ry, 4, 4))
            pygame.draw.rect(surf, self.COR_REBITE, (rx, ry, 2, 2))

        return surf

    def _desenhar_texto_retro(
        self,
        tela: pygame.Surface,
        fonte: pygame.font.Font,
        texto: str,
        cor: tuple[int, int, int],
        x: int,
        y: int,
        centralizado: bool = False,
        alinhar_centro_y: bool = False,
    ) -> pygame.Rect:
        # antialias=False + sombra dura 2px = cara autêntica de jogo 16-bit
        sombra = fonte.render(texto, False, self.COR_PRETO)
        principal = fonte.render(texto, False, cor)
        if centralizado:
            rect = principal.get_rect(center=(x, y))
        elif alinhar_centro_y:
            rect = principal.get_rect(midleft=(x, y))
        else:
            rect = principal.get_rect(topleft=(x, y))
        tela.blit(sombra, (rect.x + 2, rect.y + 2))
        tela.blit(principal, rect)
        return rect

    def _info_arma(
        self, jogador: Combatente
    ) -> tuple[str, str, float | None, bool]:
        arma = getattr(jogador, "arma", None)
        if arma is None:
            return "BOMBA", "∞", None, False

        nome_classe = type(arma).__name__
        nome_exibicao = self.NOMES_ARMAS.get(nome_classe, nome_classe.upper())
        municao = getattr(arma, "municao", None)
        texto_municao = "∞" if municao is None else str(municao)
        tempo_restante: float | None = getattr(arma, "tempo_restante", None)
        eh_canhao = "Canhao" in nome_classe
        return nome_exibicao, texto_municao, tempo_restante, eh_canhao

    def _info_habilidade(
        self, jogador: Combatente
    ) -> tuple[str, tuple[int, int, int]]:
        tempo_recarga = getattr(jogador, "tempo_recarga_habilidade", None)
        if tempo_recarga is None:
            tempo_recarga = getattr(jogador, "_tempo_recarga_habilidade", None)
        if isinstance(tempo_recarga, (int, float)) and not isinstance(tempo_recarga, bool):
            if tempo_recarga > 0:
                return f"E {math.ceil(tempo_recarga)}s", self.COR_LARANJA
            return "E OK", self.COR_VERDE

        pronta = getattr(jogador, "habilidade_pronta", None)
        if isinstance(pronta, bool):
            return ("E OK", self.COR_VERDE) if pronta else ("E ...", self.COR_LARANJA)

        return "E --", self.COR_CINZA

    def desenhar(
        self,
        tela: pygame.Surface,
        jogador: Combatente,
        placar: Placar,
        vivos: int | None = None,
    ) -> None:
        tela.blit(self._barra_base, (self.MARGEM_X, self.MARGEM_Y))
        centro_y = self.MARGEM_Y + self.ALTURA_BARRA // 2
        caixa_y = self.MARGEM_Y + 7
        caixa_h = self.ALTURA_BARRA - 14

        total_vidas = max(3, jogador.vida)
        w_vida = 18 + total_vidas * 30
        w_pontos = 152
        nome_arma, texto_municao, tempo_restante, eh_canhao = self._info_arma(jogador)
        w_arma = 228 if tempo_restante is not None else 188
        texto_hab, cor_hab = self._info_habilidade(jogador)
        w_hab = 104
        w_vivos = 98 if vivos is not None else 0

        margem_interna = self.MARGEM_X + 18
        largura_util = LARGURA_TELA - margem_interna * 2
        larguras = [w_vida, w_pontos, w_arma, w_hab] + ([w_vivos] if vivos is not None else [])
        espaco = max(8, (largura_util - sum(larguras)) // max(1, len(larguras) - 1))

        # 1. Vidas (corações pixel-art)
        x_vida = margem_interna
        self._desenhar_caixa_retro(tela, x_vida, caixa_y, w_vida, caixa_h)
        for indice in range(total_vidas):
            sprite = self.SPRITE_CORACAO_CHEIO if indice < jogador.vida else self.SPRITE_CORACAO_VAZIO
            sx = x_vida + 11 + indice * 30
            sy = centro_y - (len(sprite) * 2) // 2
            self._desenhar_pixel_art(tela, sprite, sx, sy, escala=2)

        # 2. Pontuação arcade (moeda pixel + placar 6 dígitos)
        pontos = placar.obter_pontos(jogador.nome)
        x_pontos = x_vida + w_vida + espaco
        self._desenhar_caixa_retro(tela, x_pontos, caixa_y, w_pontos, caixa_h)
        self._desenhar_pixel_art(
            tela, self.SPRITE_MOEDA, x_pontos + 10, centro_y - (len(self.SPRITE_MOEDA) * 2) // 2, escala=2
        )
        self._desenhar_texto_retro(
            tela,
            self._fonte_valor,
            f"{pontos:06d}",
            self.COR_AMARELO,
            x_pontos + 38,
            centro_y + 1,
            alinhar_centro_y=True,
        )

        # 3. Arma equipada (bomba ou canhão pixel-art)
        x_arma = x_pontos + w_pontos + espaco
        self._desenhar_caixa_retro(tela, x_arma, caixa_y, w_arma, caixa_h)
        sprite_arma = self.SPRITE_CANHAO if eh_canhao else self.SPRITE_BOMBA
        self._desenhar_pixel_art(
            tela, sprite_arma, x_arma + 8, centro_y - (len(sprite_arma) * 2) // 2, escala=2
        )
        cor_arma = self.COR_CIANO if eh_canhao else self.COR_CREME
        texto_arma = f"{nome_arma} x{texto_municao}"
        if tempo_restante is not None:
            texto_arma += f" {int(tempo_restante)}s"
        self._desenhar_texto_retro(
            tela, self._fonte_valor, texto_arma, cor_arma, x_arma + 38, centro_y + 1, alinhar_centro_y=True
        )

        # 4. Habilidade especial ([E] + cooldown)
        x_hab = x_arma + w_arma + espaco
        self._desenhar_caixa_retro(tela, x_hab, caixa_y, w_hab, caixa_h)
        self._desenhar_pixel_art(
            tela, self.SPRITE_RAIO, x_hab + 8, centro_y - (len(self.SPRITE_RAIO) * 2) // 2, escala=2
        )
        self._desenhar_texto_retro(
            tela, self._fonte_valor, texto_hab, cor_hab, x_hab + 32, centro_y + 1, alinhar_centro_y=True
        )

        # 5. Sobreviventes (mini bomber pixel + xN)
        if vivos is not None:
            x_vivos = LARGURA_TELA - margem_interna - w_vivos
            self._desenhar_caixa_retro(tela, x_vivos, caixa_y, w_vivos, caixa_h)
            self._desenhar_pixel_art(
                tela, self.SPRITE_BOMBER, x_vivos + 10, centro_y - (len(self.SPRITE_BOMBER) * 2) // 2, escala=2
            )
            self._desenhar_texto_retro(
                tela, self._fonte_valor, f"x{vivos}", self.COR_CREME, x_vivos + 40, centro_y + 1, alinhar_centro_y=True
            )

    def _desenhar_moldura_card(
        self, tela: pygame.Surface, card_x: int, card_y: int, w_card: int, h_card: int
    ) -> None:
        # Sombra pixelada do card
        pygame.draw.rect(tela, (0, 0, 0), (card_x + 6, card_y + 6, w_card, h_card))

        # Moldura de madeira/pedra 16-bit
        pygame.draw.rect(tela, self.COR_MADEIRA_MEDIA, (card_x, card_y, w_card, h_card))
        pygame.draw.rect(tela, self.COR_PRETO, (card_x, card_y, w_card, h_card), 3)
        pygame.draw.line(tela, self.COR_BEVEL_TOPO, (card_x + 3, card_y + 3), (card_x + w_card - 4, card_y + 3), 3)
        pygame.draw.line(tela, self.COR_BEVEL_TOPO, (card_x + 3, card_y + 3), (card_x + 3, card_y + h_card - 4), 3)
        pygame.draw.line(
            tela,
            self.COR_MADEIRA_ESCURA,
            (card_x + 3, card_y + h_card - 4),
            (card_x + w_card - 4, card_y + h_card - 4),
            3,
        )
        pygame.draw.line(
            tela,
            self.COR_MADEIRA_ESCURA,
            (card_x + w_card - 4, card_y + 3),
            (card_x + w_card - 4, card_y + h_card - 4),
            3,
        )

        # Painel interno escuro
        self._desenhar_caixa_retro(tela, card_x + 18, card_y + 18, w_card - 36, h_card - 36)

        # Rebites nos 4 cantos
        for rx, ry in [
            (card_x + 8, card_y + 8),
            (card_x + w_card - 14, card_y + 8),
            (card_x + 8, card_y + h_card - 14),
            (card_x + w_card - 14, card_y + h_card - 14),
        ]:
            pygame.draw.rect(tela, self.COR_PRETO, (rx, ry, 6, 6))
            pygame.draw.rect(tela, self.COR_REBITE, (rx, ry, 3, 3))

    def _desenhar_painel_translucido(
        self, tela: pygame.Surface, x: int, y: int, w: int, h: int, alpha: int = 205
    ) -> None:
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        surf.fill((22, 17, 15, alpha))
        tela.blit(surf, (x, y))
        pygame.draw.rect(tela, self.COR_PRETO, (x, y, w, h), 3)
        pygame.draw.line(tela, self.COR_BEVEL_TOPO, (x + 2, y + 2), (x + w - 3, y + 2), 2)
        pygame.draw.line(tela, self.COR_BEVEL_TOPO, (x + 2, y + 2), (x + 2, y + h - 3), 2)
        pygame.draw.line(tela, self.COR_MADEIRA_ESCURA, (x + 2, y + h - 3), (x + w - 3, y + h - 3), 2)
        pygame.draw.line(tela, self.COR_MADEIRA_ESCURA, (x + w - 3, y + 2), (x + w - 3, y + h - 3), 2)

    def obter_setas_classe(self) -> tuple[pygame.Rect, pygame.Rect]:
        painel_w = 452
        painel_x = (LARGURA_TELA - painel_w) // 2
        return (
            pygame.Rect(painel_x + 20, 212, 44, 62),
            pygame.Rect(painel_x + painel_w - 64, 212, 44, 62),
        )

    def obter_botoes_menu(self) -> list[pygame.Rect]:
        painel_w = 452
        painel_x = (LARGURA_TELA - painel_w) // 2
        return [
            pygame.Rect(painel_x + 40, 384, 372, 52),
            pygame.Rect(painel_x + 40, 448, 372, 46),
        ]

    def desenhar_menu_inicial(
        self,
        tela: pygame.Surface,
        opcao_selecionada: int = 0,
        classe_selecionada: str = "kicker",
    ) -> None:
        if self._fundo_menu is not None:
            tela.blit(self._fundo_menu, (0, 0))
        else:
            overlay = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)
            overlay.fill(self.COR_OVERLAY)
            tela.blit(overlay, (0, 0))

        # Coluna do menu centralizada sobre a arte de fundo
        painel_w = 452
        painel_x = (LARGURA_TELA - painel_w) // 2
        centro_x = painel_x + painel_w // 2

        # Título arcade flutuando sobre o céu da explosão
        self._desenhar_pixel_art(tela, self.SPRITE_BOMBA, painel_x + 22, 48, escala=3)
        self._desenhar_pixel_art(tela, self.SPRITE_BOMBA, painel_x + painel_w - 58, 48, escala=3)
        self._desenhar_texto_retro(
            tela, self._fonte_titulo, "BOMB ROYALE", self.COR_AMARELO, centro_x, 68, centralizado=True
        )
        self._desenhar_texto_retro(
            tela,
            self._fonte_rotulo,
            "=== BATTLE ARENA 2D ===",
            self.COR_BEVEL_TOPO,
            centro_x,
            108,
            centralizado=True,
        )

        # Painel de seleção de personagem
        self._desenhar_painel_translucido(tela, painel_x, 146, painel_w, 214, alpha=210)
        self._desenhar_texto_retro(
            tela,
            self._fonte_rotulo,
            "ESCOLHA SEU PERSONAGEM  [A/D ou SETAS]",
            self.COR_BEVEL_TOPO,
            centro_x,
            170,
            centralizado=True,
        )

        chaves_classes = list(Jogador.CLASSES)
        indice_classe = chaves_classes.index(classe_selecionada) if classe_selecionada in chaves_classes else 0
        nome_classe, _, desc_habilidade = Jogador.CLASSES[chaves_classes[indice_classe]]

        seta_esq, seta_dir = self.obter_setas_classe()
        for rect_seta, simbolo in ((seta_esq, "<"), (seta_dir, ">")):
            self._desenhar_caixa_retro(
                tela, rect_seta.x, rect_seta.y, rect_seta.width, rect_seta.height,
                fundo=self.COR_MADEIRA_MEDIA, bevel=False,
            )
            pygame.draw.rect(tela, self.COR_BEVEL_TOPO, rect_seta, 2)
            self._desenhar_texto_retro(
                tela, self._fonte_titulo, simbolo, self.COR_AMARELO, rect_seta.centerx, rect_seta.centery, centralizado=True
            )

        # Preview do sprite + nome da classe
        preview = self._previews_classes.get(chaves_classes[indice_classe])
        if preview is not None:
            rect_preview = preview.get_rect(center=(centro_x - 86, 244))
            tela.blit(preview, rect_preview)
        self._desenhar_texto_retro(
            tela,
            self._fonte_ranking,
            nome_classe.upper(),
            self.COR_AMARELO,
            centro_x + 36,
            232,
            centralizado=True,
        )
        self._desenhar_texto_retro(
            tela,
            self._fonte_rotulo,
            f"PERSONAGEM {indice_classe + 1}/{len(chaves_classes)}",
            self.COR_PRATA,
            centro_x + 36,
            258,
            centralizado=True,
        )

        # Descrição da habilidade da classe
        self._desenhar_caixa_retro(
            tela, painel_x + 20, 296, painel_w - 40, 44, fundo=self.COR_MADEIRA_ESCURA, bevel=False
        )
        self._desenhar_texto_retro(
            tela,
            self._fonte_rotulo,
            f"HABILIDADE [E]: {desc_habilidade}",
            self.COR_CIANO,
            centro_x,
            318,
            centralizado=True,
        )

        # Botões interativos (JOGAR / SAIR)
        opcoes = ["JOGAR", "SAIR"]
        for indice, (rect, rotulo) in enumerate(zip(self.obter_botoes_menu(), opcoes)):
            selecionado = indice == opcao_selecionada
            fundo = self.COR_MADEIRA_CLARA if selecionado else self.COR_MADEIRA_ESCURA
            self._desenhar_caixa_retro(tela, rect.x, rect.y, rect.width, rect.height, fundo=fundo, bevel=False)
            if selecionado:
                pygame.draw.rect(tela, self.COR_AMARELO, rect, 2)
                cor_texto = self.COR_AMARELO if indice == 0 else self.COR_VERMELHO
                texto = f"> {rotulo} <"
            else:
                cor_texto = self.COR_CREME
                texto = rotulo
            self._desenhar_texto_retro(
                tela, self._fonte_ranking, texto, cor_texto, rect.centerx, rect.centery + 1, centralizado=True
            )

        # Painel compacto de controles
        self._desenhar_painel_translucido(tela, painel_x, 518, painel_w, 128, alpha=195)
        self._desenhar_texto_retro(
            tela, self._fonte_rotulo, "CONTROLES", self.COR_BEVEL_TOPO, centro_x, 538, centralizado=True
        )
        self._desenhar_texto_retro(
            tela,
            self._fonte_rotulo,
            "[WASD / SETAS] MOVER  |  [ESPAÇO] BOMBA / CANHÃO",
            self.COR_CREME,
            centro_x,
            564,
            centralizado=True,
        )
        self._desenhar_texto_retro(
            tela,
            self._fonte_rotulo,
            "[E] HABILIDADE  |  [R] REINICIAR  |  [ESC] PAUSAR",
            self.COR_CREME,
            centro_x,
            588,
            centralizado=True,
        )
        self._desenhar_texto_retro(
            tela,
            self._fonte_rotulo,
            "[W/S] OPÇÃO | [A/D] PERSONAGEM | [ENTER/CLIQUE] OK",
            self.COR_AMARELO,
            centro_x,
            618,
            centralizado=True,
        )

    def obter_botoes_pausa(self) -> list[pygame.Rect]:
        w_card = 420
        h_card = 320
        card_y = (ALTURA_TELA - h_card) // 2
        w_btn = 300
        h_btn = 46
        btn_x = (LARGURA_TELA - w_btn) // 2
        return [
            pygame.Rect(btn_x, card_y + 114, w_btn, h_btn),
            pygame.Rect(btn_x, card_y + 172, w_btn, h_btn),
            pygame.Rect(btn_x, card_y + 230, w_btn, h_btn),
        ]

    def desenhar_pausa(self, tela: pygame.Surface, opcao_selecionada: int = 0) -> None:
        overlay = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)
        overlay.fill(self.COR_OVERLAY)
        tela.blit(overlay, (0, 0))

        w_card = 420
        h_card = 320
        card_x = (LARGURA_TELA - w_card) // 2
        card_y = (ALTURA_TELA - h_card) // 2
        self._desenhar_moldura_card(tela, card_x, card_y, w_card, h_card)

        centro_x = LARGURA_TELA // 2
        self._desenhar_texto_retro(
            tela, self._fonte_titulo, "PAUSADO", self.COR_AMARELO, centro_x, card_y + 58, centralizado=True
        )
        self._desenhar_texto_retro(
            tela,
            self._fonte_rotulo,
            "[ESC] VOLTAR AO JOGO",
            self.COR_BEVEL_TOPO,
            centro_x,
            card_y + 92,
            centralizado=True,
        )

        opcoes = ["CONTINUAR", "MENU INICIAL", "SAIR DO JOGO"]
        for indice, (rect, rotulo) in enumerate(zip(self.obter_botoes_pausa(), opcoes)):
            selecionado = indice == opcao_selecionada
            fundo = self.COR_MADEIRA_CLARA if selecionado else self.COR_MADEIRA_ESCURA
            self._desenhar_caixa_retro(tela, rect.x, rect.y, rect.width, rect.height, fundo=fundo, bevel=False)
            if selecionado:
                pygame.draw.rect(tela, self.COR_AMARELO, rect, 2)
                cor_texto = self.COR_VERMELHO if indice == 2 else self.COR_AMARELO
                texto = f"> {rotulo} <"
            else:
                cor_texto = self.COR_CREME
                texto = rotulo
            self._desenhar_texto_retro(
                tela, self._fonte_ranking, texto, cor_texto, rect.centerx, rect.centery + 1, centralizado=True
            )

    def desenhar_fim_de_jogo(self, tela: pygame.Surface, titulo: str, placar: Placar) -> None:
        overlay = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)
        overlay.fill(self.COR_OVERLAY)
        tela.blit(overlay, (0, 0))

        eh_vitoria = "VITÓRIA" in titulo.upper()
        cor_titulo = self.COR_AMARELO if eh_vitoria else self.COR_VERMELHO

        ranking = placar.obter_ranking()
        w_card = 490
        h_card = max(310, 225 + len(ranking) * 42)
        card_x = (LARGURA_TELA - w_card) // 2
        card_y = (ALTURA_TELA - h_card) // 2
        self._desenhar_moldura_card(tela, card_x, card_y, w_card, h_card)

        # Título arcade
        self._desenhar_texto_retro(
            tela, self._fonte_titulo, titulo.upper(), cor_titulo, LARGURA_TELA // 2, card_y + 62, centralizado=True
        )
        self._desenhar_texto_retro(
            tela,
            self._fonte_rotulo,
            "=== PLACAR DA ARENA ===",
            self.COR_BEVEL_TOPO,
            LARGURA_TELA // 2,
            card_y + 104,
            centralizado=True,
        )

        cores_podio = [self.COR_AMARELO, self.COR_PRATA, self.COR_BRONZE]
        rotulos_pos = ["1ST", "2ND", "3RD"]
        y_linha = card_y + 144
        for indice, registro in enumerate(ranking):
            cor_linha = cores_podio[indice] if indice < len(cores_podio) else self.COR_CREME
            pos_txt = rotulos_pos[indice] if indice < len(rotulos_pos) else f"{indice + 1}TH"
            self._desenhar_caixa_retro(
                tela, card_x + 42, y_linha - 16, w_card - 84, 34, fundo=self.COR_MADEIRA_ESCURA, bevel=False
            )
            self._desenhar_texto_retro(
                tela,
                self._fonte_ranking,
                f"{pos_txt}  {registro}",
                cor_linha,
                LARGURA_TELA // 2,
                y_linha + 1,
                centralizado=True,
            )
            y_linha += 42

        self._desenhar_texto_retro(
            tela,
            self._fonte_rotulo,
            "[R] JOGAR DE NOVO   |   [M] MENU   |   [ESC] SAIR",
            self.COR_CREME,
            LARGURA_TELA // 2,
            card_y + h_card - 36,
            centralizado=True,
        )
