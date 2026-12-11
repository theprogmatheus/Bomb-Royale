"""Testes dos 4 Presidentes (Trump, Putin, Lula, Bolsonaro) e do modo 2 jogadores local.

Rodar na raiz do projeto: python -m unittest discover -s tests -t .
"""
from __future__ import annotations

import os
import random
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

from bomb_royale.arma_bomba import ArmaBomba  # noqa: E402
from bomb_royale.bloco import Bloco  # noqa: E402
from bomb_royale.bomba import Bomba  # noqa: E402
from bomb_royale.bot_bolsonaro import BotBolsonaro  # noqa: E402
from bomb_royale.bot_lula import BotLula  # noqa: E402
from bomb_royale.bot_putin import BotPutin  # noqa: E402
from bomb_royale.bot_trump import BotTrump  # noqa: E402
from bomb_royale.canhao_pickup import CanhaoPickup  # noqa: E402
from bomb_royale.colisor import Colisor  # noqa: E402
from bomb_royale.combatente import Combatente  # noqa: E402
from bomb_royale.configuracoes import (  # noqa: E402
    COOLDOWN_HABILIDADE_BOLSONARO,
    COOLDOWN_HABILIDADE_LULA,
    COOLDOWN_HABILIDADE_PUTIN,
    COOLDOWN_HABILIDADE_TRUMP,
    DANO_MISSIL_PUTIN,
    DURACAO_MODO_JACARE,
    MAX_MUROS_TRUMP,
    TAMANHO_CELULA,
)
from bomb_royale.fase import Fase  # noqa: E402
from bomb_royale.jogador import Jogador  # noqa: E402
from bomb_royale.jogo import Jogo  # noqa: E402
from bomb_royale.rastro_missil import RastroMissil  # noqa: E402


def arena_limpa(classe: str = "trump") -> tuple[Jogo, Fase, Jogador]:
    random.seed(0)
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


def rodar(fase: Fase, quadros: int, dt: float = 1 / 60) -> None:
    for _ in range(quadros):
        fase.atualizar_fase(dt)


