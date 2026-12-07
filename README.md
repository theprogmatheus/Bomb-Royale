# BOMB ROYALE

Bomb Royale é uma adaptação de Bomberman desenvolvida sob o paradigma orientado a objetos em Python com
Pygame. Em vez de labirintos contra monstros estáticos, a partida ocorre em formato Battle Royale: cada partida tem
4 combatentes, um em cada canto da arena. O jogador enfrenta 3 bots autônomos, sorteados a cada partida entre
`BotBuilder`, `BotKicker`, `BotJumper`, `BotSmoker` e `BotAngel`, que disputam o controle da arena com regras e
objetivos idênticos aos do jogador humano (destruir blocos, coletar itens e eliminar rivais). O último combatente vivo
vence a partida.

## Como executar

Requisitos: Python 3 (testado com 3.13).

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python main.py
```

No Windows, use `.venv\Scripts\pip` e `.venv\Scripts\python` no lugar de `.venv/bin/pip` e `.venv/bin/python`.

O ponto de entrada do jogo é o arquivo `main.py`.

## Controles

| Tecla | Ação |
|---|---|
| `W` / `A` / `S` / `D` ou setas | Mover o jogador |
| `Espaço` | Soltar bomba / disparar arma equipada |
| `E` | Habilidade especial: chuta a bomba da célula à frente (cooldown de 60s) |
| `R` | Reiniciar partida na tela de fim de jogo |
| `ESC` | Sair do jogo |

## Estrutura

| Caminho | Conteúdo |
|---|---|
| `main.py` | Ponto de entrada |
| `bomb_royale/` | Código-fonte (entidades, armas, bots, fábrica, placar e HUD) |
| `assets/` | Imagens e sprite sheets |
| `assets/maps/` | Mapas da arena (um `.png` por mapa, veja abaixo) |
| `tests/` | Testes automatizados dos mapas e da partida |
| `docs/` | Proposta do jogo, diagrama de classes, PDFs de entrega, tarefas e registro de uso de IA |

## Mapas

Cada mapa é um `.png` em `assets/maps/` de **15x13 pixels**: um pixel por célula da arena. Uma partida sorteia um dos
arquivos da pasta, então para criar um mapa novo basta salvar outro `.png` lá.

| Cor do pixel | Célula |
|---|---|
| Preto `(0, 0, 0)` | Parede indestrutível |
| Cinza `(61, 61, 61)` | Bloco destrutível |
| Branco `(255, 255, 255)` | Chão livre |

Regras (validadas ao carregar, com mensagem de erro indicando a célula): a borda é toda parede; os quatro cantos
`(1,1)`, `(13,1)`, `(1,11)` e `(13,11)` são os pontos de nascimento e precisam estar livres, com pelo menos 5 células
livres ligadas; o centro `(7,6)` também precisa estar livre (é onde nasce o canhão). O jogador nasce sempre no canto
superior esquerdo e os 3 bots sorteados ocupam os outros cantos.

Para rodar os testes: `.venv/bin/python -m unittest discover -s tests -t .`
