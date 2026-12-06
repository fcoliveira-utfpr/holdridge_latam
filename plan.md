# plan.md — Zonas de Vida de Holdridge da América Latina continental (México → Terra do Fogo): classificação completa, validação e mudanças observadas

> Versão 2 do projeto. O plano anterior (EUA) está guardado em `plan_usa.md` e pode virar um segundo artigo.
> Base: série ClimaTec (CL · AR · PY · BR), `agrometeorologiapy` (a ser estendida para Holdridge completo) e
> Lugo et al. (1999, `refs/us.pdf`) como referência de método (regra fuzzy, linha de geada, validação por kappa).

---

## 0. Ideia central

O sistema de Holdridge nasceu na América tropical (Holdridge 1947, 1967; Costa Rica). Entre os anos 1950 e 1980,
dezenas de **mapas nacionais de zonas de vida** foram feitos (Peru, Colômbia, Venezuela, Equador, Costa Rica,
Panamá, Guatemala, Honduras, Bolívia, México… e, mais recentemente, a Argentina). Esses mapas usaram poucas estações,
foram traçados à mão em boa parte e **nunca foram harmonizados** entre países. Também não existe um mapa continental com a hierarquia completa
(região latitudinal × faixa altitudinal × umidade) a ~1 km, nem uma avaliação das mudanças observadas.

Propostas do artigo:
1. **Primeiro mapa harmonizado e completo** de zonas de vida da América Latina continental (México, América Central e América do Sul), a ~1 km (CHELSA V2.1, 1991–2020).
2. **Validação contra os mapas nacionais históricos de Holdridge**: uma validação "dentro do próprio sistema", que nenhum estudo global fez. Somam-se uma validação funcional (NPP, GEDI, biomassa) e uma de cobertura (MapBiomas).
3. **Mudanças observadas**: normais de 1961–90 × 1991–2020, **normais móveis de 30 anos** (1930–2024), tendências pixel a pixel, **subida das faixas altitudinais nos Andes e na América Central** (m/década) e atribuição T × P.
4. **Entregas**: COG com DOI, **app GEE**, página GitHub (ES · PT · EN) por país e por unidade de 1º nível.

**Pergunta:** *Como se distribuem as zonas de vida de Holdridge na América Latina continental com dados atuais, quanto os mapas nacionais clássicos ainda valem, e onde e por que (T ou P) as zonas mudaram desde meados do século XX?*

### Lacuna
| Trabalho | O que fez | O que falta |
|---|---|---|
| Mapas nacionais (Tosi 1960; Espinal & Montenegro 1963; Ewel & Madriz 1968; ONERN 1976; Cañadas 1983; Bolaños & Watson 1993; Derguy et al. 2019…) | zonas completas por país | harmonização, dados atuais, mudança, incerteza |
| Elsen et al. 2021 (GCB) | mudanças globais 1901–20 → 1979–2013, ~1 km | sem faixas altitudinais completas, sem validação regional, sem teste estatístico pixel a pixel |
| Navarro et al. 2024 (npj) | incerteza da P nas zonas (CMIP6) | foco em projeções; não usa observações regionais |
| Derguy et al. 2021 (Austral Ecol.) | tendências e projeções nas ecorregiões da Argentina | só Argentina |
| Lima et al. 2022 (TAC); Birkel et al. 2021; Khatun et al. 2013 | Brasil, Costa Rica, América Central (cenários) | variantes simplificadas; foco em cenários futuros |

### Hipóteses
- **H1.** Entre 1961–90 e 1991–2020, uma fração relevante da área (≥ 10%) mudou de zona. As mudanças se concentram (i) nos Andes, no Eixo Neovulcânico/Sierra Madre e nas montanhas centro-americanas (faixas altitudinais) e (ii) nos limites de umidade: norte do México (Sonora/Chihuahua), Corredor Seco centro-americano, Nordeste/Caatinga, Chaco, sul da Amazônia e Cerrado.
- **H2.** Nas montanhas domina a temperatura; nas terras baixas tropicais domina a precipitação/razão ETP.
- **H3.** As faixas altitudinais subiram de forma detectável, em m/década com IC, ao longo dos Andes.
- **H4.** A concordância com os mapas nacionais é maior nas florestas úmidas que nas zonas secas e nas de transição.
- **H5.** Na Amazônia e nos Andes, a incerteza da precipitação entre produtos é da mesma ordem que o sinal. A fração robusta da mudança é menor que a bruta (como em Navarro et al. 2024).