class TestTrumpEPutin(unittest.TestCase):
    def test_trump_ergue_muro_em_qualquer_lugar_livre_sem_limite_e_na_borda(self) -> None:
        _, fase, trump = arena_limpa("trump")
        # Mesmo encostado na beirada da célula (encostando na célula da frente), deve construir!
        cx, cy = Colisor.centro_da_celula(2, 1)
        trump.x, trump.y = cx + 22, cy
        trump.mover(1, 0, 0.001, fase)  # vira para direita
        trump.usar_habilidade(fase)

        muros = [b for b in fase.blocos if b.eh_muro_trump]
        self.assertEqual(len(muros), 1)
        self.assertFalse(Colisor.verificar(muros[0], trump))
        self.assertAlmostEqual(trump.tempo_recarga_habilidade, COOLDOWN_HABILIDADE_TRUMP)
        self.assertFalse(trump.habilidade_pronta)

        # Não consegue criar outro durante cooldown
        trump.mover(0, 1, 0.001, fase)
        trump.usar_habilidade(fase)
        self.assertEqual(len([b for b in fase.blocos if b.eh_muro_trump]), 1)

        # Pode construir mais de 5 muros (sem limite artificial pro jogador)
        posicoes = [(4, 1), (6, 1), (8, 1), (10, 1), (12, 1), (1, 3)]
        for col, lin in posicoes:
            trump.x, trump.y = Colisor.centro_da_celula(col, lin)
            trump._tempo_recarga_habilidade = 0.0
            trump.mover(1, 0, 0.001, fase)
            trump.usar_habilidade(fase)
        self.assertGreater(len([b for b in fase.blocos if b.eh_muro_trump]), MAX_MUROS_TRUMP)

    def test_muro_do_trump_quebra_com_bomba(self) -> None:
        _, fase, trump = arena_limpa("trump")
        trump.x, trump.y = Colisor.centro_da_celula(2, 1)
        trump.mover(1, 0, 0.001, fase)
        trump.usar_habilidade(fase)
        muro = [b for b in fase.blocos if b.eh_muro_trump][0]

        bx, by = fase.posicao_na_celula(4, 1, Bomba.LARGURA, Bomba.ALTURA)
        bomba = Bomba(ArmaBomba(2), trump, fase, bx, by, 0.1)
        fase.adicionar_entidade(bomba)
        rodar(fase, 20)
        self.assertFalse(muro.ativo)

    def test_missil_putin_causa_dano_e_para_no_bloco_comum(self) -> None:
        _, fase, putin = arena_limpa("putin")
        putin.x, putin.y = Colisor.centro_da_celula(1, 1)
        putin.mover(1, 0, 0.001, fase)

        alvo = BotBolsonaro(*Colisor.centro_da_celula(4, 1))
        bloco1 = Bloco(6 * TAMANHO_CELULA, 1 * TAMANHO_CELULA, destrutivel=True)
        bloco2 = Bloco(9 * TAMANHO_CELULA, 1 * TAMANHO_CELULA, destrutivel=True)
        fase.adicionar_entidade(alvo)
        fase.adicionar_entidade(bloco1)
        fase.adicionar_entidade(bloco2)

        putin.usar_habilidade(fase)
        self.assertAlmostEqual(putin.tempo_recarga_habilidade, COOLDOWN_HABILIDADE_PUTIN)
        self.assertEqual(alvo.vida, 3 - DANO_MISSIL_PUTIN)
        self.assertFalse(bloco1.ativo)
        self.assertTrue(bloco2.ativo)  # míssil parou no primeiro bloco

    def test_muro_do_trump_bloqueia_e_quebra_com_missil_do_putin(self) -> None:
        _, fase, putin = arena_limpa("putin")
        putin.x, putin.y = Colisor.centro_da_celula(1, 1)
        putin.mover(1, 0, 0.001, fase)

        trump_bot = BotTrump(*Colisor.centro_da_celula(6, 1))
        muro = Bloco(4 * TAMANHO_CELULA, 1 * TAMANHO_CELULA, destrutivel=True, estilo="muro_trump")
        fase.adicionar_entidade(muro)
        fase.adicionar_entidade(trump_bot)

        putin.usar_habilidade(fase)
        # Muro bloqueia o míssil (Trump atrás sai ileso) e quebra no impacto!
        self.assertFalse(muro.ativo)
        self.assertEqual(trump_bot.vida, 3)
        rastros = [e for e in fase.entidades if isinstance(e, RastroMissil)]
        self.assertEqual(len(rastros), 1)
        self.assertTrue(rastros[0].bloqueado_por_muro)

    def test_putin_dispara_por_evento_mesmo_em_toque_rapido(self) -> None:
        _, fase, putin = arena_limpa("putin")
        putin.x, putin.y = Colisor.centro_da_celula(1, 1)
        putin.mover(1, 0, 0.001, fase)
        putin.solicitar_habilidade()
        putin.atualizar(1 / 60, fase)
        self.assertFalse(putin.habilidade_pronta)
        self.assertTrue(any(isinstance(e, RastroMissil) for e in fase.entidades))

    def test_missil_detona_bomba_no_caminho(self) -> None:
        _, fase, putin = arena_limpa("putin")
        putin.x, putin.y = Colisor.centro_da_celula(1, 1)
        putin.mover(1, 0, 0.001, fase)

        bx, by = fase.posicao_na_celula(5, 1, Bomba.LARGURA, Bomba.ALTURA)
        bomba = Bomba(ArmaBomba(2), putin, fase, bx, by, 10.0)
        fase.adicionar_entidade(bomba)

        putin.usar_habilidade(fase)
        self.assertFalse(bomba.ativo)


class TestLulaRoubarHabilidade(unittest.TestCase):
    def test_lula_rouba_sem_tirar_do_alvo_e_so_entra_em_cd_ao_usar(self) -> None:
        _, fase, lula = arena_limpa("lula")
        lula.x, lula.y = Colisor.centro_da_celula(3, 1)

        trump_bot = BotTrump(*Colisor.centro_da_celula(5, 1))
        trump_bot._tempo_recarga_habilidade = 0.0
        fase.adicionar_entidade(trump_bot)

        # 1º uso: rouba a habilidade do Trump mais próximo
        lula.usar_habilidade(fase)
        self.assertEqual(lula.habilidade_roubada, "trump")
        self.assertTrue(lula.habilidade_pronta)  # ainda não entrou em CD
        self.assertTrue(trump_bot.habilidade_pronta)  # não tirou a habilidade do Trump!

        # 2º uso: executa o muro roubado e aí sim entra em CD de 12s
        lula.mover(-1, 0, 0.001, fase)  # vira para esquerda (celula 2, 1 livre)
        lula.usar_habilidade(fase)
        self.assertIsNone(lula.habilidade_roubada)
        self.assertAlmostEqual(lula.tempo_recarga_habilidade, COOLDOWN_HABILIDADE_LULA)
        self.assertEqual(len([b for b in fase.blocos if b.eh_muro_trump]), 1)

    def test_lula_pode_roubar_jacare_do_bolsonaro_e_virar_jacare(self) -> None:
        _, fase, lula = arena_limpa("lula")
        lula.x, lula.y = Colisor.centro_da_celula(3, 1)
        bolso = BotBolsonaro(*Colisor.centro_da_celula(5, 1))
        fase.adicionar_entidade(bolso)

        lula.usar_habilidade(fase)
        self.assertEqual(lula.habilidade_roubada, "bolsonaro")

        lula.usar_habilidade(fase)
        self.assertTrue(lula.em_modo_jacare)
        self.assertIsNone(lula.habilidade_roubada)
        self.assertAlmostEqual(lula.tempo_recarga_habilidade, COOLDOWN_HABILIDADE_LULA)

    def test_lula_longe_demais_nao_rouba_nem_gasta_cd(self) -> None:
        _, fase, lula = arena_limpa("lula")
        lula.x, lula.y = Colisor.centro_da_celula(1, 1)
        putin = BotPutin(*Colisor.centro_da_celula(13, 11))
        fase.adicionar_entidade(putin)

        lula.usar_habilidade(fase)
        self.assertIsNone(lula.habilidade_roubada)
        self.assertTrue(lula.habilidade_pronta)


