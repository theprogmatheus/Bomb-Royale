"""Testes do sistema de falas dos 4 Presidentes (Trump, Putin, Lula, Bolsonaro).

Rodar na raiz do projeto: python -m unittest discover -s tests -t .
"""
from __future__ import annotations

import os
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import MagicMock, patch

import pygame

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

from bomb_royale.arma_bomba import ArmaBomba  # noqa: E402
from bomb_royale.arma_canhao import ArmaCanhao  # noqa: E402
from bomb_royale.bloco import Bloco  # noqa: E402
from bomb_royale.bomba import Bomba  # noqa: E402
from bomb_royale.bot_bolsonaro import BotBolsonaro  # noqa: E402
from bomb_royale.bot_builder import BotBuilder  # noqa: E402
from bomb_royale.bot_lula import BotLula  # noqa: E402
from bomb_royale.bot_putin import BotPutin  # noqa: E402
from bomb_royale.bot_trump import BotTrump  # noqa: E402
from bomb_royale.canhao_pickup import CanhaoPickup  # noqa: E402
from bomb_royale.colisor import Colisor  # noqa: E402
from bomb_royale.combatente import Combatente  # noqa: E402
from bomb_royale.configuracoes import PASTA_FALAS  # noqa: E402
from bomb_royale.jogador import Jogador  # noqa: E402
from bomb_royale.jogo import Jogo  # noqa: E402
from bomb_royale.som import GerenciadorSom  # noqa: E402


def _arena_limpa(classe: str = "trump"):
    jogo = Jogo(iniciar_no_menu=True)
    jogo._indice_classe = jogo._classes_disponiveis.index(classe)
    jogo._iniciar_partida()
    jogo._no_menu = False
    jogo._contagem_inicio = 0.0
    fase = jogo.fase
    for entidade in list(fase.entidades):
        eh_destrutivel = isinstance(entidade, Bloco) and entidade.destrutivel
        eh_bot = isinstance(entidade, Combatente) and entidade is not jogo.jogador
        if eh_destrutivel or eh_bot or isinstance(entidade, CanhaoPickup):
            fase.remover_entidade(entidade)
    jogo.jogador.x, jogo.jogador.y = Colisor.centro_da_celula(2, 1)
    return jogo, fase, jogo.jogador


def _criar_wav_curto(caminho: Path) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(caminho), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(22050)
        wf.writeframes(b"\x00\x00" * 2000)


