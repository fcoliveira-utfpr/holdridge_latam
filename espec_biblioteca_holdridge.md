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

---

## Adendo 2 (07/12/2026): região pela BT0 com correção de latitude monotônica

### Problema
Com o adendo 1, a região latitudinal sai da BT0t (meses ao nível do mar recortados em [0, 30], **sem** a correção
de latitude). Fora do Equador, isso põe no tropical áreas que a literatura e os mapas nacionais tratam como
subtropicais. Na América Latina 1991–2020 (CHELSA, 1 km, `metodo_hexagono="faixas"`) ficaram tropicais 92% do
México (Sonora, Chihuahua, Baixa Califórnia), 71% do Paraguai (o Chaco inteiro) e 12% da Argentina.

A correção de latitude crua (Holdridge 1967: T − 3·|lat|/100·(T − 24)² para T > 24) não serve para a região,
porque não é monotônica. Acima do pico da parábola, uma terra baixa **mais quente** fica com BT **menor**; esse era
o problema B. Ao nível do mar, a 10° de latitude: T = 27 dá 24,43, mas T = 28 dá 23,20.

### Correção proposta
1. **Correção monotônica da temperatura mensal ao nível do mar.**
   - T0_m = T_m + lapse·altitude/1000, recortada em 0 por baixo.
   - Se T0_m ≤ 24, f(T0_m) = T0_m.
   - Se T0_m > 24: x = min(T0_m − 24, x*), com x* = 1/(0,06·|lat|) (o pico da parábola; x* = ∞ em lat = 0),
     e f(T0_m) = 24 + x − 0,03·|lat|·x².
   - Depois do pico, a curva fica plana em 24 + 1/(0,12·|lat|) em vez de descer.
   - Recortar f em [0, 30].
   - **BT0c** = média dos 12 f(T0_m).
2. **Região latitudinal pela BT0c** (mesmos limites: 1,5 / 3 / 6 / 12 / 24; regra difusa de Lugo sobre a BT0c,
   como hoje sobre a BT0t). A geada continua separando temperado quente × subtropical na fileira de 12–24.
3. **Faixa altitudinal e fileira do hexágono pela BT efetiva**, BTef = BT0c − (BT0t − BTt).
   - BT0t − BTt é o resfriamento pela altitude, calculado como no adendo 1, sem correção.
   - Assim, na altitude 0 a BTef é igual à BT0c e a faixa é sempre basal; região e faixa nunca se contradizem.
   - Subir a altitude nunca esquenta a faixa.
   - Limites das faixas: os do adendo 1, aplicados à BTef.
4. **Não muda:**
   - a ETP e a razão ETP/P, que continuam com a BT corrigida do local;
   - o hexágono dentro da fileira (P e ETP/P);
   - `metodo_hexagono="centroide"`.
5. **Novas saídas:** `biotemperatura_nivel_mar_corrigida` (BT0c) e `biotemperatura_efetiva` (BTef). Manter
   `biotemperatura_termica` e `biotemperatura_nivel_mar` (BT0t) para comparação.
6. **Opcional:** um parâmetro `regiao_por={"corrigida","termica"}` (padrão `"corrigida"`), para manter o
   comportamento do adendo 1 na análise de sensibilidade.

### Testes de aceitação (12 meses iguais, salvo indicação)
| Caso | Entrada | BT0t | BT0c esperada | Região / faixa |
|---|---|---|---|---|
| A | lat 0, T = 27, alt 0 | 27,00 | 27,00 | tropical, basal |
| B | lat 10, T = 28, alt 0 | 28,00 | **24,83** (a crua daria 23,20) | tropical, basal |
| C | lat −23, T = 29,28,27,24,21,19,19,21,23,26,27,29, alt 0 | 24,42 | **22,76** | subtropical (sem geada) ou temperado quente (com geada), basal |
| D | lat 5, T = 15, alt 2000 | 27,00 | 25,65 (BTef 13,65) | tropical, montana baixa |
| E | lat 9,5, T = 27, alt 0 | 27,00 | 24,88 | tropical, basal (o caso da Costa Rica, problema B) |

Mais três testes:
- **Monotonicidade:** para lat ∈ {0, 5, 10, 20, 30} e T0 de 0 a 40 °C, f(T0) é não decrescente.
- **Altitude:** para o mesmo T0, aumentar a altitude nunca dá uma faixa mais quente; a altitude 0 dá sempre faixa basal.
- **Continuidade com o adendo 1:** com lat = 0, BT0c = BT0t e BTef = BTt.

### Conferência com os dados (holdridge_latam, leitura a ~7 km, gradiente 6 °C/km)
% da área com região tropical:

