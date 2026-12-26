from __future__ import annotations

import random
from collections.abc import Container
from pathlib import Path
from typing import ClassVar, TYPE_CHECKING

import pygame

from .arma_canhao import ArmaCanhao
from .bloco import Bloco
from .bomba import Bomba
from .canhao_pickup import CanhaoPickup
from .colisor import Colisor
from .combatente import Combatente
from .configuracoes import (
    ALTURA_TELA,
    CHANCE_ITEM,
    COLUNAS,
    IMAGEM_FUNDO,
    INTERVALO_FALA_AMBIENTE_MAX,
    INTERVALO_FALA_AMBIENTE_MIN,
    INTERVALO_FALA_INICIAL_MAX,
    INTERVALO_FALA_INICIAL_MIN,
    LARGURA_TELA,
    LINHAS,
    TAMANHO_CELULA,
)
from .efeitos import TextoFlutuante
from .fumaca import Fumaca
from .item import Item
from .mapa import Mapa, TipoCelula
from .som import GerenciadorSom
from .temas import TemaMapa, obter_tema_mapa

if TYPE_CHECKING:
    from .entidade import Entidade


class Fase:
    # Segundos que o canhão demora para reaparecer depois de sair de jogo.
    TEMPO_RESPAWN_CANHAO: ClassVar[float] = 10.0
    _FUNDOS_CACHE: ClassVar[dict[Path, pygame.Surface]] = {}

    def __init__(self, mapa: Mapa) -> None:
        self._mapa: Mapa = mapa
        self._tema: TemaMapa = obter_tema_mapa(mapa.nome)
        self._entidades: list[Entidade] = []
        self._textos_flutuantes: list[TextoFlutuante] = []
        self._tempo_tremor: float = 0.0
        self._intensidade_tremor: float = 0.0
        self._tempo_respawn_canhao: float = self.TEMPO_RESPAWN_CANHAO
        self._tempo_proxima_fala: float = random.uniform(
            INTERVALO_FALA_INICIAL_MIN, INTERVALO_FALA_INICIAL_MAX
        )
        self._ultimo_presidente_falando: str | None = None
        self._fundo: pygame.Surface = self._carregar_fundo()
        self._criar_arena()
        self._criar_canhao_pickup()

    @property
    def mapa(self) -> Mapa:
        return self._mapa

    @property
    def tema(self) -> TemaMapa:
        return self._tema

    @property
    def entidades(self) -> list[Entidade]:
        return self._entidades

    @property
    def blocos(self) -> list[Bloco]:
        return [e for e in self._entidades if isinstance(e, Bloco) and e.ativo]

    @property
    def bombas(self) -> list[Bomba]:
        return [e for e in self._entidades if isinstance(e, Bomba) and e.ativo]

    def adicionar_texto_flutuante(
        self,
        texto: str,
        x: float,
        y: float,
        cor: tuple[int, int, int] = (255, 224, 96),
        duracao: float = 1.05,
    ) -> None:
        self._textos_flutuantes.append(TextoFlutuante(texto, x, y, cor, duracao))

    def tremer(self, intensidade: float = 5.0, duracao: float = 0.18) -> None:
        self._intensidade_tremor = max(self._intensidade_tremor, intensidade)
        self._tempo_tremor = max(self._tempo_tremor, duracao)

    def _carregar_fundo(self) -> pygame.Surface:
        caminho = self._tema.imagem_fundo
        if not caminho.exists():
            caminho = IMAGEM_FUNDO
        if caminho in Fase._FUNDOS_CACHE:
            return Fase._FUNDOS_CACHE[caminho]
        if not caminho.exists():
            superficie = pygame.Surface((LARGURA_TELA, ALTURA_TELA))
            superficie.fill(self._tema.cor_fundo_fallback)
            Fase._FUNDOS_CACHE[caminho] = superficie
            return superficie
        imagem = pygame.image.load(caminho).convert()
        escala = max(LARGURA_TELA / imagem.get_width(), ALTURA_TELA / imagem.get_height())
        novo_tamanho = (int(imagem.get_width() * escala) + 1, int(imagem.get_height() * escala) + 1)
        imagem = pygame.transform.smoothscale(imagem, novo_tamanho)
        recorte = pygame.Rect(0, 0, LARGURA_TELA, ALTURA_TELA)
        recorte.center = imagem.get_rect().center
        superficie = imagem.subsurface(recorte).copy()
        Fase._FUNDOS_CACHE[caminho] = superficie
        return superficie

    def _criar_arena(self) -> None:
        for linha in range(LINHAS):
            for coluna in range(COLUNAS):
                tipo = self._mapa.tipo(coluna, linha)
                if tipo is TipoCelula.LIVRE:
                    continue
                x = coluna * TAMANHO_CELULA
                y = linha * TAMANHO_CELULA
                self.adicionar_entidade(
                    Bloco(
                        x,
                        y,
                        destrutivel=tipo is TipoCelula.DESTRUTIVEL,
                        estilo=self._tema.estilo,
                    )
                )

    def posicao_na_celula(
        self, coluna: int, linha: int, largura: int, altura: int
    ) -> tuple[float, float]:
        x = coluna * TAMANHO_CELULA + (TAMANHO_CELULA - largura) / 2
        y = linha * TAMANHO_CELULA + (TAMANHO_CELULA - altura) / 2
        return x, y

    def adicionar_entidade(self, entidade: Entidade) -> None:
        self._entidades.append(entidade)

    def remover_entidade(self, entidade: Entidade) -> None:
        if entidade in self._entidades:
            self._entidades.remove(entidade)

    # Função para obter as entidades que ocupam a célula
    def obter_entidades(self, coluna: int, linha: int) -> list[Entidade]:
        entidades: list[Entidade] = []
        for entidade in self.entidades:
            coluna_e, linha_e = Colisor.obter_celula_grid(entidade.x, entidade.y)
            if coluna_e == coluna and linha_e == linha:
                entidades.append(entidade)
        return entidades

    def celulas_bloqueadas(self) -> set[tuple[int, int]]:
        """Células ocupadas por um Bloco ou uma Bomba ativos."""
        return {
            Colisor.obter_celula_grid(*e.retangulo.center)
            for e in self._entidades
            if e.ativo and isinstance(e, (Bloco, Bomba))
        }

    def celulas_destrutiveis(self) -> set[tuple[int, int]]:
        return {
            Colisor.obter_celula_grid(*bloco.retangulo.center)
            for bloco in self.blocos
            if bloco.destrutivel
        }

    def celulas_de_alcance(
        self,
        coluna: int,
        linha: int,
        raio: int,
        destrutiveis: set[tuple[int, int]] | None = None,
    ) -> list[tuple[int, int]]:
        """Células atingidas por uma explosão que parte de (coluna, linha).

        Segue a mesma regra de `Explosao`: o raio para na parede e inclui o
        primeiro bloco destrutível encontrado, sem passar dele.
        """
        if destrutiveis is None:
            destrutiveis = self.celulas_destrutiveis()
        celulas = [(coluna, linha)]
        for passo_coluna, passo_linha in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            for i in range(1, raio + 1):
                alvo = (coluna + passo_coluna * i, linha + passo_linha * i)
                if self._mapa.eh_parede(*alvo):
                    break
                celulas.append(alvo)
                if alvo in destrutiveis:
                    break
        return celulas

    def zona_de_perigo(self) -> set[tuple[int, int]]:
        """Células que serão atingidas pelas bombas atualmente na arena."""
        bombas = self.bombas
        if not bombas:
            return set()
        destrutiveis = self.celulas_destrutiveis()
        perigo: set[tuple[int, int]] = set()
        for bomba in bombas:
            perigo.update(self.celulas_de_alcance(*bomba.celula, bomba.raio, destrutiveis))
        return perigo

    def celula_livre_aleatoria(self) -> tuple[int, int] | None:
        """Célula sem parede, bloco nem outra entidade (ex.: respawn do canhão)."""
        ocupadas = {
            Colisor.obter_celula_grid(*e.retangulo.center)
            for e in self._entidades
            if e.ativo
        }
        livres = [
            (coluna, linha)
            for linha in range(LINHAS)
            for coluna in range(COLUNAS)
            if self._mapa.tipo(coluna, linha) is TipoCelula.LIVRE and (coluna, linha) not in ocupadas
        ]
        return random.choice(livres) if livres else None

    def colide_com_bloco(self, entidade: Entidade) -> bool:
        return any(Colisor.verificar(entidade, bloco) for bloco in self.blocos)

    def colide_com_obstaculo(
        self, entidade: Entidade, ignorar: Container[Entidade] = ()
    ) -> bool:
        if self.colide_com_bloco(entidade):
            return True
        return any(
            Colisor.verificar(entidade, bomba)
            for bomba in self.bombas
            if bomba not in ignorar
        )

    def _soltar_itens(self) -> None:
        for entidade in list(self._entidades):
            quebrou = isinstance(entidade, Bloco) and not entidade.ativo
            if not quebrou or entidade.eh_muro_trump:
                continue

            if random.random() < CHANCE_ITEM:
                coluna, linha = Colisor.obter_celula_grid(*entidade.retangulo.center)
                tipo = random.choice(("bomba", "alcance"))
                self.adicionar_entidade(Item(coluna, linha, tipo))

    def atualizar_fase(self, dt: float) -> None:
        for entidade in list(self._entidades):
            entidade.atualizar(dt, self)
        self._soltar_itens()
        self._entidades = [e for e in self._entidades if e.ativo]

        for texto in self._textos_flutuantes:
            texto.atualizar(dt)
        self._textos_flutuantes = [t for t in self._textos_flutuantes if t.ativo]

        if self._tempo_tremor > 0:
            self._tempo_tremor = max(0.0, self._tempo_tremor - dt)
            if self._tempo_tremor == 0:
                self._intensidade_tremor = 0.0

        self._respawn_canhao_pickup(dt)
        self._atualizar_falas_periodicas(dt)

    def _atualizar_falas_periodicas(self, dt: float) -> None:
        """Dispara falas aleatórias de tempos em tempos entre os presidentes vivos."""
        gerenciador = GerenciadorSom.instancia()
        if gerenciador.fala_tocando():
            return

        self._tempo_proxima_fala -= dt
        if self._tempo_proxima_fala > 0:
            return

        presidentes_vivos = list(
            dict.fromkeys(
                e.id_presidente
                for e in self._entidades
                if isinstance(e, Combatente) and e.ativo and e.id_presidente
            )
        )
        if not presidentes_vivos:
            self._tempo_proxima_fala = random.uniform(
                INTERVALO_FALA_AMBIENTE_MIN, INTERVALO_FALA_AMBIENTE_MAX
            )
            return

        candidatos = presidentes_vivos
        if len(presidentes_vivos) > 1 and self._ultimo_presidente_falando in presidentes_vivos:
            candidatos = [p for p in presidentes_vivos if p != self._ultimo_presidente_falando]

        escolhido = random.choice(candidatos)
        gerenciador.tocar_fala(escolhido, "ambiente")
        self._ultimo_presidente_falando = escolhido
        self._tempo_proxima_fala = random.uniform(
            INTERVALO_FALA_AMBIENTE_MIN, INTERVALO_FALA_AMBIENTE_MAX
        )

    def desenhar(self, tela: pygame.Surface) -> None:
        alvo = tela
        offset_x, offset_y = 0, 0
        if self._tempo_tremor > 0 and self._intensidade_tremor > 0:
            alvo = pygame.Surface((LARGURA_TELA, ALTURA_TELA))
            amp = max(1, int(self._intensidade_tremor))
            offset_x = random.randint(-amp, amp)
            offset_y = random.randint(-amp, amp)

        alvo.blit(self._fundo, (0, 0))
        normais = [e for e in self._entidades if not isinstance(e, Fumaca)]
        fumacas = [e for e in self._entidades if isinstance(e, Fumaca)]

        for entidade in sorted(normais, key=lambda e: e.retangulo.bottom):
            entidade.desenhar(alvo)

        # Identificação (nome, bandeirinha, P1/P2 e corações) acima dos bonecos
        for entidade in normais:
            if isinstance(entidade, Combatente) and entidade.ativo:
                entidade.desenhar_identificacao(alvo)

        # Cortina de fumaça sempre por cima dos combatentes e identificações
        for fumaca in fumacas:
            fumaca.desenhar(alvo)

        # Popups flutuantes no topo de tudo
        for texto in self._textos_flutuantes:
            texto.desenhar(alvo)

        if alvo is not tela:
            tela.fill((20, 16, 14))
            tela.blit(alvo, (offset_x, offset_y))

    def _criar_canhao_pickup(self) -> None:
        coluna, linha = self._mapa.centro
        x, y = self.posicao_na_celula(coluna, linha, CanhaoPickup.TAMANHO, CanhaoPickup.TAMANHO)
        self.adicionar_entidade(CanhaoPickup(x, y))

    def _canhao_em_jogo(self) -> bool:
        """True se o canhão está no chão (pickup) ou na mão de algum combatente."""
        for entidade in self._entidades:
            if (isinstance(entidade, CanhaoPickup) and entidade.ativo) or (
                isinstance(entidade, Combatente)
                and entidade.ativo
                and isinstance(entidade.arma, ArmaCanhao)
            ):
                return True
        return False

    def _celulas_livres(self) -> list[tuple[int, int]]:
        """Células onde dá para colocar o canhão: caminho, sem bloco e sem bomba."""
        bloqueadas = self.celulas_bloqueadas()
        ocupadas = set()
        for e in self._entidades:
            if isinstance(e, Combatente) and e.ativo:
                ocupadas.add(e.celula)
        livres: list[tuple[int, int]] = []
        for linha in range(LINHAS):
            for coluna in range(COLUNAS):
                if (
                    not self._mapa.eh_parede(coluna, linha)
                    and (coluna, linha) not in bloqueadas
                    and (coluna, linha) not in ocupadas
                ):
                    livres.append((coluna, linha))
        return livres

    def _respawn_canhao_pickup(self, dt: float) -> None:
        """Cria um novo CanhaoPickup numa célula livre aleatória, se ninguém tiver ele."""
        if self._canhao_em_jogo():
            self._tempo_respawn_canhao = self.TEMPO_RESPAWN_CANHAO
            return
        if self._tempo_respawn_canhao > 0:
            self._tempo_respawn_canhao -= dt
            return
        livres = self._celulas_livres()
        if not livres:
            return
        coluna, linha = random.choice(livres)
        x, y = self.posicao_na_celula(coluna, linha, CanhaoPickup.TAMANHO, CanhaoPickup.TAMANHO)
        self.adicionar_entidade(CanhaoPickup(x, y))
