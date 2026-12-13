# Toads of the Bayou — Tradução PT-BR

Tradução não oficial, feita por fãs, do jogo **Toads of the Bayou** para português do Brasil.

Este repositório contém apenas os textos traduzidos e os scripts que os aplicam. Nenhum arquivo do jogo é distribuído aqui: você precisa ter o jogo instalado.

## O que a tradução faz

- Traduz os 1.155 textos do jogo (cartas, falas, inimigos, missões, tutorial, interface, introdução e conquistas).
- Ocupa o lugar do **espanhol**: no menu de idiomas, "Spanish" passa a aparecer como **Português**.
- Inglês, francês e alemão continuam funcionando normalmente.

## Instalação

Requisitos: Windows, o jogo instalado pela Steam e [Python 3.10+](https://www.python.org/downloads/).

1. Feche o jogo.
2. Copie este repositório para dentro da pasta do jogo, com o nome `PTBR`:

   ```
   ...\steamapps\common\Toads of the Bayou\PTBR\
   ```

3. Nessa pasta, instale a dependência e aplique a tradução:

   ```
   pip install -r requirements.txt
   python tools\apply.py
   ```

4. Abra o jogo e escolha **Português** no menu de idiomas.

Na primeira execução, o script guarda uma cópia dos arquivos originais em `PTBR\backup\`.

## Desinstalação

Copie os arquivos de `PTBR\backup\` de volta para `Toads of the Bayou_Data\`, ou use "Verificar integridade dos arquivos" na Steam.

## Depois de uma atualização do jogo

Atualizações da Steam restauram os arquivos originais. Para reaplicar:

1. Apague a pasta `PTBR\backup\` (ela guarda os arquivos da versão antiga).
2. Rode `python tools\apply.py` de novo.

Se a atualização tiver adicionado textos novos, o script avisa quais termos estão sem tradução.

## Como contribuir

Os textos ficam em `pt/*.tsv`, um por linha, no formato:

```
<número do termo><TAB><texto traduzido>
```

- Quebras de linha são escritas como `\n`.
- As marcações (`<draw>`, `<b>`, `<kw=burn>` etc.) devem ser mantidas exatamente como no original.
- `python tools\apply.py --check` valida os arquivos sem alterar o jogo.
- `python tools\export.py` gera `source.json` com os textos originais para consulta (não é versionado).

### Vocabulário adotado

| Inglês | Português |
|---|---|
| Stab / Shoot | Estocar / Atirar |
| Push / Pull | Empurrar / Puxar |
| Draw / Discard | Comprar / Descartar |
| Heal / Cure | Curar / Purificar |
| Block / Strength / Accuracy | Bloqueio / Força / Precisão |
| Burn / Poison / Slime / Stun | Queimadura / Veneno / Gosma / Atordoamento |
| AP / HP | PA / PV |
| Sticky / Timed / Consume | Grudenta / Cronometrada / Consumir |
| Veve / Fetish | Vevê / Fetiche |
| Tile | Casa |

## Como funciona

O jogo usa Unity com o plugin I2 Localization. `tools/apply.py` regrava a tabela de textos em `resources.assets`, substituindo a coluna do espanhol, e renomeia o idioma na tabela e no seletor de idiomas das cenas `level0` e `level1`.

## Aviso

Projeto de fãs, sem vínculo com os desenvolvedores ou a distribuidora do jogo. Toads of the Bayou e seus textos originais pertencem aos respectivos donos.
