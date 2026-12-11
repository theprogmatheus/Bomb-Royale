from __future__ import annotations

import math
from typing import ClassVar, TYPE_CHECKING

import pygame

from .configuracoes import ALTURA_TELA, IMAGEM_MENU, LARGURA_TELA
from .jogador import Jogador
from .poderes import CORES_PODERES, NOMES_PODERES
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
    COR_P1 = (92, 224, 255)
    COR_P2 = (255, 118, 86)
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

    _CACHE_FUNDO_MENU: ClassVar[pygame.Surface | None] = None
    _CACHE_RETRATOS: ClassVar[dict[str, pygame.Surface]] = {}
    _CACHE_QUADROS_MENU: ClassVar[dict[str, list[pygame.Surface]]] = {}

    def __init__(self) -> None:
        self._fonte_valor: pygame.font.Font = pygame.font.SysFont("consolas", 17, bold=True)
        self._fonte_compacta: pygame.font.Font = pygame.font.SysFont("consolas", 13, bold=True)
        self._fonte_rotulo: pygame.font.Font = pygame.font.SysFont("consolas", 12, bold=True)
        self._fonte_titulo: pygame.font.Font = pygame.font.SysFont("consolas", 36, bold=True)
        self._fonte_titulo_medio: pygame.font.Font = pygame.font.SysFont("consolas", 26, bold=True)
        self._fonte_contagem: pygame.font.Font = pygame.font.SysFont("consolas", 64, bold=True)
        self._fonte_ranking: pygame.font.Font = pygame.font.SysFont("consolas", 18, bold=True)
        self._barra_base: pygame.Surface = self._criar_barra_rustica()
        self._fundo_menu: pygame.Surface | None = self._carregar_fundo_menu()
        self._retratos: dict[str, pygame.Surface] = self._carregar_retratos()
        self._quadros_menu: dict[str, list[pygame.Surface]] = self._carregar_quadros_menu()

    def _carregar_fundo_menu(self) -> pygame.Surface | None:
        if HUD._CACHE_FUNDO_MENU is not None:
            return HUD._CACHE_FUNDO_MENU
        if not IMAGEM_MENU.exists():
            return None
        imagem = pygame.image.load(IMAGEM_MENU).convert()
        if imagem.get_size() != (LARGURA_TELA, ALTURA_TELA):
            escala = max(LARGURA_TELA / imagem.get_width(), ALTURA_TELA / imagem.get_height())
            novo = (int(imagem.get_width() * escala) + 1, int(imagem.get_height() * escala) + 1)
            imagem = pygame.transform.smoothscale(imagem, novo)
            recorte = pygame.Rect(0, 0, LARGURA_TELA, ALTURA_TELA)
            recorte.center = imagem.get_rect().center
            imagem = imagem.subsurface(recorte).copy()
        HUD._CACHE_FUNDO_MENU = imagem
        return imagem

    def _carregar_retratos(self) -> dict[str, pygame.Surface]:
        if HUD._CACHE_RETRATOS:
            return HUD._CACHE_RETRATOS
        retratos: dict[str, pygame.Surface] = {}
        alvo_w, alvo_h = 172, 134
        for chave, dados in Jogador.PRESIDENTES.items():
            caminho = dados["retrato"]
            if caminho.exists():  # type: ignore[union-attr]
                img = pygame.image.load(caminho).convert()  # type: ignore[arg-type]
                escala = max(alvo_w / img.get_width(), alvo_h / img.get_height())
                nw = max(alvo_w, int(img.get_width() * escala))
                nh = max(alvo_h, int(img.get_height() * escala))
                img = pygame.transform.smoothscale(img, (nw, nh))
                # Recorte levemente puxado para o topo para valorizar rosto e bandeira
                cx = max(0, (nw - alvo_w) // 2)
                cy = max(0, min(nh - alvo_h, int((nh - alvo_h) * 0.28)))
                retratos[chave] = img.subsurface(pygame.Rect(cx, cy, alvo_w, alvo_h)).copy()
        HUD._CACHE_RETRATOS = retratos
        return retratos

    def _carregar_quadros_menu(self) -> dict[str, list[pygame.Surface]]:
        if HUD._CACHE_QUADROS_MENU:
            return HUD._CACHE_QUADROS_MENU
        quadros: dict[str, list[pygame.Surface]] = {}
        for chave, dados in Jogador.PRESIDENTES.items():
            caminho_sprite = dados["sprite"]
            linha = SpriteSheet(caminho_sprite).obter_linha(0)  # type: ignore[arg-type]
            anim: list[pygame.Surface] = []
            for q in linha:
                escala = 52 / max(1, q.get_height())
                larg = max(1, int(q.get_width() * escala))
                anim.append(pygame.transform.scale(q, (larg, 52)))
            quadros[chave] = anim
        HUD._CACHE_QUADROS_MENU = quadros
        return quadros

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

        pygame.draw.rect(surf, (0, 0, 0, 120), (3, 3, largura - 3, altura))
        pygame.draw.rect(surf, self.COR_MADEIRA_MEDIA, (0, 0, largura, altura))
        for y in range(4, altura - 4, 6):
            pygame.draw.line(surf, self.COR_MADEIRA_ESCURA, (4, y), (largura - 5, y), 1)

        pygame.draw.rect(surf, self.COR_PRETO, (0, 0, largura, altura), 2)
        pygame.draw.line(surf, self.COR_BEVEL_TOPO, (2, 2), (largura - 3, 2), 2)
        pygame.draw.line(surf, self.COR_BEVEL_TOPO, (2, 2), (2, altura - 3), 2)
        pygame.draw.line(surf, self.COR_MADEIRA_ESCURA, (2, altura - 3), (largura - 3, altura - 3), 2)
        pygame.draw.line(surf, self.COR_MADEIRA_ESCURA, (largura - 3, 2), (largura - 3, altura - 3), 2)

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

    def _quebrar_texto(
        self, texto: str, fonte: pygame.font.Font, largura_max: int
    ) -> list[str]:
        palavras = texto.split()
        linhas: list[str] = []
        atual = ""
        for palavra in palavras:
            teste = f"{atual} {palavra}".strip()
            if fonte.size(teste)[0] <= largura_max or not atual:
                atual = teste
            else:
                linhas.append(atual)
                atual = palavra
        if atual:
            linhas.append(atual)
        return linhas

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
        self, jogador: Combatente, compacto: bool = False
    ) -> tuple[str, tuple[int, int, int]]:
        tecla = getattr(jogador, "rotulo_tecla_habilidade", "E")
        if getattr(jogador, "em_modo_jacare", False):
            t_jac = math.ceil(getattr(jogador, "tempo_jacare", 0.0))
            return (f"JAC {t_jac}s" if compacto else f"JACARÉ {t_jac}s"), self.COR_VERDE

        roubada = getattr(jogador, "habilidade_roubada", None)
        if roubada in NOMES_PODERES:
            nome_r = NOMES_PODERES[roubada]
            return f"{tecla} {nome_r}!", CORES_PODERES.get(roubada, self.COR_AMARELO)

        tempo_recarga = getattr(jogador, "tempo_recarga_habilidade", None)
        if tempo_recarga is None:
            tempo_recarga = getattr(jogador, "_tempo_recarga_habilidade", None)
        if isinstance(tempo_recarga, (int, float)) and not isinstance(tempo_recarga, bool):
            if tempo_recarga > 0:
                return f"{tecla} {math.ceil(tempo_recarga)}s", self.COR_LARANJA
            classe = getattr(jogador, "classe", "")
            if classe == "lula":
                alvo = getattr(jogador, "alvo_roubo_atual", None)
                if alvo in NOMES_PODERES and not compacto:
                    return f"{tecla} +{NOMES_PODERES[alvo]}", self.COR_AMARELO
                return f"{tecla} ROUBAR", self.COR_AMARELO
            if classe in NOMES_PODERES:
                return f"{tecla} {NOMES_PODERES[classe]}", CORES_PODERES.get(classe, self.COR_VERDE)
            return f"{tecla} OK", self.COR_VERDE

        pronta = getattr(jogador, "habilidade_pronta", None)
        if isinstance(pronta, bool):
            return (f"{tecla} OK", self.COR_VERDE) if pronta else (f"{tecla} ...", self.COR_LARANJA)

        return f"{tecla} --", self.COR_CINZA

    # --- HUD IN-GAME 1 JOGADOR -------------------------------------------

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
        w_vida = 14 + total_vidas * 28
        w_pontos = 132
        nome_arma, texto_municao, tempo_restante, eh_canhao = self._info_arma(jogador)
        w_arma = 200 if tempo_restante is not None else 160
        texto_hab, cor_hab = self._info_habilidade(jogador)
        w_hab = 152
        w_vivos = 84 if vivos is not None else 0

        margem_interna = self.MARGEM_X + 14
        largura_util = LARGURA_TELA - margem_interna * 2
        larguras = [w_vida, w_pontos, w_arma, w_hab] + ([w_vivos] if vivos is not None else [])
        espaco = max(6, (largura_util - sum(larguras)) // max(1, len(larguras) - 1))

        # 1. Vidas
        x_vida = margem_interna
        self._desenhar_caixa_retro(tela, x_vida, caixa_y, w_vida, caixa_h)
        for indice in range(total_vidas):
            sprite = self.SPRITE_CORACAO_CHEIO if indice < jogador.vida else self.SPRITE_CORACAO_VAZIO
            sx = x_vida + 8 + indice * 28
            sy = centro_y - (len(sprite) * 2) // 2
            self._desenhar_pixel_art(tela, sprite, sx, sy, escala=2)

        # 2. Pontuação
        pontos = placar.obter_pontos(jogador.nome)
        x_pontos = x_vida + w_vida + espaco
        self._desenhar_caixa_retro(tela, x_pontos, caixa_y, w_pontos, caixa_h)
        self._desenhar_pixel_art(
            tela, self.SPRITE_MOEDA, x_pontos + 8, centro_y - (len(self.SPRITE_MOEDA) * 2) // 2, escala=2
        )
        self._desenhar_texto_retro(
            tela,
            self._fonte_valor,
            f"{pontos:06d}",
            self.COR_AMARELO,
            x_pontos + 34,
            centro_y + 1,
            alinhar_centro_y=True,
        )

        # 3. Arma
        x_arma = x_pontos + w_pontos + espaco
        self._desenhar_caixa_retro(tela, x_arma, caixa_y, w_arma, caixa_h)
        sprite_arma = self.SPRITE_CANHAO if eh_canhao else self.SPRITE_BOMBA
        self._desenhar_pixel_art(
            tela, sprite_arma, x_arma + 7, centro_y - (len(sprite_arma) * 2) // 2, escala=2
        )
        cor_arma = self.COR_CIANO if eh_canhao else self.COR_CREME
        texto_arma = f"{nome_arma} x{texto_municao}"
        if tempo_restante is not None:
            texto_arma += f" {int(tempo_restante)}s"
        self._desenhar_texto_retro(
            tela, self._fonte_valor, texto_arma, cor_arma, x_arma + 35, centro_y + 1, alinhar_centro_y=True
        )

        # 4. Habilidade especial
        x_hab = x_arma + w_arma + espaco
        self._desenhar_caixa_retro(tela, x_hab, caixa_y, w_hab, caixa_h)
        self._desenhar_pixel_art(
            tela, self.SPRITE_RAIO, x_hab + 7, centro_y - (len(self.SPRITE_RAIO) * 2) // 2, escala=2
        )
        self._desenhar_texto_retro(
            tela, self._fonte_compacta, texto_hab, cor_hab, x_hab + 28, centro_y + 1, alinhar_centro_y=True
        )

        # 5. Sobreviventes
        if vivos is not None:
            x_vivos = LARGURA_TELA - margem_interna - w_vivos
            self._desenhar_caixa_retro(tela, x_vivos, caixa_y, w_vivos, caixa_h)
            self._desenhar_pixel_art(
                tela, self.SPRITE_BOMBER, x_vivos + 8, centro_y - (len(self.SPRITE_BOMBER) * 2) // 2, escala=2
            )
            self._desenhar_texto_retro(
                tela, self._fonte_valor, f"x{vivos}", self.COR_CREME, x_vivos + 36, centro_y + 1, alinhar_centro_y=True
            )

    # --- HUD IN-GAME 2 JOGADORES LOCAL -----------------------------------

    def _desenhar_slot_coop(
        self,
        tela: pygame.Surface,
        x: int,
        y: int,
        w: int,
        h: int,
        tag: str,
        cor_tag: tuple[int, int, int],
        jogador: Combatente,
        placar: Placar,
    ) -> None:
        self._desenhar_caixa_retro(tela, x, y, w, h)
        pygame.draw.rect(tela, cor_tag, (x, y, w, h), 2)
        centro_y = y + h // 2

        # Tag P1 / P2
        pygame.draw.rect(tela, cor_tag, (x + 2, y + 2, 28, h - 4))
        surf_tag = self._fonte_compacta.render(tag, False, self.COR_PRETO)
        tela.blit(surf_tag, surf_tag.get_rect(center=(x + 16, centro_y)))

        if not jogador.ativo:
            self._desenhar_texto_retro(
                tela,
                self._fonte_compacta,
                "ELIMINADO",
                self.COR_VERMELHO,
                x + 36 + (w - 38) // 2,
                centro_y + 1,
                centralizado=True,
            )
            return

        # Corações mini (escala 1 -> 13x11)
        cur_x = x + 35
        total_v = max(3, jogador.vida)
        for i in range(total_v):
            sprite = self.SPRITE_CORACAO_CHEIO if i < jogador.vida else self.SPRITE_CORACAO_VAZIO
            self._desenhar_pixel_art(tela, sprite, cur_x + i * 15, centro_y - 5, escala=1)
        cur_x += total_v * 15 + 6

        # Arma curta
        _, texto_municao, tempo_restante, eh_canhao = self._info_arma(jogador)
        if eh_canhao:
            t_txt = f" {int(tempo_restante)}s" if tempo_restante is not None else ""
            txt_arma = f"CNH{t_txt}"
            cor_arma = self.COR_CIANO
        else:
            txt_arma = f"BMBx{texto_municao}"
            cor_arma = self.COR_CREME
        self._desenhar_texto_retro(
            tela, self._fonte_compacta, txt_arma, cor_arma, cur_x, centro_y + 1, alinhar_centro_y=True
        )
        cur_x += 72

        # Habilidade
        texto_hab, cor_hab = self._info_habilidade(jogador, compacto=True)
        self._desenhar_texto_retro(
            tela, self._fonte_compacta, texto_hab, cor_hab, cur_x, centro_y + 1, alinhar_centro_y=True
        )

        # Pontos alinhados à direita
        pts = placar.obter_pontos(jogador.nome)
        pts_surf = self._fonte_compacta.render(f"{pts:04d}p", False, self.COR_AMARELO)
        self._desenhar_texto_retro(
            tela,
            self._fonte_compacta,
            f"{pts:04d}p",
            self.COR_AMARELO,
            x + w - pts_surf.get_width() - 8,
            centro_y + 1,
            alinhar_centro_y=True,
        )

    def desenhar_coop(
        self,
        tela: pygame.Surface,
        p1: Combatente,
        p2: Combatente,
        placar: Placar,
        vivos: int | None = None,
    ) -> None:
        tela.blit(self._barra_base, (self.MARGEM_X, self.MARGEM_Y))
        caixa_y = self.MARGEM_Y + 6
        caixa_h = self.ALTURA_BARRA - 12
        centro_y = self.MARGEM_Y + self.ALTURA_BARRA // 2

        margem = self.MARGEM_X + 12
        w_vivos = 66
        w_slot = (LARGURA_TELA - margem * 2 - w_vivos - 16) // 2

        self._desenhar_slot_coop(tela, margem, caixa_y, w_slot, caixa_h, "P1", self.COR_P1, p1, placar)

        x_vivos = margem + w_slot + 8
        self._desenhar_caixa_retro(tela, x_vivos, caixa_y, w_vivos, caixa_h)
        self._desenhar_pixel_art(
            tela, self.SPRITE_BOMBER, x_vivos + 6, centro_y - 9, escala=2
        )
        self._desenhar_texto_retro(
            tela,
            self._fonte_compacta,
            f"x{vivos or 0}",
            self.COR_CREME,
            x_vivos + 32,
            centro_y + 1,
            alinhar_centro_y=True,
        )

        x_p2 = x_vivos + w_vivos + 8
        self._desenhar_slot_coop(tela, x_p2, caixa_y, w_slot, caixa_h, "P2", self.COR_P2, p2, placar)

    # --- CONTAGEM REGRESSIVA DE INÍCIO -----------------------------------

    def desenhar_contagem_inicial(self, tela: pygame.Surface, tempo_restante: float) -> None:
        if tempo_restante > 1.1:
            texto, cor = "3", self.COR_AMARELO
        elif tempo_restante > 0.55:
            texto, cor = "2", self.COR_LARANJA
        elif tempo_restante > 0.15:
            texto, cor = "1", self.COR_VERMELHO
        else:
            texto, cor = "BOMBA!", self.COR_VERDE

        w_box = 280 if len(texto) > 1 else 130
        h_box = 96
        bx = (LARGURA_TELA - w_box) // 2
        by = (ALTURA_TELA - h_box) // 2
        self._desenhar_painel_translucido(tela, bx, by, w_box, h_box, alpha=215)
        self._desenhar_texto_retro(
            tela,
            self._fonte_contagem,
            texto,
            cor,
            LARGURA_TELA // 2,
            ALTURA_TELA // 2 + 2,
            centralizado=True,
        )

    # --- MOLDURAS & PAINÉIS ----------------------------------------------

    def _desenhar_moldura_card(
        self, tela: pygame.Surface, card_x: int, card_y: int, w_card: int, h_card: int
    ) -> None:
        pygame.draw.rect(tela, (0, 0, 0), (card_x + 6, card_y + 6, w_card, h_card))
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

        self._desenhar_caixa_retro(tela, card_x + 18, card_y + 18, w_card - 36, h_card - 36)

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

    # --- HITBOXES DO HUB INICIAL -----------------------------------------

    def obter_botao_som(self) -> pygame.Rect:
        return pygame.Rect(LARGURA_TELA - 118, 14, 102, 28)

    def obter_botoes_modo(self) -> list[pygame.Rect]:
        return [
            pygame.Rect(184, 96, 224, 40),
            pygame.Rect(432, 96, 224, 40),
        ]

    def obter_cards_presidentes(self) -> list[pygame.Rect]:
        card_w, card_h = 192, 232
        espaco = 12
        inicio_x = (LARGURA_TELA - (card_w * 4 + espaco * 3)) // 2
        return [
            pygame.Rect(inicio_x + i * (card_w + espaco), 148, card_w, card_h)
            for i in range(4)
        ]

    def obter_botoes_menu(self) -> list[pygame.Rect]:
        return [
            pygame.Rect((LARGURA_TELA - 380) // 2, 474, 380, 48),
            pygame.Rect((LARGURA_TELA - 240) // 2, 530, 240, 38),
        ]

    # --- HUB INICIAL (4 PRESIDENTES + BANDEIRAS + 1P / 2P LOCAL) ---------

    def desenhar_menu_inicial(
        self,
        tela: pygame.Surface,
        opcao_selecionada: int = 0,
        classe_selecionada: str = "trump",
        num_jogadores: int = 1,
        classe_selecionada_p2: str = "putin",
        tempo_anim: float = 0.0,
        som_mutado: bool = False,
    ) -> None:
        if self._fundo_menu is not None:
            tela.blit(self._fundo_menu, (0, 0))
            veu = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)
            veu.fill((10, 8, 12, 125))
            tela.blit(veu, (0, 0))
        else:
            overlay = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)
            overlay.fill(self.COR_OVERLAY)
            tela.blit(overlay, (0, 0))

        centro_x = LARGURA_TELA // 2

        # Cabeçalho arcade
        self._desenhar_pixel_art(tela, self.SPRITE_BOMBA, centro_x - 210, 22, escala=3)
        self._desenhar_pixel_art(tela, self.SPRITE_BOMBA, centro_x + 174, 22, escala=3)
        self._desenhar_texto_retro(
            tela, self._fonte_titulo, "BOMB ROYALE", self.COR_AMARELO, centro_x, 42, centralizado=True
        )
        self._desenhar_texto_retro(
            tela,
            self._fonte_rotulo,
            "=== CÚPULA DAS BOMBAS ===",
            self.COR_BEVEL_TOPO,
            centro_x,
            74,
            centralizado=True,
        )

        # Botão de som no canto superior direito
        rect_som = self.obter_botao_som()
        self._desenhar_caixa_retro(
            tela, rect_som.x, rect_som.y, rect_som.w, rect_som.h, fundo=self.COR_MADEIRA_ESCURA, bevel=False
        )
        pygame.draw.rect(tela, self.COR_CINZA if som_mutado else self.COR_VERDE, rect_som, 2)
        self._desenhar_texto_retro(
            tela,
            self._fonte_rotulo,
            "SOM: OFF" if som_mutado else "SOM: ON",
            self.COR_CINZA if som_mutado else self.COR_VERDE,
            rect_som.centerx,
            rect_som.centery,
            centralizado=True,
        )

        # Seletor de modalidade: 1 JOGADOR | 2 JOGADORES LOCAL
        rotulos_modo = ["1 JOGADOR", "2 JOGADORES LOCAL"]
        for idx, (rect_m, rotulo_m) in enumerate(zip(self.obter_botoes_modo(), rotulos_modo)):
            ativo = (idx + 1) == num_jogadores
            fundo = self.COR_MADEIRA_CLARA if ativo else self.COR_MADEIRA_ESCURA
            self._desenhar_caixa_retro(
                tela, rect_m.x, rect_m.y, rect_m.w, rect_m.h, fundo=fundo, bevel=False
            )
            borda = self.COR_AMARELO if ativo else self.COR_PAINEL_BORDA
            pygame.draw.rect(tela, borda, rect_m, 3 if ativo else 2)
            cor_txt = self.COR_AMARELO if ativo else self.COR_PRATA
            txt = f"> {rotulo_m} <" if ativo else rotulo_m
            self._desenhar_texto_retro(
                tela, self._fonte_compacta, txt, cor_txt, rect_m.centerx, rect_m.centery + 1, centralizado=True
            )

        # 4 Cards dos Presidentes com retratos de cara brava + bandeira ao fundo
        chaves = list(Jogador.PRESIDENTES)
        if classe_selecionada not in chaves:
            classe_selecionada = chaves[0]
        if classe_selecionada_p2 not in chaves:
            classe_selecionada_p2 = chaves[1]

        frame_idx = int(tempo_anim * 7.0) % 6
        for chave, rect_card in zip(chaves, self.obter_cards_presidentes()):
            dados = Jogador.PRESIDENTES[chave]
            eh_p1 = chave == classe_selecionada
            eh_p2 = num_jogadores == 2 and chave == classe_selecionada_p2
            selecionado = eh_p1 or eh_p2

            self._desenhar_painel_translucido(
                tela, rect_card.x, rect_card.y, rect_card.w, rect_card.h, alpha=225 if selecionado else 190
            )
            if eh_p1:
                pygame.draw.rect(tela, self.COR_P1, rect_card, 3)
            elif eh_p2:
                pygame.draw.rect(tela, self.COR_P2, rect_card, 3)

            # Retrato 16-bit (cara brava + bandeira)
            retrato = self._retratos.get(chave)
            rx = rect_card.x + 10
            ry = rect_card.y + 10
            if retrato is not None:
                tela.blit(retrato, (rx, ry))
                pygame.draw.rect(tela, self.COR_PRETO, (rx, ry, retrato.get_width(), retrato.get_height()), 2)
                if selecionado:
                    pygame.draw.rect(
                        tela,
                        self.COR_P1 if eh_p1 else self.COR_P2,
                        (rx - 1, ry - 1, retrato.get_width() + 2, retrato.get_height() + 2),
                        2,
                    )

            # Badge P1 / P2 / BOT no canto superior esquerdo do retrato
            if eh_p1:
                badge_txt, badge_cor = ("P1" if num_jogadores == 2 else "VOCÊ"), self.COR_P1
            elif eh_p2:
                badge_txt, badge_cor = "P2", self.COR_P2
            else:
                badge_txt, badge_cor = "BOT", (86, 78, 72)

            badge_w = 48 if len(badge_txt) > 3 else 34
            pygame.draw.rect(tela, self.COR_PRETO, (rx + 4, ry + 4, badge_w, 20))
            pygame.draw.rect(tela, badge_cor, (rx + 5, ry + 5, badge_w - 2, 18))
            if selecionado:
                surf_badge = self._fonte_rotulo.render(badge_txt, False, self.COR_PRETO)
                tela.blit(surf_badge, surf_badge.get_rect(center=(rx + 4 + badge_w // 2, ry + 14)))
            else:
                self._desenhar_texto_retro(
                    tela,
                    self._fonte_rotulo,
                    badge_txt,
                    self.COR_CREME,
                    rx + 4 + badge_w // 2,
                    ry + 14,
                    centralizado=True,
                )

            # Mini bonequinho pixel-art animado no canto inferior direito do retrato
            quadros = self._quadros_menu.get(chave)
            if quadros:
                q_atual = quadros[frame_idx if selecionado else 0]
                fundo_mini = pygame.Surface((46, 56), pygame.SRCALPHA)
                fundo_mini.fill((16, 12, 10, 170))
                mx = rx + 172 - 48
                my = ry + 134 - 58
                tela.blit(fundo_mini, (mx, my))
                pygame.draw.rect(tela, self.COR_BEVEL_TOPO if selecionado else self.COR_PRETO, (mx, my, 46, 56), 1)
                tela.blit(q_atual, q_atual.get_rect(center=(mx + 23, my + 28)))

            # Nome do presidente + país
            nome_exib = str(dados["nome"]).upper()
            pais_exib = str(dados["pais"])
            cor_nome = self.COR_AMARELO if selecionado else self.COR_CREME
            self._desenhar_texto_retro(
                tela,
                self._fonte_compacta,
                nome_exib,
                cor_nome,
                rect_card.centerx,
                rect_card.y + 162,
                centralizado=True,
            )
            self._desenhar_texto_retro(
                tela,
                self._fonte_rotulo,
                f"[{pais_exib}]",
                self.COR_PRATA,
                rect_card.centerx,
                rect_card.y + 180,
                centralizado=True,
            )

            # Pill do Poder + CD
            poder_txt = f"{dados['poder']} • {dados['cooldown_txt']}"
            cor_poder = dados["cor"]
            self._desenhar_caixa_retro(
                tela,
                rect_card.x + 12,
                rect_card.y + 194,
                rect_card.w - 24,
                26,
                fundo=self.COR_MADEIRA_ESCURA,
                bevel=False,
            )
            self._desenhar_texto_retro(
                tela,
                self._fonte_compacta,
                poder_txt,
                cor_poder,  # type: ignore[arg-type]
                rect_card.centerx,
                rect_card.y + 207,
                centralizado=True,
            )

        # Faixa de descrição da(s) habilidade(s) selecionada(s)
        if num_jogadores == 2:
            d1 = Jogador.PRESIDENTES[classe_selecionada]
            d2 = Jogador.PRESIDENTES[classe_selecionada_p2]
            w_desc = 396
            for box_x, cor_b, tag_p, dados_p in (
                (18, self.COR_P1, "P1", d1),
                (18 + w_desc + 12, self.COR_P2, "P2", d2),
            ):
                self._desenhar_painel_translucido(tela, box_x, 392, w_desc, 70, alpha=215)
                pygame.draw.rect(tela, cor_b, (box_x, 392, w_desc, 70), 2)
                self._desenhar_texto_retro(
                    tela,
                    self._fonte_compacta,
                    f"{tag_p}: {str(dados_p['nome']).upper()}  [{dados_p['poder']} • {dados_p['cooldown_txt']}]",
                    cor_b,
                    box_x + w_desc // 2,
                    410,
                    centralizado=True,
                )
                texto_desc = str(dados_p["descricao"]).split(" • CD")[0]
                linhas_desc = self._quebrar_texto(texto_desc, self._fonte_rotulo, w_desc - 24)
                y_l = 432 if len(linhas_desc) > 1 else 440
                for linha_txt in linhas_desc[:2]:
                    self._desenhar_texto_retro(
                        tela,
                        self._fonte_rotulo,
                        linha_txt,
                        self.COR_CREME,
                        box_x + w_desc // 2,
                        y_l,
                        centralizado=True,
                    )
                    y_l += 16
        else:
            d1 = Jogador.PRESIDENTES[classe_selecionada]
            self._desenhar_painel_translucido(tela, 18, 392, LARGURA_TELA - 36, 70, alpha=215)
            pygame.draw.rect(tela, self.COR_P1, (18, 392, LARGURA_TELA - 36, 70), 2)
            self._desenhar_texto_retro(
                tela,
                self._fonte_ranking,
                f"PODER [E] DE {str(d1['nome']).upper()}: {d1['poder']}",
                d1["cor"],  # type: ignore[arg-type]
                centro_x,
                414,
                centralizado=True,
            )
            self._desenhar_texto_retro(
                tela,
                self._fonte_compacta,
                str(d1["descricao"]),
                self.COR_CREME,
                centro_x,
                443,
                centralizado=True,
            )

        # Botões principais (INICIAR BATALHA / SAIR)
        opcoes = ["INICIAR BATALHA", "SAIR"]
        for indice, (rect, rotulo) in enumerate(zip(self.obter_botoes_menu(), opcoes)):
            selecionado = indice == opcao_selecionada
            fundo = self.COR_MADEIRA_CLARA if selecionado else self.COR_MADEIRA_ESCURA
            self._desenhar_caixa_retro(tela, rect.x, rect.y, rect.w, rect.h, fundo=fundo, bevel=False)
            if selecionado:
                pygame.draw.rect(tela, self.COR_AMARELO, rect, 3)
                cor_texto = self.COR_AMARELO if indice == 0 else self.COR_VERMELHO
                texto = f"> {rotulo} <"
            else:
                cor_texto = self.COR_CREME
                texto = rotulo
            self._desenhar_texto_retro(
                tela, self._fonte_ranking, texto, cor_texto, rect.centerx, rect.centery + 1, centralizado=True
            )

        # Rodapé de controles dinâmico (1P ou 2P)
        self._desenhar_painel_translucido(tela, 18, 580, LARGURA_TELA - 36, 134, alpha=205)
        self._desenhar_texto_retro(
            tela, self._fonte_compacta, "CONTROLES", self.COR_BEVEL_TOPO, centro_x, 598, centralizado=True
        )
        if num_jogadores == 2:
            self._desenhar_texto_retro(
                tela,
                self._fonte_compacta,
                "P1:  [W/A/S/D] MOVER   |   [ESPAÇO] BOMBA / CANHÃO   |   [E] PODER",
                self.COR_P1,
                centro_x,
                626,
                centralizado=True,
            )
            self._desenhar_texto_retro(
                tela,
                self._fonte_compacta,
                "P2:  [SETAS] MOVER     |   [ENTER] BOMBA / CANHÃO    |   [R-SHIFT] PODER",
                self.COR_P2,
                centro_x,
                654,
                centralizado=True,
            )
            self._desenhar_texto_retro(
                tela,
                self._fonte_rotulo,
                "HUB: P1 [A/D ou Clique Esq]  |  P2 [SETAS ou Clique Dir]  |  [1/2] Modo  |  [ESC] Pausar",
                self.COR_AMARELO,
                centro_x,
                688,
                centralizado=True,
            )
        else:
            self._desenhar_texto_retro(
                tela,
                self._fonte_compacta,
                "[WASD / SETAS] MOVER   |   [ESPAÇO] BOMBA / CANHÃO   |   [E] PODER ESPECIAL",
                self.COR_CREME,
                centro_x,
                630,
                centralizado=True,
            )
            self._desenhar_texto_retro(
                tela,
                self._fonte_compacta,
                "[ESC] PAUSAR   |   [R] REINICIAR NO FIM   |   [M] SOM ON/OFF NO MENU",
                self.COR_PRATA,
                centro_x,
                658,
                centralizado=True,
            )
            self._desenhar_texto_retro(
                tela,
                self._fonte_rotulo,
                "HUB: [A/D ou Clique] Escolher Presidente  |  [1/2] 1P ou 2P Local  |  [ENTER] Iniciar",
                self.COR_AMARELO,
                centro_x,
                688,
                centralizado=True,
            )

    # --- PAUSA & FIM DE JOGO ---------------------------------------------

    def obter_botoes_pausa(self) -> list[pygame.Rect]:
        w_card = 430
        h_card = 372
        card_y = (ALTURA_TELA - h_card) // 2
        w_btn = 310
        h_btn = 44
        btn_x = (LARGURA_TELA - w_btn) // 2
        return [
            pygame.Rect(btn_x, card_y + 110, w_btn, h_btn),
            pygame.Rect(btn_x, card_y + 164, w_btn, h_btn),
            pygame.Rect(btn_x, card_y + 218, w_btn, h_btn),
            pygame.Rect(btn_x, card_y + 272, w_btn, h_btn),
        ]

    def desenhar_pausa(
        self, tela: pygame.Surface, opcao_selecionada: int = 0, som_mutado: bool = False
    ) -> None:
        overlay = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)
        overlay.fill(self.COR_OVERLAY)
        tela.blit(overlay, (0, 0))

        w_card = 430
        h_card = 372
        card_x = (LARGURA_TELA - w_card) // 2
        card_y = (ALTURA_TELA - h_card) // 2
        self._desenhar_moldura_card(tela, card_x, card_y, w_card, h_card)

        centro_x = LARGURA_TELA // 2
        self._desenhar_texto_retro(
            tela, self._fonte_titulo, "PAUSADO", self.COR_AMARELO, centro_x, card_y + 54, centralizado=True
        )
        self._desenhar_texto_retro(
            tela,
            self._fonte_rotulo,
            "[ESC] VOLTAR AO JOGO",
            self.COR_BEVEL_TOPO,
            centro_x,
            card_y + 88,
            centralizado=True,
        )

        opcoes = [
            "CONTINUAR",
            "SOM: MUDO" if som_mutado else "SOM: LIGADO",
            "MENU INICIAL",
            "SAIR DO JOGO",
        ]
        for indice, (rect, rotulo) in enumerate(zip(self.obter_botoes_pausa(), opcoes)):
            selecionado = indice == opcao_selecionada
            fundo = self.COR_MADEIRA_CLARA if selecionado else self.COR_MADEIRA_ESCURA
            self._desenhar_caixa_retro(tela, rect.x, rect.y, rect.width, rect.height, fundo=fundo, bevel=False)
            if selecionado:
                pygame.draw.rect(tela, self.COR_AMARELO, rect, 2)
                cor_texto = self.COR_VERMELHO if indice == 3 else self.COR_AMARELO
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
        w_card = 540
        h_card = max(320, 228 + len(ranking) * 42)
        card_x = (LARGURA_TELA - w_card) // 2
        card_y = (ALTURA_TELA - h_card) // 2
        self._desenhar_moldura_card(tela, card_x, card_y, w_card, h_card)

        fonte_tit = self._fonte_titulo if len(titulo) <= 16 else self._fonte_titulo_medio
        self._desenhar_texto_retro(
            tela, fonte_tit, titulo.upper(), cor_titulo, LARGURA_TELA // 2, card_y + 62, centralizado=True
        )
        self._desenhar_texto_retro(
            tela,
            self._fonte_rotulo,
            "=== PLACAR DA CÚPULA ===",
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
                tela, card_x + 36, y_linha - 16, w_card - 72, 34, fundo=self.COR_MADEIRA_ESCURA, bevel=False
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
