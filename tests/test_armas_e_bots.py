"""Testes de armas, bombas, habilidades e IA dos bots.

Rodar na raiz do projeto: python -m unittest discover -s tests -t .
"""
from __future__ import annotations

import os
import random
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

from bomb_royale.arma_bomba import ArmaBomba  # noqa: E402
from bomb_royale.arma_canhao import ArmaCanhao  # noqa: E402
from bomb_royale.bloco import Bloco  # noqa: E402
from bomb_royale.bomba import Bomba  # noqa: E402
from bomb_royale.bot_builder import BotBuilder  # noqa: E402
from bomb_royale.bot_kicker import BotKicker  # noqa: E402
from bomb_royale.bot_smoker import BotSmoker  # noqa: E402
from bomb_royale.canhao_pickup import CanhaoPickup  # noqa: E402
from bomb_royale.colisor import Colisor  # noqa: E402
from bomb_royale.combatente import Combatente  # noqa: E402
from bomb_royale.configuracoes import (  # noqa: E402
    COOLDOWN_HABILIDADE_KICKER,
    MAX_BLOCOS_BUILDER,
    TAMANHO_CELULA,
)
from bomb_royale.explosao import Explosao  # noqa: E402
from bomb_royale.fabrica_inimigos import FabricaInimigos  # noqa: E402
from bomb_royale.fase import Fase  # noqa: E402
from bomb_royale.fumaca import Fumaca  # noqa: E402
from bomb_royale.inimigo_bot import InimigoBot  # noqa: E402
from bomb_royale.jogo import Jogo  # noqa: E402
from bomb_royale.rastro_canhao import RastroCanhao  # noqa: E402


def arena_vazia() -> tuple[Jogo, Fase]:
    """Partida com a arena limpa: só o jogador, sem blocos destrutíveis nem canhão."""
    random.seed(0)
    jogo = Jogo()
    fase = jogo.fase
    for entidade in list(fase.entidades):
        eh_destrutivel = isinstance(entidade, Bloco) and entidade.destrutivel
        eh_bot = isinstance(entidade, Combatente) and entidade is not jogo.jogador
        if eh_destrutivel or eh_bot or isinstance(entidade, CanhaoPickup):
            fase.remover_entidade(entidade)
    jogo.jogador.x, jogo.jogador.y = Colisor.centro_da_celula(1, 1)
    return jogo, fase


def colocar_bomba(jogo: Jogo, fase: Fase, coluna: int, linha: int, delay: float = 10.0) -> Bomba:
    x, y = fase.posicao_na_celula(coluna, linha, Bomba.LARGURA, Bomba.ALTURA)
    bomba = Bomba(ArmaBomba(2), jogo.jogador, fase, x, y, delay)
    fase.adicionar_entidade(bomba)
    return bomba


def rodar(fase: Fase, quadros: int, dt: float = 1 / 60) -> None:
    for _ in range(quadros):
        fase.atualizar_fase(dt)


class TestDeslizeDaBomba(unittest.TestCase):
    def setUp(self) -> None:
        self.jogo, self.fase = arena_vazia()

    def test_desliza_ate_a_parede_e_centraliza(self) -> None:
        bomba = colocar_bomba(self.jogo, self.fase, 1, 1)
        bomba.chutar(1, 0)
        rodar(self.fase, 300)
        self.assertEqual(bomba.celula, (13, 1))
        self.assertFalse(bomba.deslizando)
        self.assertEqual((bomba.x, bomba.y), self.fase.posicao_na_celula(13, 1, Bomba.LARGURA, Bomba.ALTURA))

    def test_obstaculo_colado_nao_move(self) -> None:
        bomba = colocar_bomba(self.jogo, self.fase, 1, 1)
        posicao = (bomba.x, bomba.y)
        bomba.chutar(-1, 0)
        rodar(self.fase, 10)
        self.assertEqual((bomba.x, bomba.y), posicao)
        self.assertFalse(bomba.deslizando)

    def test_para_antes_de_outra_bomba(self) -> None:
        colocar_bomba(self.jogo, self.fase, 6, 1)
        bomba = colocar_bomba(self.jogo, self.fase, 3, 1)
        bomba.chutar(1, 0)
        rodar(self.fase, 120)
        self.assertEqual(bomba.celula, (5, 1))

    def test_para_antes_de_bloco_destrutivel(self) -> None:
        self.fase.adicionar_entidade(Bloco(5 * TAMANHO_CELULA, TAMANHO_CELULA, destrutivel=True))
        bomba = colocar_bomba(self.jogo, self.fase, 2, 1)
        bomba.chutar(1, 0)
        rodar(self.fase, 120)
        self.assertEqual(bomba.celula, (4, 1))

    def test_explode_alinhada_no_meio_do_deslize(self) -> None:
        bomba = colocar_bomba(self.jogo, self.fase, 1, 1, delay=0.3)
        bomba.chutar(1, 0)
        rodar(self.fase, 25)
        explosoes = [e for e in self.fase.entidades if isinstance(e, Explosao)]
        self.assertEqual(len(explosoes), 1)
        self.assertNotIn(bomba, self.fase.entidades)
        self.assertEqual(Colisor.obter_celula_grid(explosoes[0].x, explosoes[0].y), (3, 1))

    def test_direcao_invalida_e_ignorada_quando_ja_desliza(self) -> None:
        bomba = colocar_bomba(self.jogo, self.fase, 1, 1)
        with self.assertRaises(ValueError):
            bomba.chutar(1, 1)
        bomba.chutar(0, 0)
        self.assertFalse(bomba.deslizando)
        bomba.chutar(1, 0)
        bomba.chutar(0, 1)  # ignorado: já está deslizando para a direita
        rodar(self.fase, 300)
        self.assertEqual(bomba.celula, (13, 1))


