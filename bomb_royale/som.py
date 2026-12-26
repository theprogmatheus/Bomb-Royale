from __future__ import annotations

import array
import math
import random
from pathlib import Path
from typing import ClassVar

import pygame

from .configuracoes import PASTA_FALAS


class GerenciadorSom:
    """Gerenciador de áudio do jogo: SFX retro 16-bit + falas dos presidentes.

    Gera efeitos sonoros procedurais em memória, carrega automaticamente clipes
    de voz (.ogg, .wav, .mp3) organizados em ``assets/sounds/falas/<presidente>/``
    e falha silenciosamente em ambientes sem dispositivo de áudio (ex.: testes).
    """

    TAXA_AMOSTRAGEM: ClassVar[int] = 44100
    EXTENSOES_FALA: ClassVar[tuple[str, ...]] = (".ogg", ".wav", ".mp3")
    CATEGORIAS_FALA: ClassVar[tuple[str, ...]] = ("ambiente", "habilidade", "vitoria")
    PRIORIDADE_FALA: ClassVar[dict[str, int]] = {
        "ambiente": 1,
        "habilidade": 2,
        "vitoria": 3,
    }
    _instancia: ClassVar[GerenciadorSom | None] = None

    def __init__(self) -> None:
        self._disponivel: bool = False
        self._mutado: bool = False
        self._volume: float = 0.45
        self._volume_fala: float = 0.82
        self._canais_mixer: int = 1
        self._sons: dict[str, pygame.mixer.Sound] = {}
        self._falas: dict[str, dict[str, list[pygame.mixer.Sound]]] = {}
        self._ultima_fala: dict[tuple[str, str], pygame.mixer.Sound] = {}
        self._canal_fala: pygame.mixer.Channel | None = None
        self._prioridade_fala_atual: int = 0
        self._inicializar()

    @classmethod
    def instancia(cls) -> GerenciadorSom:
        if cls._instancia is None:
            cls._instancia = cls()
        return cls._instancia

    @property
    def mutado(self) -> bool:
        return self._mutado

    @property
    def volume_fala(self) -> float:
        return self._volume_fala

    @volume_fala.setter
    def volume_fala(self, valor: float) -> None:
        self._volume_fala = max(0.0, min(1.0, float(valor)))

    def alternar_mudo(self) -> bool:
        self._mutado = not self._mutado
        if self._mutado:
            self.parar_fala()
        return self._mutado

    def _inicializar(self) -> None:
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(
                    frequency=self.TAXA_AMOSTRAGEM,
                    size=-16,
                    channels=2,
                    buffer=1024,
                )
            info = pygame.mixer.get_init()
            self._disponivel = info is not None
            if info is not None:
                self._canais_mixer = info[2]
        except pygame.error:
            self._disponivel = False
            return

        if not self._disponivel:
            return

        try:
            if pygame.mixer.get_num_channels() < 16:
                pygame.mixer.set_num_channels(16)
            pygame.mixer.set_reserved(1)
            self._canal_fala = pygame.mixer.Channel(0)
        except pygame.error:
            self._canal_fala = None

        try:
            self._sons = {
                "bomba": self._criar_tom_varredura(220, 110, 0.09, onda="quadrada", ganho=0.45),
                "explosao": self._criar_explosao(0.32),
                "muro": self._criar_muro(0.18),
                "missil": self._criar_missil(0.30),
                "bloqueado": self._criar_tom_varredura(620, 310, 0.16, onda="triangulo", ganho=0.55),
                "roubar": self._criar_arpejo([440, 587, 784, 1046], 0.048, onda="quadrada"),
                "jacare": self._criar_jacare(0.26),
                "mordida": self._criar_tom_varredura(320, 95, 0.12, onda="serra", ganho=0.6),
                "canhao": self._criar_missil(0.36),
                "coletar": self._criar_arpejo([523, 659, 784, 1046], 0.055, onda="triangulo"),
                "dano": self._criar_tom_varredura(280, 90, 0.16, onda="quadrada", ganho=0.55),
                "menu": self._criar_tom_varredura(520, 680, 0.045, onda="quadrada", ganho=0.3),
                "vitoria": self._criar_arpejo([523, 659, 784, 1046, 784, 1046], 0.09, onda="quadrada"),
                "derrota": self._criar_arpejo([392, 349, 311, 261], 0.13, onda="serra"),
            }
        except pygame.error:
            self._disponivel = False
            self._sons = {}
            return

        self.recarregar_falas(PASTA_FALAS)

    def _carregar_arquivo_som(self, caminho: Path) -> pygame.mixer.Sound | None:
        try:
            return pygame.mixer.Sound(str(caminho))
        except (pygame.error, OSError):
            return None

    def recarregar_falas(self, pasta_base: Path | None = None) -> None:
        """Carrega os arquivos de fala de ``pasta_base/<presidente>/[categoria]/``."""
        self._falas = {}
        self._ultima_fala = {}
        if not self._disponivel:
            return
        raiz = pasta_base if pasta_base is not None else PASTA_FALAS
        if not raiz.exists() or not raiz.is_dir():
            return

        for pasta_pres in sorted(raiz.iterdir()):
            if not pasta_pres.is_dir():
                continue
            chave_pres = pasta_pres.name.lower()
            categorias: dict[str, list[pygame.mixer.Sound]] = {
                "geral": [],
                "ambiente": [],
                "habilidade": [],
                "vitoria": [],
            }
            for item in sorted(pasta_pres.iterdir()):
                if item.is_file() and item.suffix.lower() in self.EXTENSOES_FALA:
                    som = self._carregar_arquivo_som(item)
                    if som is not None:
                        categorias["geral"].append(som)
                elif item.is_dir() and item.name.lower() in self.CATEGORIAS_FALA:
                    cat = item.name.lower()
                    for arq in sorted(item.iterdir()):
                        if arq.is_file() and arq.suffix.lower() in self.EXTENSOES_FALA:
                            som = self._carregar_arquivo_som(arq)
                            if som is not None:
                                categorias[cat].append(som)
            if any(categorias.values()):
                self._falas[chave_pres] = categorias

    def listar_falas(self, presidente: str) -> dict[str, int]:
        """Retorna a contagem de clipes carregados por categoria para o presidente."""
        categorias = self._falas.get(presidente.lower(), {})
        return {cat: len(lista) for cat, lista in categorias.items()}

    def _obter_pool_falas(self, presidente: str, categoria: str) -> list[pygame.mixer.Sound]:
        categorias = self._falas.get(presidente)
        if not categorias:
            return []
        especificas = categorias.get(categoria, [])
        if especificas:
            return especificas
        gerais = categorias.get("geral", [])
        if gerais:
            return gerais
        ambiente = categorias.get("ambiente", [])
        if ambiente:
            return ambiente
        todas: list[pygame.mixer.Sound] = []
        for lista in categorias.values():
            todas.extend(lista)
        return todas

    def fala_tocando(self) -> bool:
        if not self._disponivel or self._canal_fala is None:
            return False
        try:
            ocupado = bool(self._canal_fala.get_busy())
        except pygame.error:
            return False
        if not ocupado:
            self._prioridade_fala_atual = 0
        return ocupado

    def parar_fala(self) -> None:
        self._prioridade_fala_atual = 0
        if not self._disponivel or self._canal_fala is None:
            return
        try:
            self._canal_fala.stop()
        except pygame.error:
            pass

    def pausar_fala(self) -> None:
        if not self._disponivel or self._canal_fala is None:
            return
        try:
            self._canal_fala.pause()
        except pygame.error:
            pass

    def retomar_fala(self) -> None:
        if not self._disponivel or self._canal_fala is None:
            return
        try:
            self._canal_fala.unpause()
        except pygame.error:
            pass

    def tocar_fala(
        self,
        presidente: str | None,
        categoria: str = "ambiente",
        forcar: bool = False,
    ) -> bool:
        """Toca uma fala do presidente sem sobrepor outra fala em andamento.

        Prioridades: ``vitoria`` (3) > ``habilidade`` (2) > ``ambiente`` (1).
        Uma fala de prioridade maior pode interromper uma de prioridade menor;
        caso contrário, aguarda o canal dedicado ficar livre.
        """
        if not presidente or not self._disponivel or self._mutado or self._canal_fala is None:
            return False

        chave_pres = presidente.lower()
        chave_cat = categoria.lower()
        pool = self._obter_pool_falas(chave_pres, chave_cat)
        if not pool:
            return False

        prioridade_nova = self.PRIORIDADE_FALA.get(chave_cat, 1)
        if self.fala_tocando() and not forcar:
            if prioridade_nova <= self._prioridade_fala_atual:
                return False

        chave_hist = (chave_pres, chave_cat)
        ultima = self._ultima_fala.get(chave_hist)
        candidatos = [s for s in pool if s is not ultima] if len(pool) > 1 else pool
        som = random.choice(candidatos)

        try:
            som.set_volume(self._volume_fala)
            self._canal_fala.play(som)
            self._prioridade_fala_atual = prioridade_nova
            self._ultima_fala[chave_hist] = som
            return True
        except pygame.error:
            return False

    def tocar(self, nome: str) -> None:
        if not self._disponivel or self._mutado:
            return
        som = self._sons.get(nome)
        if som is None:
            return
        try:
            som.set_volume(self._volume)
            som.play()
        except pygame.error:
            pass

    def _buffer_para_som(self, amostras: array.array) -> pygame.mixer.Sound:
        if self._canais_mixer == 2:
            estereo = array.array("h", [0]) * (len(amostras) * 2)
            estereo[0::2] = amostras
            estereo[1::2] = amostras
            return pygame.mixer.Sound(buffer=estereo.tobytes())
        return pygame.mixer.Sound(buffer=amostras.tobytes())

    def _valor_onda(self, fase: float, onda: str) -> float:
        if onda == "quadrada":
            return 1.0 if math.sin(fase) >= 0 else -1.0
        if onda == "serra":
            ciclo = (fase / (2 * math.pi)) % 1.0
            return 2.0 * ciclo - 1.0
        if onda == "triangulo":
            ciclo = (fase / (2 * math.pi)) % 1.0
            return 4.0 * abs(ciclo - 0.5) - 1.0
        return math.sin(fase)

    def _criar_tom_varredura(
        self,
        freq_ini: float,
        freq_fim: float,
        duracao: float,
        onda: str = "seno",
        ganho: float = 0.5,
    ) -> pygame.mixer.Sound:
        total = max(1, int(self.TAXA_AMOSTRAGEM * duracao))
        amostras = array.array("h")
        fase = 0.0
        for i in range(total):
            t = i / total
            freq = freq_ini + (freq_fim - freq_ini) * t
            fase += 2 * math.pi * freq / self.TAXA_AMOSTRAGEM
            envelope = (1.0 - t) ** 1.3
            valor = self._valor_onda(fase, onda) * envelope * ganho
            amostras.append(int(max(-1.0, min(1.0, valor)) * 32767))
        return self._buffer_para_som(amostras)

    def _criar_arpejo(
        self, notas: list[float], duracao_nota: float, onda: str = "quadrada"
    ) -> pygame.mixer.Sound:
        amostras = array.array("h")
        por_nota = max(1, int(self.TAXA_AMOSTRAGEM * duracao_nota))
        for freq in notas:
            fase = 0.0
            for i in range(por_nota):
                t = i / por_nota
                fase += 2 * math.pi * freq / self.TAXA_AMOSTRAGEM
                envelope = (1.0 - t) ** 0.8
                valor = self._valor_onda(fase, onda) * envelope * 0.42
                amostras.append(int(max(-1.0, min(1.0, valor)) * 32767))
        return self._buffer_para_som(amostras)

    def _criar_explosao(self, duracao: float) -> pygame.mixer.Sound:
        total = max(1, int(self.TAXA_AMOSTRAGEM * duracao))
        amostras = array.array("h")
        rng = random.Random(42)
        ruido_suave = 0.0
        fase = 0.0
        for i in range(total):
            t = i / total
            ruido_suave = ruido_suave * 0.65 + rng.uniform(-1.0, 1.0) * 0.35
            freq = 120 * (1.0 - 0.7 * t)
            fase += 2 * math.pi * freq / self.TAXA_AMOSTRAGEM
            grave = math.sin(fase) * 0.5
            envelope = (1.0 - t) ** 1.6
            valor = (ruido_suave * 0.75 + grave * 0.45) * envelope * 0.7
            amostras.append(int(max(-1.0, min(1.0, valor)) * 32767))
        return self._buffer_para_som(amostras)

    def _criar_muro(self, duracao: float) -> pygame.mixer.Sound:
        total = max(1, int(self.TAXA_AMOSTRAGEM * duracao))
        amostras = array.array("h")
        rng = random.Random(7)
        fase = 0.0
        for i in range(total):
            t = i / total
            freq = 160 - 90 * t
            fase += 2 * math.pi * freq / self.TAXA_AMOSTRAGEM
            ruido = rng.uniform(-1.0, 1.0) * (1.0 - min(1.0, t * 3.0)) * 0.4
            envelope = (1.0 - t) ** 1.4
            valor = (self._valor_onda(fase, "quadrada") * 0.45 + ruido) * envelope * 0.6
            amostras.append(int(max(-1.0, min(1.0, valor)) * 32767))
        return self._buffer_para_som(amostras)

    def _criar_missil(self, duracao: float) -> pygame.mixer.Sound:
        total = max(1, int(self.TAXA_AMOSTRAGEM * duracao))
        amostras = array.array("h")
        rng = random.Random(19)
        fase = 0.0
        for i in range(total):
            t = i / total
            freq = 640 * ((1.0 - t) ** 1.2) + 80
            fase += 2 * math.pi * freq / self.TAXA_AMOSTRAGEM
            chiado = rng.uniform(-1.0, 1.0) * 0.35
            envelope = (1.0 - t) ** 1.1
            valor = (self._valor_onda(fase, "serra") * 0.55 + chiado) * envelope * 0.65
            amostras.append(int(max(-1.0, min(1.0, valor)) * 32767))
        return self._buffer_para_som(amostras)

    def _criar_jacare(self, duracao: float) -> pygame.mixer.Sound:
        total = max(1, int(self.TAXA_AMOSTRAGEM * duracao))
        amostras = array.array("h")
        fase = 0.0
        for i in range(total):
            t = i / total
            vibrato = math.sin(t * 48.0) * 28.0
            freq = 155 - 55 * t + vibrato
            fase += 2 * math.pi * max(40.0, freq) / self.TAXA_AMOSTRAGEM
            envelope = (1.0 - t) ** 0.9
            valor = self._valor_onda(fase, "serra") * envelope * 0.55
            amostras.append(int(max(-1.0, min(1.0, valor)) * 32767))
        return self._buffer_para_som(amostras)