class TestCarregamentoEPrioridadeFalas(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        if not pygame.get_init():
            pygame.init()
        if not pygame.display.get_surface():
            pygame.display.set_mode((1, 1))

    def setUp(self) -> None:
        self.som = GerenciadorSom.instancia()
        self.som._mutado = False
        self.som.parar_fala()
        self._tmp = tempfile.TemporaryDirectory()
        self._pasta_tmp = Path(self._tmp.name)
        for presidente in ("trump", "putin", "lula", "bolsonaro"):
            for categoria in ("ambiente", "habilidade", "vitoria"):
                _criar_wav_curto(self._pasta_tmp / presidente / categoria / "clipe.wav")
        self.som.recarregar_falas(self._pasta_tmp)

    def tearDown(self) -> None:
        self.som._mutado = False
        self.som.parar_fala()
        self.som.recarregar_falas(PASTA_FALAS)
        self._tmp.cleanup()

    def test_carrega_falas_de_todas_as_pastas_e_categorias(self) -> None:
        for presidente in ("trump", "putin", "lula", "bolsonaro"):
            contagem = self.som.listar_falas(presidente)
            self.assertEqual(contagem.get("ambiente", 0), 1)
            self.assertEqual(contagem.get("habilidade", 0), 1)
            self.assertEqual(contagem.get("vitoria", 0), 1)

    def test_pasta_vazia_nao_quebra_nem_gera_erro(self) -> None:
        pasta_vazia = self._pasta_tmp / "vazia"
        pasta_vazia.mkdir(parents=True, exist_ok=True)
        self.som.recarregar_falas(pasta_vazia)
        self.assertFalse(self.som.tocar_fala("lula", "ambiente"))
        self.assertEqual(self.som.listar_falas("lula"), {})

    def test_canal_nao_sobrepoe_e_respeita_prioridade(self) -> None:
        canal_fake = MagicMock()
        canal_fake.get_busy.return_value = False
        original = self.som._canal_fala
        self.som._canal_fala = canal_fake
        try:
            # 1) Ambiente toca quando canal está livre
            self.assertTrue(self.som.tocar_fala("lula", "ambiente"))
            self.assertEqual(canal_fake.play.call_count, 1)

            # 2) Enquanto canal está ocupado por ambiente, outra fala ambiente NÃO interrompe
            canal_fake.get_busy.return_value = True
            self.assertFalse(self.som.tocar_fala("trump", "ambiente"))
            self.assertEqual(canal_fake.play.call_count, 1)

            # 3) Habilidade (prioridade 2) pode substituir ambiente (prioridade 1)
            self.assertTrue(self.som.tocar_fala("bolsonaro", "habilidade"))
            self.assertEqual(canal_fake.play.call_count, 2)

            # 4) Outra habilidade não atropela habilidade já tocando
            self.assertFalse(self.som.tocar_fala("putin", "habilidade"))
            self.assertEqual(canal_fake.play.call_count, 2)

            # 5) Vitória/eliminação (prioridade 3) pode substituir habilidade (prioridade 2)
            self.assertTrue(self.som.tocar_fala("putin", "vitoria"))
            self.assertEqual(canal_fake.play.call_count, 3)

            # 6) Mudo bloqueia falas e interrompe o canal atual
            self.som.alternar_mudo()
            canal_fake.stop.assert_called()
            self.assertFalse(self.som.tocar_fala("trump", "vitoria", forcar=True))
        finally:
            self.som._canal_fala = original

    def test_identificadores_dos_presidentes(self) -> None:
        self.assertEqual(BotTrump(0, 0).id_presidente, "trump")
        self.assertEqual(BotPutin(0, 0).id_presidente, "putin")
        self.assertEqual(BotLula(0, 0).id_presidente, "lula")
        self.assertEqual(BotBolsonaro(0, 0).id_presidente, "bolsonaro")
        self.assertIsNone(BotBuilder(0, 0).id_presidente)
        self.assertEqual(Jogador(0, 0, classe="lula").id_presidente, "lula")
        self.assertIsNone(Jogador(0, 0, classe="kicker").id_presidente)


class TestGatilhosDeFalasNaPartida(unittest.TestCase):
    def test_habilidades_dos_presidentes_disparam_fala(self) -> None:
        som = GerenciadorSom.instancia()

        # Trump: Muro
        _, fase, trump = _arena_limpa("trump")
        trump.mover(1, 0, 0.001, fase)
        with patch.object(som, "tocar_fala") as mock_fala:
            trump.usar_habilidade(fase)
            mock_fala.assert_any_call("trump", "habilidade")

        # Putin: Míssil (sem eliminar -> habilidade)
        _, fase, putin = _arena_limpa("putin")
        putin.x, putin.y = Colisor.centro_da_celula(1, 1)
        putin.mover(1, 0, 0.001, fase)
        with patch.object(som, "tocar_fala") as mock_fala:
            putin.usar_habilidade(fase)
            mock_fala.assert_any_call("putin", "habilidade")

        # Bolsonaro: Modo Jacaré
        _, fase, bolso = _arena_limpa("bolsonaro")
        with patch.object(som, "tocar_fala") as mock_fala:
            bolso.usar_habilidade(fase)
            mock_fala.assert_any_call("bolsonaro", "habilidade")

        # Lula: Roubar habilidade
        _, fase, lula = _arena_limpa("lula")
        lula.x, lula.y = Colisor.centro_da_celula(3, 1)
        fase.adicionar_entidade(BotTrump(*Colisor.centro_da_celula(5, 1)))
        with patch.object(som, "tocar_fala") as mock_fala:
            lula.usar_habilidade(fase)
            mock_fala.assert_any_call("lula", "habilidade")

    def test_eliminacao_por_bomba_canhao_e_vitoria_disparam_fala_vitoria(self) -> None:
        som = GerenciadorSom.instancia()

        # Eliminação por bomba
        _, fase, lula = _arena_limpa("lula")
        alvo = BotBolsonaro(*Colisor.centro_da_celula(4, 1))
        alvo.vida = 1
        fase.adicionar_entidade(alvo)
        bx, by = fase.posicao_na_celula(4, 1, Bomba.LARGURA, Bomba.ALTURA)
        bomba = Bomba(ArmaBomba(2), lula, fase, bx, by, 0.05)
        fase.adicionar_entidade(bomba)
        with patch.object(som, "tocar_fala") as mock_fala:
            for _ in range(10):
                fase.atualizar_fase(1 / 60)
            mock_fala.assert_any_call("lula", "vitoria")

        # Eliminação por canhão
        _, fase, trump = _arena_limpa("trump")
        trump.x, trump.y = Colisor.centro_da_celula(1, 1)
        trump.mover(1, 0, 0.001, fase)
        trump.arma = ArmaCanhao()
        alvo2 = BotPutin(*Colisor.centro_da_celula(5, 1))
        fase.adicionar_entidade(alvo2)
        with patch.object(som, "tocar_fala") as mock_fala:
            trump.arma.disparar(trump, fase)
            mock_fala.assert_any_call("trump", "vitoria")

        # Vitória de partida
        jogo, fase, bolso = _arena_limpa("bolsonaro")
        jogo._teve_rivais = True
        with patch.object(som, "tocar_fala") as mock_fala:
            jogo._verificar_fim_de_partida()
            mock_fala.assert_any_call("bolsonaro", "vitoria", forcar=True)

    def test_falas_periodicas_alternam_entre_presidentes_vivos(self) -> None:
        som = GerenciadorSom.instancia()
        jogo = Jogo(iniciar_no_menu=True)
        jogo._iniciar_partida()
        fase = jogo.fase
        fase._tempo_proxima_fala = 0.01

        chamadas: list[tuple[str | None, str]] = []

        def registrar(pres, cat="ambiente", forcar=False):
            chamadas.append((pres, cat))
            return True

        with patch.object(som, "fala_tocando", return_value=False), patch.object(
            som, "tocar_fala", side_effect=registrar
        ):
            fase._atualizar_falas_periodicas(0.05)
            fase._tempo_proxima_fala = 0.01
            fase._atualizar_falas_periodicas(0.05)

        self.assertEqual(len(chamadas), 2)
        self.assertEqual(chamadas[0][1], "ambiente")
        self.assertEqual(chamadas[1][1], "ambiente")
        self.assertNotEqual(chamadas[0][0], chamadas[1][0])


if __name__ == "__main__":
    unittest.main()