| | Adendo 1 (BT0t) | Correção crua | **Monotônica (proposta)** |
|---|---|---|---|
| Costa Rica | 100 | 85 | **100** |
| Panamá | 100 | 100 | **100** |
| Colômbia | 100 | 86 | **100** |
| Brasil | 93 | 47 | **87** |
| Peru | 94 | 50 | **93** |
| Bolívia | 100 | 4 | **93** |
| México | 91 | 0 | **45** |
| Paraguai | 71 | 0 | **5** |
| Argentina | 12 | 0 | **3** |

A proposta preserva o tropical onde ele é certo (América Central, Amazônia, Andes tropicais) e tira o Chaco e o
norte do México. A correção crua destrói o tropical (Bolívia 4%, Brasil 47%).

---

## Adendo 3 (07/12/2026): faixa pela BTt, não pela BTef (corrige um erro meu no adendo 2)

### Problema
A região pela BT0c (adendo 2) funcionou: o México e o Paraguai saem do tropical. O erro está no item 3 do adendo 2,
que é meu: a faixa pela **BTef = BT0c − (BT0t − BTt)**.
- A correção monotônica achata a BT0c logo acima de 24 em toda baixada a 8–12° de latitude. Na Costa Rica, a BT0c
  fica entre 24,59 e 24,94 (p5–p95).
- Com isso sobra menos de 1 °C de folga, e qualquer altitude de ~150 m já leva a BTef para baixo de 24: tudo vira
  **premontano**.

Faixa basal na Costa Rica (CHELSA 1991–2020, 1 km), por altitude:

| Altitude | 1.4.0 (BTt) | 1.5.0 (BTef) |
|---|---|---|
| 0–200 m | 100% | 83% |
| 200–400 m | 79% | **0%** |
| 400–600 m | 22% | 0% |
| ≥ 600 m | 0% | 0% |

O mapa oficial (Bolaños e Watson, 1993) põe a transição basal–premontana por volta de 500–700 m. A 1.4.0 (BTt) é a
mais próxima; a 1.5.0 joga a transição para ~150 m.

### Correção
Manter a região pela BT0c (adendo 2) e voltar a **faixa e a fileira do hexágono para a BTt** (como no adendo 1),
com uma trava:
1. Região latitudinal pela BT0c, como na 1.5.0, com a regra difusa e a geada iguais.
2. Faixa pela BTt com os limites do adendo 1: nival < 1,5, alpina < 3, subalpina < 6, montana < 12, montana baixa
   < 16,97 ou com geada, premontana < 24 (premontana só existe na região tropical).
3. **Trava:** se a BTt cai na fileira da região ou numa fileira mais quente, a faixa é **basal** e a fileira do
   hexágono é a da região.
   - Esse é o caso do Chaco: BTt 24,4, mas região subtropical pela BT0c, então fica basal subtropical, sem
     contradição.
   - Fora disso, a fileira do hexágono é a da BTt.
4. A `biotemperatura_efetiva` pode sair das saídas, ou ficar como diagnóstico (não decide nada).
5. Não muda: BT0c, ETP/razão ETP, hexágono dentro da fileira, `regiao_por`, modo `"centroide"`.

### Testes de aceitação
| Caso | Entrada (12 meses iguais) | BT0c | BTt | Esperado | 1.5.0 dava |
|---|---|---|---|---|---|
| A | lat 0, T 27, alt 0 | 27,00 | 27,00 | tropical basal | igual |
| B | lat 10, T 28, alt 0 | 24,83 | 28,00 | tropical basal | igual |
| C | lat −23, T 29,28,27,24,21,19,19,21,23,26,27,29, alt 0 | 22,76 | 24,42 | subtropical basal (sem geada); temperado quente basal (com geada) | igual |
| D | lat 5, T 15, alt 2000 | 25,65 | 15,00 | tropical montana baixa | igual |
| E | lat 9,5, T 27, alt 0 | 24,88 | 27,00 | tropical basal | igual |
| **F** | lat 9,5, T 25,2, alt 300 | 24,88 | 25,20 | **tropical basal** | premontana (BTef 23,08) |
| **G** | lat 9,5, T 22, alt 800 | 24,88 | 22,00 | tropical premontana | premontana (BTef 20,08) |

Testes globais:
- **Paridade com a 1.4.0:** onde a região é tropical nas duas versões, faixa e zona devem ser **idênticas** às da
  1.4.0. A Costa Rica inteira deve dar o mesmo mapa da 1.4.0.
- **Altitude:** subir a altitude nunca dá uma faixa mais quente; a altitude 0 dá sempre basal.