class TestHabilidadeDoJogador(unittest.TestCase):
    def setUp(self) -> None:
        self.jogo, self.fase = arena_vazia()
        self.jogador = self.jogo.jogador
        self.jogador.mover(1, 0, 0.001, self.fase)  # vira para a direita

    def test_chuta_a_bomba_da_frente_e_inicia_o_cooldown(self) -> None:
        bomba = colocar_bomba(self.jogo, self.fase, 2, 1)
        self.assertTrue(self.jogador.habilidade_pronta)
        self.jogador.usar_habilidade(self.fase)
        self.assertTrue(bomba.deslizando)
        self.assertFalse(self.jogador.habilidade_pronta)
        self.assertAlmostEqual(self.jogador._tempo_recarga_habilidade, COOLDOWN_HABILIDADE_KICKER)

    def test_sem_bomba_na_frente_nao_gasta_cooldown(self) -> None:
        self.jogador.usar_habilidade(self.fase)
        self.assertTrue(self.jogador.habilidade_pronta)

    def test_nao_chuta_durante_o_cooldown(self) -> None:
        self.jogador._tempo_recarga_habilidade = 5.0
        bomba = colocar_bomba(self.jogo, self.fase, 2, 1)
        self.jogador.usar_habilidade(self.fase)
        self.assertFalse(bomba.deslizando)

    def test_cooldown_diminui_com_o_tempo(self) -> None:
        self.jogador._tempo_recarga_habilidade = 1.0
        self.jogador.atualizar(0.4, self.fase)
        self.assertAlmostEqual(self.jogador._tempo_recarga_habilidade, 0.6)


class TestCanhao(unittest.TestCase):
    def setUp(self) -> None:
        self.jogo, self.fase = arena_vazia()
        self.jogador = self.jogo.jogador

    def test_volta_para_a_arma_base_quando_a_municao_acaba(self) -> None:
        base = self.jogador.arma
        canhao = ArmaCanhao()
        self.jogador.arma = canhao
        canhao.municao = 0
        self.jogador._atualizar_arma(0.016)
        self.assertIs(self.jogador.arma, base)

    def test_volta_para_a_arma_base_no_timeout(self) -> None:
        base = self.jogador.arma
        self.jogador.arma = ArmaCanhao()
        self.jogador._atualizar_arma(ArmaCanhao.TEMPO_DESCARTE + 0.1)
        self.assertIs(self.jogador.arma, base)

    def test_mantem_a_municao_das_bombas_no_ar(self) -> None:
        base = self.jogador.arma
        base.disparar(self.jogador, self.fase)
        municao = base.municao
        self.jogador.arma = ArmaCanhao()
        self.jogador._atualizar_arma(ArmaCanhao.TEMPO_DESCARTE + 0.1)
        self.assertIs(self.jogador.arma, base)
        self.assertEqual(self.jogador.arma.municao, municao)

    def test_direcao_olhando(self) -> None:
        self.jogador.mover(0, 1, 0.001, self.fase)
        self.assertEqual(self.jogador.direcao_olhando, (0, 1))
        self.jogador.mover(1, 0, 0.001, self.fase)
        self.assertEqual(self.jogador.direcao_olhando, (1, 0))