class TestBolsonaroJacare(unittest.TestCase):
    def test_modo_jacare_ativa_e_tira_1_vida_ao_encostar_com_trava(self) -> None:
        _, fase, bolso = arena_limpa("bolsonaro")
        bolso.x, bolso.y = Colisor.centro_da_celula(5, 1)
        alvo = BotPutin(*Colisor.centro_da_celula(5, 1))
        fase.adicionar_entidade(alvo)

        bolso.usar_habilidade(fase)
        self.assertTrue(bolso.em_modo_jacare)
        self.assertAlmostEqual(bolso.tempo_recarga_habilidade, COOLDOWN_HABILIDADE_BOLSONARO)

        # Roda alguns quadros colados: deve tirar exatamente 1 vida (não matar instantaneamente)
        rodar(fase, 10)
        self.assertEqual(alvo.vida, 2)

        # Após acabar a duração do modo jacaré, volta ao normal
        rodar(fase, int((DURACAO_MODO_JACARE + 0.2) * 60))
        self.assertFalse(bolso.em_modo_jacare)


class TestModoDoisJogadoresEElenco(unittest.TestCase):
    def test_partida_1p_sempre_tem_os_4_presidentes(self) -> None:
        jogo = Jogo(iniciar_no_menu=True)
        jogo._definir_num_jogadores(1)
        jogo._iniciar_partida()
        nomes = {c.nome.split(" (")[0] for c in jogo._combatentes}
        self.assertEqual(nomes, {"Trump", "Putin", "Lula", "Bolsonaro"})
        self.assertIsNone(jogo.jogador2)

    def test_partida_2p_local_tem_dois_humanos_e_dois_bots_unicos(self) -> None:
        jogo = Jogo(iniciar_no_menu=True)
        jogo._definir_num_jogadores(2)
        jogo._iniciar_partida()

        self.assertEqual(jogo.num_jogadores, 2)
        self.assertIsNotNone(jogo.jogador2)
        assert jogo.jogador2 is not None
        self.assertEqual(jogo.jogador.esquema_controles, "p1")
        self.assertEqual(jogo.jogador2.esquema_controles, "p2")
        self.assertNotEqual(jogo.jogador.classe, jogo.jogador2.classe)

        nomes = {c.nome.split(" (")[0] for c in jogo._combatentes}
        self.assertEqual(nomes, {"Trump", "Putin", "Lula", "Bolsonaro"})

    def test_partida_2p_continua_se_so_p1_morrer_e_p2_pode_vencer(self) -> None:
        jogo = Jogo(iniciar_no_menu=True)
        jogo._definir_num_jogadores(2)
        jogo._iniciar_partida()
        jogo._no_menu = False
        jogo._contagem_inicio = 0.0
        assert jogo.jogador2 is not None

        # P1 morre, mas P2 e bots ainda estão vivos -> partida continua!
        jogo.jogador.receber_dano(jogo.jogador.vida)
        jogo._verificar_fim_de_partida()
        self.assertFalse(jogo._partida_encerrada)

        # Bots morrem -> P2 é o único vivo -> Vitória de P2!
        for c in jogo._combatentes:
            if c is not jogo.jogador2 and c.ativo:
                c.receber_dano(c.vida)
        jogo._verificar_fim_de_partida()
        self.assertTrue(jogo._partida_encerrada)
        self.assertIn("VITÓRIA P2", jogo._mensagem_fim)

    def test_bots_presidentes_e_hub_rodam_e_desenham_sem_erro(self) -> None:
        jogo = Jogo(iniciar_no_menu=True)
        jogo._desenhar()
        jogo._definir_num_jogadores(2)
        jogo._desenhar()
        jogo._iniciar_partida()
        jogo._no_menu = False
        jogo._contagem_inicio = 0.0
        for _ in range(180):
            jogo._atualizar(1 / 30)
            jogo._desenhar()


if __name__ == "__main__":
    unittest.main()
