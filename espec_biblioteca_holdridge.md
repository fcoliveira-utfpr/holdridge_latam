# Especificação para a agrometeorologiapy: correções do Holdridge completo (pós 1.3.0)

Origem: prova de conceito da Costa Rica no `holdridge_latam` (2026-12-06), com a 1.3.0. Decisão aprovada pelo usuário.
Função afetada: `classificacao_holdridge_grade` / `holdridge_classification_grid` (e a versão de um local).

## Problema A: hexágono e região/faixa saem de critérios diferentes
**Na 1.3.0:** o hexágono é o de centro mais próximo em 3D (log2 BT, log2 P, log2 ETP/P), mas a região e a faixa saem
dos limiares de BT. Na borda entre fileiras, os dois discordam.
- Exemplo (CR): terras baixas do Caribe, 49 m, BT 24,0–25,0 °C, P ~3.400 mm → região tropical, faixa basal e hexágono
  29 ("Floresta muito úmida subtropical"), em ~9.900 km².
- Consequência: códigos diferentes com o mesmo nome (2960/2970, 3660/3670).

**Correção:** novo parâmetro `metodo_hexagono` (en: `hex_method`), com padrão `"faixas"` (en: `"bands"`).
1. **Fileira** pela biotemperatura real (limiares 1,5 · 3 · 6 · 12 · 24 °C; 12–24 dividido em temperado quente e
   subtropical pela geada ou pela linha crítica de 16,97 °C).
2. **Hexágono** dentro dessa fileira: centro mais próximo em 2D (log2 P, log2 ETP/P).
3. **Faixa**: a fileira da BT real comparada com a região (de BT0); se forem a mesma fileira, a faixa é basal.

Com isso, hexágono, região e faixa nunca se contradizem e cada código (id38, região, faixa) tem um nome único.
O comportamento atual fica como `"centroide"` (en: `"nearest_centroid"`), para sensibilidade e comparação com Leemans/Elsen.

## Problema B: região tropical inalcançável pela BT0
**Na 1.3.0:** a BT0 usa a correção de latitude dos meses com t > 24 °C, e essa correção limita a biotemperatura em
~25 °C. Pior: ela é **não monotônica** (a BT0 cai quando a temperatura sobe além de ~26 °C ao nível do mar). A regra
fuzzy exige 26,89 °C para "tropical".
- Na CR, a BT0 vai de 23,8 a 24,9 °C (p10–p99), e 0% da área sai tropical.
- Nenhum pixel cai na faixa premontana, e as encostas médias (~850 m) saem "subtropical basal".

**Correção:**
1. **BT0 só para a região:** temperaturas mensais + 6 °C/km × altitude, meses fora de 0–30 °C valendo 0, **sem** a
   correção de latitude dos meses quentes. A correção continua na BT real (hexágono e faixa).
2. **Regra fuzzy só nas fileiras frias** (1,68 · 3,36 · 6,72 · 13,44 °C). Fronteira subtropical/tropical em
   **BT0 ≥ 24 °C**, sem margem. Entre 12 e 24 °C, temperado quente/subtropical pela geada (`geada`) ou pela linha
   crítica (16,97 °C), como hoje.

Simulação na CR (mesmas normais CHELSA 1991–2020):

| Regra da região | % tropical |
|---|---|
| 1.3.0 (BT0 com correção, fuzzy 26,89) | 0 |
| BT0 com correção, limiar 24 | 84 |
| **BT0 sem correção, limiar 24 (proposta)** | **100** |

Faixas com a proposta: basal 46%, premontana 29%, montana baixa 6,5%, montana 2,6%, subalpina/alpina 0,1%.

## Testes de aceitação (acrescentar)
- Exemplo de Lugo et al. (1999) inalterado: P = 500, BT = 5,95 a 17 m → "Floresta úmida boreal" (fuzzy) e
  "Floresta úmida subalpina temperada fria" (sem fuzzy).
- Local tropical de baixada (ex.: T = 27 °C em todos os meses, lat 10°, 50 m, P 3.500 mm) → região tropical, faixa
  basal, hexágono da fileira tropical ("Floresta muito úmida tropical").
- Mesmo clima reduzido a ~1.000 m (T ≈ 21 °C) → região tropical, **faixa premontana**.
- Com `metodo_hexagono="faixas"`, para qualquer entrada: a fileira do hexágono = a fileira da BT real.
- Unicidade: o mapeamento (id38, região, faixa) → nome é injetivo.
- `id38` da 1.2.0 preservado só com `metodo_hexagono="centroide"` (compatibilidade CL/AR/PY/BR).

## Adendo 1 (2026-12-06): uma só biotemperatura térmica
A sessão da biblioteca apontou dois efeitos da correção B: (1) faixa premontana ao nível do mar em baixadas quentes
fora do equador (a BT real corrigida fica < 24 e a BT0 sem correção ≥ 24; ex.: lat 20°, T 26 °C, 0 m); (2) BT0 = 0
quando T₀ > 30 °C em todos os meses (ex.: 26 °C a 1.000 m). A causa comum é usar biotemperaturas diferentes
para a região e para a faixa.

**Regra (substitui o item B.1):**
- **BT térmica** (`BTt`) = média dos 12 meses de T limitada a [0, 30] °C (abaixo de 0 vale 0; **acima de 30 vale 30**),
  **sem** correção de latitude. **BT0t** = a mesma fórmula com T + 6 °C/km × altitude.
- No modo `"faixas"`, `BTt` e `BT0t` decidem tudo o que é térmico:
  - região = fileira de `BT0t` (fuzzy só nas fileiras frias; tropical se `BT0t` ≥ 24; geada/linha crítica em 12–24);
  - faixa = fileira de `BTt` comparada com a região;
  - fileira do hexágono = fileira de `BTt`.
- A BT de Holdridge com correção de latitude (a da 1.3.0) continua sendo a saída `biotemperatura` e entra em
  ETP = 58,93 × BT e na razão ETP/P, ou seja, só na escolha do hexágono **dentro** da fileira (umidade).
- Modo `"centroide"`: tudo igual à 1.3.0 (paridade com CL/AR/PY/BR).
- Nova saída: `biotemperatura_termica` (`BTt`); `biotemperatura_nivel_mar` passa a ser `BT0t`.

**Testes a acrescentar:**
- Altitude 0 → faixa basal, para qualquer T e latitude (ex.: lat 20°, T 26 °C; lat 10°, T 28 °C; lat 30°, verão de 32 °C).
- Monotonicidade: para o mesmo clima ao nível do mar, subir a altitude nunca leva a uma faixa mais quente.
- 26 °C a 1.000 m: `BT0t` = 30 (não 0) → região tropical; `BTt` = 26 → faixa basal.
- Yucatán típico (lat 20°, T 24–29 °C, 0 m, P 1.100 mm) → região tropical, faixa basal, hexágono da fileira tropical.