class TestBotBuilder(unittest.TestCase):
    def setUp(self) -> None:
        self.jogo, self.fase = arena_vazia()

    def test_respeita_limite_de_blocos_e_cooldown(self) -> None:
        builder = BotBuilder(*Colisor.centro_da_celula(7, 5))
        self.fase.adicionar_entidade(builder)
        builder._direcao_x, builder._direcao_y = 1, 0
        builder.usar_habilidade(self.fase)
        builder.usar_habilidade(self.fase)  # bloqueado pelo cooldown de 3s
        self.assertEqual(builder.blocos_ativos, 1)
        for _ in range(30):
            builder._tempo_recarga_habilidade = 0
            builder._direcao_x, builder._direcao_y = random.choice(builder.DIRECOES)
            builder.usar_habilidade(self.fase)
        self.assertLessEqual(builder.blocos_ativos, MAX_BLOCOS_BUILDER)

    def test_nao_constroi_sobre_combatente(self) -> None:
        outro = BotKicker(*Colisor.centro_da_celula(7, 5))
        builder = BotBuilder(*Colisor.centro_da_celula(6, 5))
        self.fase.adicionar_entidade(outro)
        self.fase.adicionar_entidade(builder)
        builder._direcao_x, builder._direcao_y = 1, 0
        builder.usar_habilidade(self.fase)
        self.assertEqual(builder.blocos_ativos, 0)

    def test_nao_se_empareda_no_canto(self) -> None:
        # Num canto, o espaço livre é pequeno: construir o deixaria preso.
        builder = BotBuilder(*Colisor.centro_da_celula(1, 1))
        self.fase.adicionar_entidade(builder)
        for _ in range(4):
            for direcao in builder.DIRECOES:
                builder._tempo_recarga_habilidade = 0
                builder._direcao_x, builder._direcao_y = direcao
                builder.usar_habilidade(self.fase)
        from bomb_royale.navegacao import Navegacao

        livres = Navegacao.contar_alcancaveis(builder.celula, self.fase.celulas_bloqueadas(), 10)
        self.assertGreaterEqual(livres, 10)


class TestIADosBots(unittest.TestCase):
    def setUp(self) -> None:
        self.jogo, self.fase = arena_vazia()

    def test_bot_foge_da_propria_bomba_e_sobrevive(self) -> None:
        bot = BotKicker(*Colisor.centro_da_celula(7, 5))
        self.fase.adicionar_entidade(bot)
        x, y = self.fase.posicao_na_celula(7, 5, Bomba.LARGURA, Bomba.ALTURA)
        self.fase.adicionar_entidade(Bomba(ArmaBomba(2), bot, self.fase, x, y, 3))
        rodar(self.fase, 240)
        self.assertEqual(bot.vida, 3)

    def test_zona_de_perigo_para_na_parede_e_no_destrutivel(self) -> None:
        self.fase.adicionar_entidade(Bloco(5 * TAMANHO_CELULA, TAMANHO_CELULA, destrutivel=True))
        alcance = self.fase.celulas_de_alcance(3, 1, 3)
        self.assertIn((5, 1), alcance)
        self.assertNotIn((6, 1), alcance)
        self.assertNotIn((0, 1), self.fase.celulas_de_alcance(1, 1, 3))

    def test_todos_os_tipos_da_fabrica_rodam_sem_erro(self) -> None:
        for tipo in FabricaInimigos.TIPOS:
            bot = FabricaInimigos.criar(tipo, *Colisor.centro_da_celula(7, 5))
            self.assertIsInstance(bot, InimigoBot)
            self.fase.adicionar_entidade(bot)
        rodar(self.fase, 600)

    def test_bots_soltam_bombas_numa_partida(self) -> None:
        random.seed(5)
        jogo = Jogo()
        jogo.jogador.arma.municao = 0
        bombas = 0
        disparar = ArmaBomba.disparar

        def contar(self: ArmaBomba, combatente: Combatente, fase: Fase) -> None:
            nonlocal bombas
            antes = len(fase.bombas)
            disparar(self, combatente, fase)
            bombas += len(fase.bombas) - antes

        ArmaBomba.disparar = contar  # type: ignore[method-assign]
        try:
            for _ in range(900):
                jogo._atualizar(1 / 30)
        finally:
            ArmaBomba.disparar = disparar  # type: ignore[method-assign]
        self.assertGreater(bombas, 10)