---

## 1. Decisões

| # | Decisão | Recomendação |
|---|---|---|
| D1 | Domínio | **Decidido: México + América Central (Guatemala → Panamá, + Belize) + América do Sul continental** (12 países + Guiana Francesa), cerca de 20,5 milhões de km². Limite norte: a fronteira México–EUA. Antilhas e ilhas oceânicas **fora** (o CHELSA é pouco confiável em ilhas pequenas, como no Chile); Cuba, Hispaniola e Jamaica podem entrar depois. |
| D2 | Classificação | **Holdridge completo** (nova versão da biblioteca, 3.0). As 38 zonas Jungkunst continuam como saída derivada (compatibilidade com CL/AR/PY/BR). |
| D3 | Produto principal | **CHELSA V2.1** (padrão da série, 1 km). Ensemble: TerraClimate, ERA5-Land, WorldClim 2.1, CHIRPS (só P), CRU TS (série longa). Produtos nacionais para checagem regional: CR2MET (CL), BR-DWGD/Xavier (BR), PISCO (PE). |
| D4 | Períodos | Mapa: 1991–2020. Comparação: 1961–90 × 1991–2020. Tendências: **1981–2024** (principal, com melhor cobertura de dados) e **1951–2024** (suplementar). Normais móveis: janelas terminando em 1930…2024 pelo método delta (3.4 F). |
| D5 | Unidades | País + 1º nível GADM (estados, departamentos, províncias, regiões). O 2º nível fica nos sites nacionais da série. |
| D6 | Revista | *Global Ecology and Biogeography* ou *Journal of Biogeography*. Se o sinal de mudança for forte, *Global Change Biology*. O dado pode sair como *data descriptor* (*Scientific Data*/*ESSD*). |
| D7 | Projeção para áreas | Igual-área: **Lambert Azimutal Igual-Área** centrado no domínio (por exemplo, lon −80°, lat −10°; conferir a distorção nos extremos do México e da Patagônia). O South America Albers não cobre bem o México. |
| D8 | Nome do projeto | **Decidido: `holdridge_latam`** (pasta renomeada; usar o mesmo nome no repositório GitHub). |

---

## 2. Dados

### 2.1 Clima
| Produto | Resolução | Período | Uso | Acesso |
|---|---|---|---|---|
| **CHELSA V2.1** mensal | ~1 km | 1980–2019/20 | mapa principal 1991–2020, base do método delta | COG (fluxo `p01_baixar_chelsa.py`) |
| CHELSA-W5E5 diário | ~1 km | 1979–2016 | **linha de geada** (dias com Tmin < 0 °C) | ISIMIP / CHELSA |
| ERA5-Land | ~9 km mensal/diário | 1950–presente | ensemble, tendências, geada | `ECMWF/ERA5_LAND/MONTHLY_AGGR` (GEE) |
| TerraClimate | ~4 km mensal | 1958–presente | ensemble, tendências (padrão da série) | `IDAHO_EPSCOR/TERRACLIMATE` |
| CRU TS 4.x | 0,5° mensal | 1901–presente | série longa, anomalias para normais móveis; o campo `stn` mede o apoio em estações | CEDA/UEA |
| CHIRPS 2.0 | 0,05° | 1981–presente | precipitação (50° S–50° N) | `UCSB-CHG/CHIRPS/PENTAD` |
| Daymet V4 | 1 km diário | 1980–presente | **México**: ensemble regional e geada (Tmin diária); cobre a América do Norte, incluindo o México | `NASA/ORNL/DAYMET_V4` |
| WorldClim 2.1 | 1 km | 1970–2000 | ensemble do mapa base | download / community catalog |
| CR2MET · BR-DWGD · PISCO | 5–10 km | variado | checagem regional | nacionais |

### 2.2 Estações
- **GHCN-Daily** e **NOAA GSOD** (padrão da série), com os filtros de completude já usados no Chile e na Argentina.
- Redes nacionais quando possível: INMET (BR), SMN (AR), DMC/DGA (CL), SENAMHI (PE/BO), IDEAM (CO), INAMHI (EC), SMN/CONAGUA (MX, base CLICOM).
- A validação por estações não é independente (CHELSA, CRU e CHIRPS usam estações). Por isso entram as validações 2.3 e 2.4.

### 2.3 Mapas nacionais de Holdridge (validação dentro do sistema; obter as versões digitais)
| País | Mapa | Situação |
|---|---|---|
| Argentina | Derguy et al. 2019 (USDA FS IITF-GTR-51), 1 km | digital (confirmar a disponibilidade do raster) |
| Peru | ONERN 1976 / Tosi 1960; versão digital do MINAM | GeoServidor MINAM |
| Colômbia | Espinal & Montenegro 1963 / IGAC (zonas de vida) | IGAC / SIAC |
| Costa Rica | Bolaños & Watson 1993 (Mapa ecológico, CCT) | SNIT / Atlas CR |
| Equador | Cañadas 1983 | MAE / digitalizar |
| Venezuela | Ewel & Madriz 1968 | digitalizar |
| México | mapas de Holdridge regionais/estaduais; INEGI (Uso de suelo y vegetación, vegetação primária/potencial) como alternativa | levantar |
| Panamá, Guatemala, Honduras, Nicarágua, Bolívia, Paraguai… | Tosi / Holdridge e órgãos nacionais | levantar |

> **Ação:** fazer um inventário (país, ano, escala, variante do sistema, formato, licença) na semana 1. Mesmo com 4–6 mapas digitais já dá uma seção forte.
> As comparações usam a **mesma legenda harmonizada** (região × faixa × umidade). As métricas são quantidade/alocação (Pontius), kappa por eixo e Mapcurves.
> Diferença de período (mapa nacional de ~1960–80 × clima de 1991–2020): comparar **também com o nosso mapa de 1961–90**. Assim se separa o erro do mapa antigo da mudança climática.

### 2.4 Validação ecológica e funcional
- **MapBiomas** (coleções nacionais e pan-amazônica: Brasil, Argentina, Chile, Peru, Colômbia, Bolívia, Paraguai, Venezuela, Equador, Uruguai…): cobertura, florestas naturais, savanas e campos naturais. **Não cobre o México nem a América Central:** lá usar INEGI (Série VII, MX), ESA WorldCover / Copernicus e Hansen GFC.
- **MODIS NPP** (`MODIS/061/MOD17A3HGF`), **GEDI** (altura do dossel; cobre até ~51,6° S), **ESA CCI Biomass**.
- **RESOLVE Ecoregions 2017** (padrão da série) e mapa de vegetação natural potencial (por exemplo, Hengl et al. 2018).
- Opcional: parcelas florestais (ForestPlots/RAINFOR, sPlot) para biomassa e riqueza por zona.

### 2.5 Apoio
- DEM: **Copernicus GLO-30/90** ou o DEM do CHELSA (para T0bio e para as faixas altitudinais).
- Limites: **GADM 4.1** (níveis 0 e 1), com as correções que a série já faz.

---

## 3. Métodos

### 3.0 Holdridge completo na `agrometeorologiapy`
> Implementação feita **em outro projeto**. Esta seção é a especificação/contrato que este projeto consome; os testes abaixo funcionam como aceitação.

**Hierarquia (Holdridge 1967)**
- **Região latitudinal** pela T0bio (nível do mar): polar < 1,5 < subpolar < 3 < boreal < 6 < temperado frio < 12 < temperado quente | subtropical < 24 < tropical. A faixa 12–24 é dividida pela **linha de geada / temperatura crítica**.
- **Faixa altitudinal** pela Tbio real, comparada à região: basal, premontano/montano baixo, montano, subalpino, alpino, nival.
- **Província de umidade** pela razão ETP: superárido … superúmido.
- **Formação** pelo hexágono.

**Parâmetros**
- `T`, `P` mensais e `elev`.
- `lapse_rate=6.0` °C/km, aplicado nas temperaturas mensais **antes** do recorte [0, 30].
- `latitude_correction` (como hoje).
- `frost` (máscara, dias de geada por ano ou `None` → aproximação pela temperatura crítica).
- `fuzzy` (Tabela 1 de Lugo: 1,68 / 3,36 / 6,72 / 13,44 / 26,89 °C).
- `hex_method="bands"|"nearest_centroid"|"transitional"`.
- `PET` opcional.

**Saídas**
- Código hierárquico + `id38`.
- Nomes em en/pt/es (tabela revisada; a nomenclatura das faixas depende da região).
- Tbio, T0bio, razão ETP e **distância/pertinência ao hexágono** (mapa de ecótonos e "tempo até o limite").

**Testes**
- Exemplo de Lugo (P = 500, Tbio = 5,95, T0bio = 6,05): sem fuzzy dá "cool temperate subalpine moist forest"; com fuzzy, "boreal moist forest".
- Pontos de Holdridge (1967) e de Holdridge et al. (1971).
- Contagem de zonas da Argentina comparável a Derguy et al. (2019: 83 zonas).
- `id38` idêntico ao atual em CL/AR/PY/BR.
- Paridade com `gee/holdridge.js`.

### 3.1 Mapa 1991–2020
- CHELSA V2.1 a 1 km, classificação completa em blocos (`classif.py`).
- Áreas em projeção igual-área, sem filtro. Mapas com moda 3×3.
- Saídas agregadas por eixo:
  - **% por região latitudinal**, mostrando onde fica a fronteira tropical/subtropical;
  - **% por faixa altitudinal**, por país e na cordilheira;
  - **% por província de umidade**.
- Ensemble (TerraClimate, ERA5-Land, WorldClim, CHIRPS+CHELSA-T) para consenso e entropia.

### 3.2 Linha de geada
- Dias de Tmin < 0 °C/ano do CHELSA-W5E5 (1 km), confrontados com ERA5-Land e GHCN-D. Limiar de 0,5 dia/ano (Lugo) e sensibilidade com 0,1 e 1 dia/ano.
- Trecho crítico: Chaco, Pampa, Sul do Brasil, vales andinos.
- Comparar com a aproximação pela temperatura crítica (~18 °C de T0bio) para medir o efeito na área subtropical × temperada quente.

### 3.3 Validação
| Camada | O que testa | Métricas |
|---|---|---|
| V1 Entradas | T e P × GHCN-D/GSOD e redes nacionais | ME, MAE, RMSE, r, d de Willmott, c (padrão da série) |
| V2 Biotemperatura | Tbio mensal × Tbio diária de estações (Fig. 2 de Lugo) | regressão; viés por faixa |
| V3 Implementação | GEE × Python (10 mil pontos) | 100% |
| V4 Entre produtos | CHELSA × TerraClimate × ERA5-Land × WorldClim (× CHIRPS para P) | quantidade/alocação (Pontius & Millones 2011), kappa, entropia do ensemble; por eixo (região/faixa/umidade) |
| **V5 Mapas nacionais** | nosso mapa × os de Peru, Colômbia, Costa Rica, Argentina, Equador, Venezuela… | concordância por eixo, Mapcurves, kappa por formação; comparação com o nosso mapa de 1961–90 e com o de 1991–2020 |
| V6 Funcional | NPP, altura GEDI, biomassa CCI e fração de floresta natural (MapBiomas) por zona | Kruskal–Wallis + Dunn (Holm), ε², PERMANOVA; floresta aleatória (quanto a zona explica) |
| V7 Ecorregiões | RESOLVE 2017 | V de Cramér, Mapcurves (padrão da série) |
| V8 Sensibilidade | T ± 0,5 °C, P ± 10%, gradiente térmico 5,5–6,5 °C/km, critério de geada, `hex_method`, ETP Holdridge × PM | % de área que troca de classe, por eixo |
| V9 Monte Carlo | erros de T e P com estrutura espacial (resíduos de V1) | probabilidade de classe por pixel; IC 95% das áreas |
| V10 Estabilidade | ano a ano × normal | % de anos na classe |

**Estatística espacial:** amostragem estratificada com afinamento espacial e bootstrap em blocos espaciais para todos os IC.

### 3.4 Mudanças e tendências
**A. Normais fixas:** 1961–90 × 1991–2020, com CHELSA ajustado pelo método delta das anomalias do CRU/TerraClimate/ERA5-Land para 1961–90.
- Matriz de transição (Sankey) e **análise de intensidade** (Aldwaik & Pontius 2012).
- Persistência, ganho, perda e troca (*swap*) por zona e por eixo.

**B. Tendências pixel a pixel** (1981–2024; 1951–2024 suplementar) de Tbio, log₂P e log₂(razão ETP).
- Mann-Kendall com correção de Hamed & Rao e inclinação de Sen.
- FDR com α = 0,10 (Benjamini-Hochberg; Wilks 2016).
- Pettitt nas séries agregadas.

**C. Espaço de Holdridge:** vetores (Δlog₂Tbio, Δlog₂P) sobre o triângulo, rosa de direções e **tempo até o limite**.

**D. Velocidade e subida altitudinal.**
- Velocidade climática (Loarie et al. 2009) em km/década.
- **Elevação mediana de cada faixa altitudinal** por banda de 1° de latitude ao longo dos Andes e da América Central, com a mudança em m/década e IC por bootstrap (H3).
- Centros médios das zonas de terras baixas.

**E. Atribuição T × P:** contrafactuais (só T muda; só P muda); decomposição térmica, hídrica e interação (H2).

**F. Normais móveis de 30 anos (ano a ano).**
- Janelas terminando em 1930…2024. **Método delta:** normal CHELSA 1991–2020 + anomalia da janela (CRU antes de 1958; TerraClimate/ERA5-Land depois), para manter a resolução de 1 km.
- Máscara de **baixo apoio** quando o campo `stn` do CRU indica poucas estações (Amazônia ocidental e Andes no início do século).
- Produtos:
  - área por zona × ano final, com faixa de incerteza;
  - **ano da primeira troca** de zona por pixel;
  - **tempo de emergência** em relação ao envelope de 1931–1960/1961–90;
  - aceleração antes × depois de ~1980.
- **Inferência:** a série móvel é descritiva (janelas consecutivas compartilham 29 anos). Os testes rodam nas séries anuais, em janelas não sobrepostas ou com bootstrap em blocos de 30 anos.
- No app GEE: slider do ano final e animação.

**G. Sinal × ruído (H5):** a mudança é robusta quando aparece em pelo menos 3 de 4 produtos e é maior que a incerteza do Monte Carlo. Reportar a área robusta × a área bruta, por bioma e região.

**Opcional:** climas sem análogo (Williams et al. 2007); exposição das áreas protegidas (WDPA) e dos territórios indígenas por zona.

---

## 4. Estrutura do repositório

```
holdridge_latam/
├── plan.md · plan_usa.md
├── refs/
├── processamento/
│   ├── config.py · classif.py
│   ├── p00_externos.py         # GADM, GHCN-D/GSOD, RESOLVE, MapBiomas, MODIS/GEDI/CCI (via GEE), mapas nacionais
│   ├── p01_baixar_clima.py     # CHELSA (mensal + W5E5 Tmin diária), CRU, TerraClimate/ERA5-Land/CHIRPS (GEE)
│   ├── p02_normais.py          # 1961–90, 1991–2020, normais móveis (método delta)
│   ├── p03_limites.py          # países + nível 1, rasterização, máscara (sem ilhas oceânicas)
│   ├── p04_classificar.py      # Holdridge completo + id38 + pertinência
│   ├── p04b_geada.py           # linha de geada
│   ├── p05_estabilidade.py
│   ├── p06_unidades.py         # países/estados: composição, médias, CSV
│   ├── p07_camadas.py
│   ├── p08_validacao.py        # V1–V10 (V5 = mapas nacionais)
│   ├── p09_tendencias.py       # 3.4 A–G
│   ├── p10_artigo.py
│   └── executar_tudo.py
├── mapas_nacionais/            # inventário + rasters harmonizados (legenda comum)
├── gee/                        # holdridge.js (paridade), app.js, export_*.js
├── dados/ · atlas/ · artigo/
├── index.html · mapa.html      # ES · PT · EN
└── CITATION.cff · .zenodo.json · LICENSE · README.md
```

Processamento: cerca de 20–25 milhões de pixels de terra a 1 km, viável em blocos de 400 mil (como no Chile). As tendências anuais podem rodar no GEE ou a ~5 km.

---

## 5. App no Google Earth Engine

**Camadas**
- Zonas 1991–2020 (completa e `id38`), zonas 1961–90, mudança/transição.
- Eixos separados: região, faixa e umidade.
- Tendências (só pixels com FDR), subida das faixas, consenso do ensemble, ecótonos.
- **Mapas nacionais históricos** (quando a licença permitir) para comparar com cortina.

**Interação**
- `ui.SplitPanel` entre 1961–90 e 1991–2020.
- Slider de normal móvel (1930–2024).
- Clique em um ponto mostra a zona, os eixos e Tbio/P/razão, o ponto no triângulo de Holdridge com a trajetória das décadas e a série anual com a reta de Sen.
- Filtros por país e por estado/departamento/província. Idiomas ES/PT/EN. CSV do ponto.

**Engenharia**
- CHELSA não está no catálogo oficial do GEE: subir as normais como asset ou usar o community catalog (conferir).
- Classes e tendências pré-computadas. A série do ponto vem do TerraClimate/ERA5-Land on-the-fly.

---

## 6. Página GitHub
- Padrão ClimaTec: `index.html` (Mapas + Atlas), `mapa.html?sistema=holdridge&eixo=zona|regiao|faixa|umidade&periodo=…&unidade=<GID_1>&ponto=lat,lon`.
- Por país e por unidade de 1º nível: composição, mudança desde 1961–90, subida das faixas (países andinos), estabilidade, climograma e CSV.
- Links cruzados com climate_chile, climate_argentina, climate_paraguay, climas_brasil e o app GEE.
- `CITATION.cff`, release no Zenodo (DOI do código e dos dados), "How to cite". Os GeoTIFFs vão para a Release/Zenodo.

---

## 7. Roteiro do artigo

**Título provisório:** *Holdridge life zones of continental Latin America: a harmonized 1-km map of the full classification, validation against national life-zone maps, and observed shifts since 1951*

1. **Introdução**: origem do sistema na América tropical; mapas nacionais heterogêneos; critérios de Lugo et al. (1999); mudança climática e lacuna (Elsen 2021, Navarro 2024); H1–H5.
2. **Dados e métodos**: biblioteca completa (3.0), dados, validação, mudanças (fluxograma).
3. **Resultados**
   - 3.1 Mapa e eixos.
   - 3.2 Validação (destaque para os mapas nacionais).
   - 3.3 Mudanças: transições, tendências, subida andina, atribuição, normais móveis.
   - 3.4 Robustez.
4. **Discussão**: mapas nacionais (o que mudou: dado ou clima?); Andes e páramo/puna; Amazônia, Cerrado e Nordeste; Chaco, Corredor Seco e norte do México; limitações (sazonalidade, ETP de Holdridge, precipitação nas montanhas e na Amazônia).
5. **Conclusões** e disponibilidade.

**Figuras (8 + suplementares)**
1. Mapa 1991–2020 + triângulo.
2. Os três eixos (região, faixa, umidade).
3. Validação: estações e Tbio diária × mensal.
4. **Mapas nacionais × este estudo** (painéis por país + concordância por eixo).
5. Validação funcional (NPP, GEDI e biomassa por zona).
6. Transições 1961–90 → 1991–2020 + Sankey.
7. Tendências (FDR) e **subida das faixas ao longo dos Andes** (elevação × latitude).
8. Normais móveis: área por zona × ano + mapa do ano da primeira troca.

---

## 8. Cronograma (indicativo, 20 semanas)
| Semanas | Etapa |
|---|---|
| 1–3 | Integrar a biblioteca Holdridge completa (desenvolvida em outro projeto) + testes de aceitação; **inventário dos mapas nacionais** |
| 3–5 | p00–p03: dados, limites, máscara; decisões D1–D8 |
| 6–7 | p04/p04b: mapa 1991–2020, linha de geada, ensemble |
| 8–9 | p02/p05/p06: normais 1961–90, normais móveis, estabilidade, unidades |
| 10–12 | p08: validação V1–V10 (harmonizar os mapas nacionais) |
| 13–14 | p09: tendências e mudanças |
| 15–16 | GEE app + página |
| 17–19 | p10 + redação |
| 20 | revisão, Zenodo, submissão |

---

## 9. Riscos
| Risco | Mitigação |
|---|---|
| O CHELSA tem viés de P (no Chile, +36% no Norte e no Centro) e incerteza alta na Amazônia e nos Andes | Ensemble + CHIRPS + produtos nacionais; reportar a área robusta (G); sensibilidade P ± 10%. |
| Mapas nacionais indisponíveis em formato digital ou com variantes do sistema | Inventário na semana 1; harmonizar por eixo; digitalizar 1–2 mapas-chave se necessário. |
| Poucas estações antes de 1980 (Amazônia ocidental) | Tendência principal em 1981–2024; máscara pelo campo `stn` do CRU. |
| Linha de geada mal definida nos trópicos de altitude | Sensibilidade do critério; usar a faixa altitudinal (não a região) para as montanhas tropicais, como prevê Holdridge. |
| Domínio grande demais | Mesmo processamento em blocos da série; GEE para as séries anuais. |
| Kappa criticado | Kappa só para comparar com a literatura; métricas principais: Pontius + Mapcurves. |

---

## 10. Referências-chave (conferir todas antes de citar)

**Sistema e método:** Holdridge (1947) *Science* 105:367–368 · Holdridge (1967) *Life zone ecology* · Holdridge et al. (1971) *Forest environments in tropical life zones* · Lugo et al. (1999) *J. Biogeogr.* 26:1025–1038 · Jungkunst et al. (2021) *J. Plant Nutr. Soil Sci.* 184:5–11 · Leemans (1990) IIASA.

**Mapas nacionais (inventariar):** Tosi (1960) *Zonas de vida natural en el Perú* · Espinal & Montenegro (1963) Colômbia, IGAC · Ewel & Madriz (1968) Venezuela · ONERN (1976) Peru · Cañadas (1983) Equador · Bolaños & Watson (1993) Costa Rica · [Derguy et al. (2019) Argentina, IITF-GTR-51](https://consensus.app/papers/details/w:21eec991-341b-47cc-bf4e-62c58653563a/).

**Mudanças em zonas de vida:**
- [Elsen et al. 2021, GCB](https://consensus.app/papers/details/w:2b8cf979-d214-4f15-a76f-73b10a8832db/)
- [Navarro et al. 2024, npj Clim. Atmos. Sci.](https://consensus.app/papers/details/w:adc19250-b5aa-4cc4-b6f9-3da2f9bfa024/)
- [Derguy et al. 2021, Austral Ecol.](https://consensus.app/papers/details/w:553a460e-de96-4306-ab7b-c990c4377b0a/)
- [Lima et al. 2022, Theor. Appl. Climatol. (Brasil)](https://consensus.app/papers/details/w:10b6ecf7-1603-4b25-954b-93f337e08b39/)
- [Birkel et al. 2021 (Costa Rica)](https://consensus.app/papers/details/w:42f23fb7-1c49-433d-a9fe-78f48df93049/)
- [Khatun et al. 2013, iForest (América Central)](https://consensus.app/papers/details/w:7625357d-dce1-4322-9d30-052c180f2d25/)
- [Diaz et al. 2023 (Andes, Peru)](https://consensus.app/papers/details/w:077febdd-c7a7-41fb-bb2d-297f17f52279/)
- [Szelepcsényi et al. 2014](https://consensus.app/papers/details/w:17e6fdd9-5140-4590-9d33-7e7b62131b8c/)
- [Audebert et al. 2024, Nat. Sustain.](https://consensus.app/papers/details/w:1676b9a9-1754-4e2f-859c-2caba0d45282/)
- [Emanuel et al. 1985](https://consensus.app/papers/details/w:dd6e7e84-ae36-4720-bfd9-8596eab25ffc/)

**Dados:** Karger et al. (2017) *Sci. Data* 4:170122 (CHELSA) · Abatzoglou et al. (2018) *Sci. Data* 5:170191 · Harris et al. (2020) *Sci. Data* 7:109 (CRU TS 4) · Funk et al. (2015) *Sci. Data* 2:150066 (CHIRPS) · Muñoz-Sabater et al. (2021) *ESSD* 13:4349–4383 (ERA5-Land) · Fick & Hijmans (2017) *Int. J. Climatol.* 37:4302–4315 · Menne et al. (2012) GHCN-D · Dinerstein et al. (2017) *BioScience* 67:534–545 · Souza et al. (2020) *Remote Sens.* 12:2735 (MapBiomas) · Gorelick et al. (2017) *RSE* 202:18–27.

**Estatística:** Monserud & Leemans (1992) · Pontius & Millones (2011) · Aldwaik & Pontius (2012) · Hargrove et al. (2006) Mapcurves · Hamed & Rao (1998) · Sen (1968) · Benjamini & Hochberg (1995) · Wilks (2016) · Pettitt (1979) · Loarie et al. (2009) · Williams et al. (2007).

---

## 11. Próximos passos
1. D1 (inclui o México) e D8 (`holdridge_latam`) decididos.
2. Biblioteca Holdridge completa: em desenvolvimento em outro projeto. Aqui, só os testes de aceitação de 3.0 e a paridade com o GEE.
3. Fazer o inventário dos mapas nacionais de zonas de vida (planilha: país, ano, escala, variante, formato, licença, link).
4. Prova de conceito: Costa Rica (o "berço" do sistema, com mapa oficial de Bolaños & Watson). Classificar com CHELSA e comparar com o mapa oficial antes de escalar para o continente.
