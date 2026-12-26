from __future__ import annotations

import math
from abc import abstractmethod
from typing import ClassVar, TYPE_CHECKING

import pygame

from .animacao import Animacao
from .arma_bomba import ArmaBomba
from .colisor import Colisor
from .configuracoes import (
    COOLDOWN_MORDIDA_JACARE,
    DEBUG_MODE,
    DURACAO_MODO_JACARE,
    MULTIPLICADOR_VELOCIDADE_JACARE,
    SPRITE_JACARE,
    TAMANHO_CELULA,
    TAMANHO_COMBATENTE,
    TOLERANCIA_QUINA,
    VIDA_INICIAL,
)
from .entidade import Entidade
from .som import GerenciadorSom
from .spritesheet import SpriteSheet

if TYPE_CHECKING:
    from pathlib import Path
    from .arma import Arma
    from .fase import Fase


class Combatente(Entidade):
    LINHA_BAIXO = 0
    LINHA_CIMA = 1
    LINHA_LADO = 2

    _fonte_nome: ClassVar[pygame.font.Font | None] = None

    def __init__(
        self,
        nome: str,
        x: float,
        y: float,
        velocidade: float,
        caminho_sprite: str | Path,
        pais: str = "",
        id_presidente: str | None = None,
    ) -> None:
        super().__init__(x, y, TAMANHO_COMBATENTE, TAMANHO_COMBATENTE)
        self._nome: str = nome
        self._pais: str = pais
        self._id_presidente: str | None = id_presidente
        self._tag_jogador: str = ""
        self._cor_tag: tuple[int, int, int] = (255, 224, 96)
        self._velocidade: float = velocidade
        self._vida: int = VIDA_INICIAL
        self._animacoes: dict[str, Animacao] = self._criar_animacoes(caminho_sprite)
        self._animacoes_jacare: dict[str, Animacao] | None = None
        self._direcao_visual: str = "baixo"
        self._movendo: bool = False
        self._arma: Arma = ArmaBomba(2)
        # Arma padrão: volta a ser a equipada quando uma arma temporária
        # (ex.: ArmaCanhao) expira. Mantém a mesma instância para não perder
        # a contagem de munição das bombas que ainda estão no ar.
        self._arma_base: Arma = self._arma
        self._pontuacao: int = 0
        # Feedback visual e Modo Jacaré (compartilhado entre Bolsonaro e Lula ao roubar)
        self._tempo_flash_dano: float = 0.0
        self._tempo_jacare: float = 0.0
        self._duracao_jacare_total: float = DURACAO_MODO_JACARE
        self._cooldown_mordida: dict[int, float] = {}
        self._tempo_pulso: float = 0.0

    @property
    def nome(self) -> str:
        return self._nome

    @property
    def pais(self) -> str:
        return self._pais

    @property
    def id_presidente(self) -> str | None:
        return self._id_presidente

    @property
    def tag_jogador(self) -> str:
        return self._tag_jogador

    @tag_jogador.setter
    def tag_jogador(self, valor: str) -> None:
        self._tag_jogador = valor

    @property
    def cor_tag(self) -> tuple[int, int, int]:
        return self._cor_tag

    @cor_tag.setter
    def cor_tag(self, valor: tuple[int, int, int]) -> None:
        self._cor_tag = valor

    @property
    def velocidade(self) -> float:
        return self._velocidade

    @property
    def vida(self) -> int:
        return self._vida

    @vida.setter
    def vida(self, nova_vida: int) -> None:
        if nova_vida < 0:
            raise ValueError("Vida não pode ser negativa.")
        self._vida = nova_vida

    @property
    def arma(self) -> Arma:
        return self._arma

    @arma.setter
    def arma(self, nova_arma: Arma) -> None:
        self._arma = nova_arma

    @property
    def em_modo_jacare(self) -> bool:
        return self._tempo_jacare > 0

    @property
    def tempo_jacare(self) -> float:
        return self._tempo_jacare

    @property
    def poder_roubavel(self) -> str | None:
        """Identificador do poder copiável pelo Lula ('trump', 'putin', 'bolsonaro' ou None)."""
        return None

    DIRECOES_VISUAIS: ClassVar[dict[str, tuple[int, int]]] = {
        "esquerda": (-1, 0),
        "direita": (1, 0),
        "cima": (0, -1),
        "baixo": (0, 1),
    }

    @property
    def direcao_olhando(self) -> tuple[int, int]:
        """Direção para a qual o combatente está virado, como (dx, dy)."""
        return self.DIRECOES_VISUAIS[self._direcao_visual]

    def _atualizar_arma(self, dt: float) -> None:
        self._arma.atualizar(dt)
        if self._arma.expirada:
            self._arma = self._arma_base

    def coletar_item(self, tipo: str) -> None:
        if tipo == "bomba":
            self._arma_base.municao += 1
        elif tipo == "alcance":
            self._arma_base.raio += 1

    def ativar_modo_jacare(self, duracao: float = DURACAO_MODO_JACARE) -> None:
        if self._animacoes_jacare is None and SPRITE_JACARE.exists():
            self._animacoes_jacare = self._criar_animacoes(SPRITE_JACARE)
        self._tempo_jacare = max(0.0, duracao)
        self._duracao_jacare_total = max(0.01, duracao)
        self._cooldown_mordida.clear()

    def _atualizar_efeitos_combatente(self, dt: float, fase: Fase) -> None:
        self._tempo_pulso += dt
        if self._tempo_flash_dano > 0:
            self._tempo_flash_dano = max(0.0, self._tempo_flash_dano - dt)

        for chave in list(self._cooldown_mordida):
            restante = self._cooldown_mordida[chave] - dt
            if restante <= 0:
                del self._cooldown_mordida[chave]
            else:
                self._cooldown_mordida[chave] = restante

        if self._tempo_jacare > 0:
            self._tempo_jacare = max(0.0, self._tempo_jacare - dt)
            self._verificar_mordida_jacare(fase)

    def _verificar_mordida_jacare(self, fase: Fase) -> None:
        if not self.ativo or not self.em_modo_jacare:
            return
        for entidade in list(fase.entidades):
            if not isinstance(entidade, Combatente) or not entidade.ativo or entidade is self:
                continue
            alvo_id = id(entidade)
            if alvo_id in self._cooldown_mordida:
                continue
            if Colisor.verificar(self, entidade):
                entidade.receber_dano(1)
                self._cooldown_mordida[alvo_id] = COOLDOWN_MORDIDA_JACARE
                self.pontuacao += 50
                if not entidade.ativo:
                    self.pontuacao += 100
                    GerenciadorSom.instancia().tocar_fala(self.id_presidente, "vitoria")
                GerenciadorSom.instancia().tocar("mordida")
                fase.tremer(4.0, 0.14)
                fase.adicionar_texto_flutuante(
                    "NHAC! -1", entidade.x, entidade.y - 28, (124, 245, 112)
                )

    @property
    def celula(self) -> tuple[int, int]:
        """Célula (coluna, linha) que contém o centro do combatente."""
        return Colisor.obter_celula_grid(self.x, self.y)

    @property
    def pontuacao(self) -> int:
        return self._pontuacao

    @pontuacao.setter
    def pontuacao(self, nova_pontuacao: int) -> None:
        if nova_pontuacao < 0:
            nova_pontuacao = 0
        self._pontuacao = nova_pontuacao

    def _criar_animacoes(self, caminho_sprite: str | Path) -> dict[str, Animacao]:
        sprite_sheet = SpriteSheet(caminho_sprite)
        lado_direito = sprite_sheet.obter_linha(self.LINHA_LADO)
        return {
            "baixo": Animacao(sprite_sheet.obter_linha(self.LINHA_BAIXO)),
            "cima": Animacao(sprite_sheet.obter_linha(self.LINHA_CIMA)),
            "direita": Animacao(lado_direito),
            "esquerda": Animacao(SpriteSheet.espelhar(lado_direito)),
        }

    def receber_dano(self, quantidade: int) -> None:
        if quantidade < 0:
            raise ValueError("Dano não pode ser negativo.")
        if quantidade > 0:
            self._tempo_flash_dano = 0.35
            GerenciadorSom.instancia().tocar("dano")
        self.vida = max(0, self._vida - quantidade)
        if self._vida == 0:
            self.desativar()

    def _atualizar_direcao_visual(self, direcao_x: float, direcao_y: float) -> None:
        if direcao_x > 0:
            self._direcao_visual = "direita"
        elif direcao_x < 0:
            self._direcao_visual = "esquerda"
        elif direcao_y > 0:
            self._direcao_visual = "baixo"
        elif direcao_y < 0:
            self._direcao_visual = "cima"

    def _animacoes_ativas(self) -> dict[str, Animacao]:
        if self.em_modo_jacare and self._animacoes_jacare is not None:
            return self._animacoes_jacare
        return self._animacoes

    def _atualizar_animacao(self, dt: float) -> None:
        animacao = self._animacoes_ativas()[self._direcao_visual]
        if self._movendo:
            animacao.atualizar(dt)
        else:
            animacao.reiniciar()

    def _colide_deslocado(self, deslocamento_x: float, deslocamento_y: float, fase: Fase) -> bool:
        bombas_sobrepostas = {b for b in fase.bombas if Colisor.verificar(self, b)}
        self.x += deslocamento_x
        self.y += deslocamento_y
        colidiu = fase.colide_com_obstaculo(self, ignorar=bombas_sobrepostas)
        self.x -= deslocamento_x
        self.y -= deslocamento_y
        return colidiu

    def _tentar_mover(self, deslocamento_x: float, deslocamento_y: float, fase: Fase) -> bool:
        if deslocamento_x == 0 and deslocamento_y == 0:
            return False
        if self._colide_deslocado(deslocamento_x, deslocamento_y, fase):
            return False
        self.x += deslocamento_x
        self.y += deslocamento_y
        return True

    def _deslizar_na_quina(
        self, direcao_x: float, direcao_y: float, passo: float, fase: Fase
    ) -> bool:
        lateral_x, lateral_y = (0, 1) if direcao_x != 0 else (1, 0)
        for distancia in range(1, TOLERANCIA_QUINA + 1):
            for sentido in (-1, 1):
                ajuste_x = lateral_x * sentido * distancia
                ajuste_y = lateral_y * sentido * distancia
                caminho_livre = not self._colide_deslocado(
                    ajuste_x + direcao_x * passo, ajuste_y + direcao_y * passo, fase
                )
                posicao_livre = not self._colide_deslocado(ajuste_x, ajuste_y, fase)
                if caminho_livre and posicao_livre:
                    deslize = min(passo, distancia) * sentido
                    return self._tentar_mover(lateral_x * deslize, lateral_y * deslize, fase)
        return False

    @property
    def retangulo(self) -> pygame.Rect:
        return pygame.Rect(
            self.x - (self.largura / 2), self.y - (self.altura / 2), self._largura, self._altura
        )

    def mover(self, direcao_x: float, direcao_y: float, dt: float, fase: Fase) -> bool:
        self._atualizar_direcao_visual(direcao_x, direcao_y)
        mult = MULTIPLICADOR_VELOCIDADE_JACARE if self.em_modo_jacare else 1.0
        passo = self._velocidade * mult * dt

        moveu_x = self._tentar_mover(direcao_x * passo, 0, fase)
        moveu_y = self._tentar_mover(0, direcao_y * passo, fase)
        moveu = moveu_x or moveu_y

        if not moveu and (direcao_x != 0 or direcao_y != 0):
            moveu = self._deslizar_na_quina(direcao_x, direcao_y, passo, fase)

        self._movendo = moveu
        return moveu

    def desenhar(self, tela: pygame.Surface) -> None:
        # Aura no chão (jogador humano ou Modo Jacaré)
        if self.em_modo_jacare:
            pulso = int(3 * math.sin(self._tempo_pulso * 12.0))
            aura = pygame.Surface((58, 30), pygame.SRCALPHA)
            pygame.draw.ellipse(aura, (84, 240, 108, 120), (2, 2, 54, 24))
            pygame.draw.ellipse(aura, (220, 255, 160, 210), (2, 2, 54, 24), 2)
            tela.blit(aura, (int(self.x - 29), int(self.y + 10 + pulso * 0.3)))
        elif self._tag_jogador:
            aura = pygame.Surface((46, 20), pygame.SRCALPHA)
            r, g, b = self._cor_tag
            pygame.draw.ellipse(aura, (r, g, b, 95), (1, 1, 44, 18))
            pygame.draw.ellipse(aura, (r, g, b, 215), (1, 1, 44, 18), 2)
            tela.blit(aura, (int(self.x - 23), int(self.y + 13)))

        quadro = self._animacoes_ativas()[self._direcao_visual].quadro_atual
        if self._tempo_flash_dano > 0 and int(self._tempo_flash_dano * 24) % 2 == 0:
            quadro = quadro.copy()
            quadro.fill((255, 90, 90, 0), special_flags=pygame.BLEND_RGBA_ADD)

        posicao = quadro.get_rect(center=(self.x, self.y))
        tela.blit(quadro, posicao)

        if DEBUG_MODE:
            coluna, linha = Colisor.obter_celula_grid(self.x, self.y)
            pygame.draw.rect(
                tela,
                (255, 0, 0),
                (coluna * TAMANHO_CELULA, linha * TAMANHO_CELULA, TAMANHO_CELULA, TAMANHO_CELULA),
                1,
            )
            pygame.draw.rect(tela, (0, 255, 0), self.retangulo, 1)
            pygame.draw.circle(tela, (0, 0, 255), (int(self.x), int(self.y)), 3)

    @classmethod
    def _obter_fonte_nome(cls) -> pygame.font.Font:
        if cls._fonte_nome is None:
            cls._fonte_nome = pygame.font.SysFont("consolas", 11, bold=True)
        return cls._fonte_nome

    def _desenhar_bandeirinha(self, tela: pygame.Surface, x: int, y: int) -> None:
        w, h = 14, 9
        pygame.draw.rect(tela, (20, 16, 14), (x - 1, y - 1, w + 2, h + 2))
        if self._pais == "EUA":
            for i in range(5):
                cor = (214, 42, 46) if i % 2 == 0 else (246, 246, 246)
                pygame.draw.rect(tela, cor, (x, y + i * 2, w, 2 if i < 4 else 1))
            pygame.draw.rect(tela, (32, 66, 152), (x, y, 6, 5))
        elif self._pais == "RU":
            pygame.draw.rect(tela, (246, 246, 246), (x, y, w, 3))
            pygame.draw.rect(tela, (36, 86, 196), (x, y + 3, w, 3))
            pygame.draw.rect(tela, (214, 42, 46), (x, y + 6, w, 3))
        elif self._pais == "BR":
            pygame.draw.rect(tela, (24, 154, 68), (x, y, w, h))
            pygame.draw.polygon(
                tela,
                (248, 214, 42),
                [(x + w // 2, y + 1), (x + w - 2, y + h // 2), (x + w // 2, y + h - 2), (x + 2, y + h // 2)],
            )
            pygame.draw.circle(tela, (32, 72, 168), (x + w // 2, y + h // 2), 2)

    def desenhar_identificacao(self, tela: pygame.Surface) -> None:
        """Desenha nome curto, bandeirinha, tag P1/P2 e mini corações acima do boneco."""
        if not self.ativo:
            return
        fonte = self._obter_fonte_nome()
        nome_curto = self._nome.split(" (")[0]
        if self._tag_jogador:
            rotulo = f"{self._tag_jogador} {nome_curto}"
            cor_txt = self._cor_tag
        else:
            rotulo = nome_curto
            cor_txt = (248, 242, 224)

        surf_txt = fonte.render(rotulo, False, cor_txt)
        surf_sombra = fonte.render(rotulo, False, (18, 14, 12))
        tem_bandeira = self._pais in ("EUA", "RU", "BR")
        largura_total = surf_txt.get_width() + (17 if tem_bandeira else 0)
        base_x = max(8, min(int(tela.get_width() - largura_total - 8), int(self.x - largura_total / 2)))
        topo_y = int(self.y - 44)
        abaixo_dos_pes = topo_y < 52
        if abaixo_dos_pes:
            topo_y = int(self.y + 30)

        # Fundo translúcido compacto para garantir leitura sobre a grama/blocos
        placa = pygame.Surface((largura_total + 8, 15), pygame.SRCALPHA)
        placa.fill((18, 14, 12, 165))
        tela.blit(placa, (base_x - 4, topo_y - 2))
        if self._tag_jogador:
            pygame.draw.rect(tela, self._cor_tag, (base_x - 4, topo_y - 2, largura_total + 8, 15), 1)

        txt_x = base_x
        if tem_bandeira:
            self._desenhar_bandeirinha(tela, base_x, topo_y + 1)
            txt_x += 17
        tela.blit(surf_sombra, (txt_x + 1, topo_y + 1))
        tela.blit(surf_txt, (txt_x, topo_y))

        # Mini corações / pontos de vida logo abaixo do nome
        total_v = max(VIDA_INICIAL, self._vida)
        largura_v = total_v * 8 - 2
        vx0 = int(self.x - largura_v / 2)
        vy = topo_y + 14
        for i in range(total_v):
            cor_v = (236, 56, 56) if i < self._vida else (54, 46, 42)
            pygame.draw.rect(tela, (18, 14, 12), (vx0 + i * 8 - 1, vy - 1, 7, 6))
            pygame.draw.rect(tela, cor_v, (vx0 + i * 8, vy, 5, 4))

        # Barra de tempo do Modo Jacaré
        if self.em_modo_jacare:
            barra_w = 34
            bx = int(self.x - barra_w / 2)
            by = (topo_y + 22) if abaixo_dos_pes else (topo_y - 8)
            frac = max(0.0, min(1.0, self._tempo_jacare / max(0.01, self._duracao_jacare_total)))
            pygame.draw.rect(tela, (18, 14, 12), (bx - 1, by - 1, barra_w + 2, 6))
            pygame.draw.rect(tela, (96, 240, 114), (bx, by, int(barra_w * frac), 4))
        elif type(self._arma).__name__ == "ArmaCanhao":
            # Indicador luminoso de Canhão equipado
            cy_ind = (topo_y + 24) if abaixo_dos_pes else (topo_y - 6)
            pygame.draw.circle(tela, (82, 224, 255), (int(self.x), cy_ind), 4)
            pygame.draw.circle(tela, (20, 16, 14), (int(self.x), cy_ind), 4, 1)

    @abstractmethod
    def usar_habilidade(self, fase: Fase) -> None:
        pass