class TestHabilidadesDosColegas(unittest.TestCase):
    """Integração das habilidades implementadas por Gustavo (Kicker e Jumper)."""

    def setUp(self) -> None:
        self.jogo, self.fase = arena_vazia()

    def test_bot_kicker_chuta_a_bomba_da_frente(self) -> None:
        kicker = BotKicker(*Colisor.centro_da_celula(2, 1))
        self.fase.adicionar_entidade(kicker)
        bomba = colocar_bomba(self.jogo, self.fase, 3, 1)
        kicker._direcao_x, kicker._direcao_y = 1, 0
        kicker.usar_habilidade(self.fase)
        self.assertTrue(bomba.deslizando)
        self.assertFalse(kicker.habilidade_pronta)
        rodar(self.fase, 300)
        self.assertEqual(bomba.celula, (13, 1))

    def test_bot_jumper_pula_um_bloco_mas_nao_dois(self) -> None:
        from bomb_royale.bot_jumper import BotJumper

        jumper = BotJumper(*Colisor.centro_da_celula(2, 1))
        self.fase.adicionar_entidade(jumper)
        self.fase.adicionar_entidade(Bloco(3 * TAMANHO_CELULA, TAMANHO_CELULA, destrutivel=True))
        jumper._direcao_x, jumper._direcao_y = 1, 0
        jumper.usar_habilidade(self.fase)
        self.assertEqual(jumper.celula, (4, 1))

        outro = BotJumper(*Colisor.centro_da_celula(6, 1))
        self.fase.adicionar_entidade(outro)
        self.fase.adicionar_entidade(Bloco(7 * TAMANHO_CELULA, TAMANHO_CELULA, destrutivel=True))
        self.fase.adicionar_entidade(Bloco(8 * TAMANHO_CELULA, TAMANHO_CELULA, destrutivel=True))
        outro._direcao_x, outro._direcao_y = 1, 0
        outro.usar_habilidade(self.fase)
        self.assertEqual(outro.celula, (6, 1))


class TestDisparoDoCanhaoEFumaca(unittest.TestCase):
    """Regressão do merge do PR #12: disparo, respawn do canhão e fumaça do Smoker (Lucas)."""

    def setUp(self) -> None:
        self.jogo, self.fase = arena_vazia()
        self.jogador = self.jogo.jogador
        self.jogador.mover(1, 0, 0.001, self.fase)  # vira para a direita

    def disparar_canhao(self) -> None:
        self.jogador.arma = ArmaCanhao()
        self.jogador.arma.disparar(self.jogador, self.fase)

    def test_tiro_para_na_parede_do_mapa(self) -> None:
        self.disparar_canhao()
        rastros = [e for e in self.fase.entidades if isinstance(e, RastroCanhao)]
        self.assertEqual(len(rastros), 1)
        self.assertEqual(rastros[0]._celulas, [(coluna, 1) for coluna in range(2, 14)])

    def test_tiro_elimina_combatente_e_para_no_primeiro_bloco(self) -> None:
        alvo = BotKicker(*Colisor.centro_da_celula(4, 1))
        self.fase.adicionar_entidade(alvo)
        primeiro = Bloco(7 * TAMANHO_CELULA, TAMANHO_CELULA, destrutivel=True)
        depois = Bloco(9 * TAMANHO_CELULA, TAMANHO_CELULA, destrutivel=True)
        self.fase.adicionar_entidade(primeiro)
        self.fase.adicionar_entidade(depois)
        self.disparar_canhao()
        self.assertFalse(alvo.ativo)
        self.assertFalse(primeiro.ativo)
        self.assertTrue(depois.ativo)
        self.assertEqual(self.jogador.pontuacao, 160)  # 150 pelo combatente + 10 pelo bloco

    def test_tiro_detona_bomba(self) -> None:
        bomba = colocar_bomba(self.jogo, self.fase, 5, 1)
        self.disparar_canhao()
        self.assertFalse(bomba.ativo)

    def test_canhao_reaparece_em_celula_livre_depois_de_10s(self) -> None:
        self.disparar_canhao()  # munição 0: o jogador volta para a ArmaBomba no próximo quadro
        rodar(self.fase, int(9 * 30), dt=1 / 30)
        self.assertFalse(any(isinstance(e, CanhaoPickup) for e in self.fase.entidades))
        rodar(self.fase, int(1.5 * 30), dt=1 / 30)
        pickups = [e for e in self.fase.entidades if isinstance(e, CanhaoPickup)]
        self.assertEqual(len(pickups), 1)
        celula = Colisor.obter_celula_grid(*pickups[0].retangulo.center)
        self.assertFalse(self.fase.mapa.eh_parede(*celula))
        self.assertNotIn(celula, self.fase.celulas_bloqueadas())

    def test_fumaca_do_smoker_some_depois_de_5s(self) -> None:
        smoker = BotSmoker(*Colisor.centro_da_celula(7, 5))
        self.fase.adicionar_entidade(smoker)
        smoker.usar_habilidade(self.fase)
        self.assertTrue(any(isinstance(e, Fumaca) for e in self.fase.entidades))
        rodar(self.fase, int(5.2 * 30), dt=1 / 30)
        self.assertFalse(any(isinstance(e, Fumaca) for e in self.fase.entidades))


if __name__ == "__main__":
    unittest.main()
