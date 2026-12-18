# Ferramentas de escrita

Apoios ao trabalho do livro. Não é conteúdo do livro — é bancada de oficina.

## `rimas/`

Listas de rimas em português (pt-PT) para as classes `-ida` e `-ido`, geradas
a partir do dicionário hunspell e silabificadas com pyphen.

| Ficheiro | Conteúdo |
|---|---|
| `rimas-ida.md` | **836** rimas em `-ida` (*perdida*), agrupadas pela consoante de ataque da tónica |
| `rimas-ido.md` | **835** rimas em `-ido` (*ferido*, *tremido*), idem |
| `rica-perdida.txt` | **114** rimas ricas de *perdida* (`-dida`) |
| `rica-ferido.txt` | **65** rimas ricas de *ferido* (`-rido`) |
| `rica-tremido.txt` | **30** rimas ricas de *tremido* (`-mido`) |
| `raw-ida.txt`, `raw-ido.txt` | TSV `palavra ⇥ ataque da tónica` |
| `expand.py`, `format.py` | pipeline reprodutível |

```bash
python3 expand.py   # expande o dicionário → raw-*.txt
python3 format.py   # agrupa e escreve rimas-*.md
```

### Método

1. `pt_PT.dic` + `pt_PT.aff` (43 886 lemas) expandidos com as regras SFX/PFX →
   **967 241 formas**.
2. Silabificação `pyphen` pt_PT, com correção de hiato (`sa-í-da`, `ru-í-do`).
3. Localização da tónica pelas regras do português: acento gráfico manda; sem
   acento e terminação em `-a/-o`, a tónica é a penúltima sílaba.
4. Só entram palavras cuja **tónica é um `i` seguido de `-da/-do`**, o que exclui
   por construção as proparoxítonas (*dívida, válida, sólida, líquida, úmida*).

As 1 671 formas finais foram validadas pelo próprio `hunspell -d pt_PT`: 0 erros.

### Limitações

- `-ida` e `-ido` **não rimam entre si** (a vogal final conta).
- Inclui formas raras/arcaicas do dicionário (*crida, desaurido, fradicida*): é
  exaustivo, não é lista de frequência.
- Lacunas herdadas do dicionário: **`olvido` não está no `pt_PT.dic`**, apesar de
  ser rima legítima de *ferido*.
- Sem plurais nem outras terminações: o filtro é estrito.

## Licença

O código desta pasta (`.py`) está sob **GPL-3.0**. As listas geradas
(`rimas-*.md`, `raw-*.txt`) são dados derivados de um dicionário livre e podem
ser reutilizadas livremente. Os textos do livro têm licença própria:
ver [`LICENSE-textos.md`](../LICENSE-textos.md).
