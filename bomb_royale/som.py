from __future__ import annotations

import array
import math
import random
from typing import ClassVar

import pygame


class GerenciadorSom:
    """Sintetizador retro 16-bit procedural usando pygame.mixer.

    Gera efeitos sonoros em memória sem depender de arquivos externos e
    falha silenciosamente em ambientes sem dispositivo de áudio (ex.: testes).
    """

    TAXA_AMOSTRAGEM: ClassVar[int] = 22050
    _instancia: ClassVar[GerenciadorSom | None] = None

    def __init__(self) -> None:
        self._disponivel: bool = False
        self._mutado: bool = False
        self._volume: float = 0.45
        self._sons: dict[str, pygame.mixer.Sound] = {}
        self._inicializar()

    @classmethod
    def instancia(cls) -> GerenciadorSom:
        if cls._instancia is None:
            cls._instancia = cls()
        return cls._instancia

    @property
    def mutado(self) -> bool:
        return self._mutado

    def alternar_mudo(self) -> bool:
        self._mutado = not self._mutado
        return self._mutado

    def _inicializar(self) -> None:
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=self.TAXA_AMOSTRAGEM, size=-16, channels=1, buffer=512)
            self._disponivel = pygame.mixer.get_init() is not None
        except pygame.error:
            self._disponivel = False
            return

        if not self._disponivel:
            return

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
