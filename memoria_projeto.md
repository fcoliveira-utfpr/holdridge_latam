# Memória do projeto — Zonas de vida de Holdridge da América Latina continental (`holdridge_latam`)

Diário de decisões, etapas e resultados. O plano completo está em `plan.md`.
**Para retomar:** leia "Estado atual" e "Próxima ação"; depois rode `./retomar.sh` para ver logs e processos.

## Estado atual
- **17/12/2026:** artigo com Q1–Q3 revisado pelo painel ARS (rodada 2, `artigo/review_round2/`: revisão maior só na Q3) e corrigido; depois revisão de estilo (artigos-pesquisa). LaTeX 21 + 12 páginas. Itens antigos abaixo são histórico.
- **Fase:** semana 1: prova de conceito na Costa Rica (CRI); classificação ok, falta a comparação com o mapa oficial.
- **Feito (Release `dados-v0.1`):** normais CHELSA 1991–2020 tas/pr/pet; `limites_cri.tif`; `dem_cri.tif`;
  `holdridge_cri_1991_2020.tif` + `holdridge_vars_cri_1991_2020.tif` com agrometeorologiapy **1.4.0**
  (`metodo_hexagono="faixas"`, BT térmica; 272 testes da biblioteca passando).
  CRI: 100% região tropical; faixas basal 58,6% · premontana 32,0% · montana baixa 6,7% · montana 2,6% · subalpina 0,1%;
  11 zonas completas, nomes únicos. Maiores: úmida tropical 37,6%, muito úmida premontana 24,7%, muito úmida tropical 19,9%.
- **Pendências externas:** `refs/us.pdf` (Lugo et al. 1999) ainda não está em `refs/`.

## Próxima ação
00. **(18/12) Mapas no padrão de `mudanca_climatica_br`:** novo `figuras/mapstyle.py` (policônica GRS80/SIRGAS, meridiano central 76°W; graticulado 10° curvo com rótulos em graus; seta norte + escala 0–500–1000 km). Aplicado em `f04_manuscript.py` (fig1, fig2_axes, fig3c, fig4a, fig5c, fig6, figS_mc_limits, figS_fao_ipcc_maps); estatísticas por área seguem calculadas na grade geográfica. Legendas das figuras no texto podem citar a projeção. Nada commitado.
00. **(19/12) figS_mc_limits refeita:** limites de classe do próprio mapa de zonas (umidade preto, térmico roxo) sobre a probabilidade e as zonas + curva probabilidade × distância ao limite. Distância em km ao limite real explica bem mais que |log₂R − round|: ρ 0,54 (antes 0,28); p<0,5 em 46% da área a ≤4 km de um limite vs 7% a >20 km. Legendas atualizadas em `supporting_information.md` e `manuscript_v2.md`; LaTeX (`artigo/latex/`) ainda não regenerado.
00. **(17/12 noite) Figuras e texto:** estilo de manuscrito em `f04_manuscript.py` (texto preto, +1,5 pt, painéis "(a) Título", notas explicativas só nas legendas); Fig. 2 nova `fig2_holdridge` (diagrama com % da área por hexágono + fluxograma), figuras renumeradas 2→3 … 9→10 (eixos = `fig2_axes`, versão 2×2 do artigo); parágrafos com rótulo em negrito viraram texto corrido (§3.2, SI S1/S4). `response_round2.md` ainda cita a numeração antiga (Figura 9 = agora 10). Nada commitado.
00. **(18/12) Assets GEE:** ingestões reenviadas concluídas (chelsa_normals, vars, dem, mc_probability, velocity). Exportações `boundaries` e `chelsa_pet_1991_2020` canceladas; `app.js` agora usa `holdridge_latam_{1991_2020,1961_1990}` (bandas b1…b5 renomeadas; pirâmide MEAN, cores podem misturar em zoom baixo) e soma `pet_m01…12`. `adm1` subido à mão como `adm1_latam` (app ajustado); exportações `zones_*` (MODE) seguem na fila do mapbiomas-brazil — quando saírem, voltar o app para `zones_*`. Depois: colar `app_bundle.js` no Code Editor e testar.
00. **(17/12) App GEE: camadas novas no código** (FAO nível I e mudança; zona climática IPCC 1961–90/1991–2020 e mudança, ao vivo; FAO e IPCC no painel do ponto). Falta o usuário subir o asset `chelsa_pet_1991_2020` (`gee/upload_assets.py upload chelsa_pet_1991_2020`) e copiar `app.js` + `legend.js` no Code Editor.
000. **(17/12)** Pendências do autor: coautores/afiliações, DOI da biblioteca, DOI Zenodo, URL do app, recorte LATAM de Elsen et al. (2022) ou apagar a frase; confirmar declaração de IA. Opcional: exemplo numérico de fatores Tier 1 (tabelas do IPCC Vol. 4 Cap. 2 e 4) para o item R5; nível I FAO nos pontos ponderados (S2). Depois, re-revisão ARS (re-review) se desejado.
00. **LaTeX (12/12, noite):** `artigo/latex/` no modelo Elsevier CAS (cas-sc) que o usuário baixou: `main.tex`,
   `supplementary.tex`, `response.tex` (PDFs compilam: 18, 11 e 5 páginas). Fonte do texto continua nos `.md`;
   regenerar com `tools/refs2bib.py` + `tools/md2tex.py` (pandoc em venv temporária) + latexmk (ver `artigo/latex/README.md`).
   **Atenção:** o manuscrito dizia GEB (Wiley), mas o modelo é Elsevier — confirmar a revista-alvo. Ordem de citação das
   figuras no texto é 1,2,3,4,8,7,6,5 (renumerar?). Faltam autores/ORCID/afiliações e os [INSERIR].
0. **Feito (fila da noite 10→11/12, terminou 01:28): mapa 1961–90, mudança, V5 × 1961–90 e V8 LATAM.** Só
   `_hex-centroid` falhou (com `metodo_hexagono="centroide"` a biblioteca não devolve `biotemperatura_termica`/`_efetiva`
   → `classif.holdridge` agora deixa NaN nas chaves ausentes); relançado e concluído 11/12 13:24 (`processamento/chain_hexcentroid.sh`); figuras r04–r06 refeitas.
   - **Método 1961–90 (delta):** anomalias TerraClimate 1961–90 − 1991–2020 a 0,1° (`gee_delta_reference.py`; Release
     `delta_latam_{tas,tasmin,pr}_1961_1990.tif`; ΔT −0,23 a −0,46 °C; P por razão (P+10)/(P+10) em [0,25; 4]) somadas
     (bilinear) à normal CHELSA; geada 1961–90 com o campo de viés e sd de 1991–2020. Release `holdridge_latam_1961_1990.tif`.
   - **Mudança 1961–90 → 1991–2020 (p05):** 11,8% da LATAM muda de zona; mais quente 4,6% · mais frio 0,1% · mais seco
     5,5% · mais úmido 2,8% (eixos se sobrepõem); região muda 2,4%, faixa 4,5%. Por país: ECU 18,9 (sobretudo mais úmido),
     MEX 18,7, GTM 14,4, PER 13,7, CHL 13,2, BRA 12,6 … URY 0,1. Maiores transições: seca → úmida tropical (250 mil km²,
     mais úmido), úmida premontana → seca tropical (215 mil km², mais quente), seca → muito seca tropical (156 mil km²).
   - **V5 × 1961–90:** o mapa 1961–90 concorda melhor com os mapas nacionais (que são antigos): BRA térmico 77→81 e zona
     76→80; CRI térmico 85→89, zona 82→85; GTM zona 63→66; COL ≈; ARG ≈. Coerente com "nosso mapa é mais quente".
   - **V8 (% da LATAM que muda de zona × principal):** PET Penman-Monteith 19,1 · linha crítica 18,0 · P −10% 15,2 ·
     P +10% 13,6 · região pela BT térmica 10,2 (MEX 46, PRY 66) · T −0,5 °C 7,9 · T +0,5 °C 6,6 · limiar geada 0,1 d 2,8 ·
     BT horária 2,2 · limiar 1 d 1,6 · campo Tmin 1,0. **Hexágono por centroide (rodado 11/12 13:24): 46,5%** (BOL 92,
     PER 72, COL 69) — muda o próprio desenho dos hexágonos (BT ao nível do mar, região/faixa podem contradizer a zona);
     V5: BRA melhora muito (térmico 77→93, umidade 85→95, zona 76→84), COL piora (zona 80→47), CRI/GTM ≈. Investigar se
     os mapas nacionais do BRA seguiram o método clássico do centroide. **A umidade (P, ETP) pesa mais que T±0,5.** V5: P±10% move a
     umidade de COL/CRI/BRA ±5–20 pontos; região pela BT térmica e linha crítica melhoram ARG (região 60→67/74).
   - **Figuras:** `figuras/f02_results.py` → `figuras/results/r01…r06*.png` (mapas dos dois períodos, mudança por tipo e
     país, transições, mapas e barras de sensibilidade, V5 por variante).
0m. **Feito (12/12): rascunho do artigo, checagem de citações e revisão simulada (ARS).** `artigo/manuscript.md`
   (~5.800 palavras, GEB confirmada como revista-alvo em 12/12), `artigo/citation_audit.md` (14 pendências),
   `artigo/review_phase0_cards.md` (cartões aprovados) e `artigo/review_round1/` (5 relatórios, `synthesis.md` =
   pacote de decisão, `carta_ao_autor.md` em PT). **Decisão: revisão maior** (bloqueios reparáveis em metodologia,
   domínio e coerência; nenhum fatal). Crítico validado (DA C1): a conclusão principal atribui à umidade o excesso sobre a
   variabilidade do início do século, que só vale para a parte térmica. Principais reanálises pedidas: ponderar a amostra
   de 10 mil pontos pelo estrato (Fig. 7 marca ~17–18% na janela 2020 contra 11,8% do mapa); normais móveis com um só
   produto (emenda CRU→TerraClimate em 1957); TerraClimate não é independente do CRU no teste de 3 produtos; Monte Carlo
   com perturbação de ln P que preserve a média (áreas fora do IC); subida das faixas quase circular; V5 só por área, sem
   mapa nulo nem Andes; justificar regra de geada; benchmark funcional (Köppen 1 km); camadas de incerteza e ressalva das
   savanas. 16 itens obrigatórios + 17 sugeridos (mapa na carta). Ferramentas ARS rodaram num venv em scratchpad
   (`jsonschema`).
0l. **Em andamento: revisar o artigo (rodada 1)** seguindo `artigo/review_round1/carta_ao_autor.md`; depois re-revisão ARS.
   Reanálises de 12/12 rodadas e anotadas em `artigo/review_round1/reanalysis_numbers.md` (pesos de desenho, p09b/f/h/i,
   p09c limites, v05b nulo, v06b benchmark, v07b savanas, v09 lnP com média preservada + mapa, tendências ERA5-Land e
   Pettitt sem tendência). p09g (um só produto) concluído: a emenda inflava a mudança antiga em ~4 pontos (CRU só: 8,1% em 1930);
   **Texto revisado (12/12 tarde): `artigo/manuscript_v2.md`** + `artigo/review_round1/response_round1.md` (tabela item a item).
   Decisões do usuário (12/12): conclusão em torno do sinal térmico (ressecamento = sugestivo, da ordem do ruído entre produtos);
   item 10 recusado só na parte espacial (sem mapa nacional digital); texto agora, figuras depois; reescrita direta (sem patch ARS).
   **Feito (12/12 noite):** figuras 1, 3–8 e S1 em `figuras/manuscript/` (`figuras/f04_manuscript.py`); listras do MC
   NÃO são do gerador (seguem limites de umidade/região; Fig. S1, resposta 'disagree'); camada de pontos
   `uncertainty_points_latam.csv` (p10); IC da atribuição 40–58% / 35–51%.
   **Feito (12/12, fim da noite):** referências todas confirmadas (Crossref/DOI/fonte): Romero & Martin 2026
   (Clim. Change 179:206, 2 autores → "Romero & Martin"), Tres 2020 (Floresta 50(3)), Farfán-Ríos 2025 (PNAS 122(34)),
   GPCC DOI …V2022_050, coautores Beck/Elsen/de Lima/Birkel; + González M. 1965, Alpízar Vaglio 2014 (tese TEC,
   handle 2238/3930), Melgar 2003 (FAO FGR/53S, fao.org/4/j0605s). Corrigidos: título de Khatun 2013, volume de
   de Lima (149), anos Birkel/Derguy → 2022. Checagem: 0 órfãs, todos os DOIs resolvem. Corpo cortado 6.517 → 5.341
   palavras (GEB ~5.000; resumo 315 → 288), detalhes para o SI. **`artigo/supporting_information.md`**: Apêndices S1–S4,
   Tabela S1 (crosswalk, 120 unidades), Tabela S2 (12 variantes), Fig. S1, referências do SI.
   **Próximo:** recorte LATAM de Elsen et al. (item 4): o Dryad recusa download automático → o usuário baixa no
   navegador `life_zones_historical.tif` e `life_zones_contemporary.tif` (doi:10.5061/dryad.41ns1rnff), calculo a
   fração da máscara LATAM que muda e preencho §3.3 [PENDENTE]; apagar os .tif depois. Depois re-revisão ARS.
   Em paralelo, com OK do usuário: subir os assets do GEE (`gee/upload_assets.py`,
   **pedir OK ao usuário**: cria bucket GCS e ingere no GEE dele), testar `gee/test_parity.js` no Code Editor, publicar
   o app e pôr a URL em `assets/comum.js` (`APP_GEE`). GitHub Pages ATIVO (14/12): https://fcoliveira-utfpr.github.io/holdridge_latam/ (main, raiz; cada push na main republica).
0k. **Feito (12/12): atlas e site (plan §6).** `processamento/p06_units.py` (país + 370 unidades: composição dos dois
   períodos, mudança por tipo, médias BT/P/ETP/razão, elevação, climograma CHELSA, tendências, MC, velocidade →
   `dados/atlas_unidades.csv`, `atlas_paises.csv`, `composicao_unidades.json`, `mensal_unidades.json`,
   `paises_latam.geojson`, `adm1_latam_web.geojson`; LATAM confere com p05: 11,83% muda; velocidade = mediana ponderada
   das medianas por unidade, 6,2 km/déc, aproximação). `processamento/p07_layers.py` (PNGs Web Mercator a ~3 km em
   `dados/camadas/` + `camadas.json`; PNGs `codigo_*` com o código em RGB para o clique, pois zonas com mesma T e
   província têm a mesma cor). `figuras/f03_atlas.py` → `atlas/{es,pt,en}/fig_*.png` (8 figuras) + `atlas/atlas.json`.
   `index.html` (números, cartões, atlas) e `mapa.html` (Leaflet; camada, país, unidade, ponto, composição, climograma,
   CSV; URL `?camada=&pais=&unidade=&ponto=lat,lon&lang=`); `assets/i18n.js`, `assets/comum.js`. Legenda única
   `gee/make_legend.py` → `gee/legend.js` + `dados/legendas.json`.
0j. **Feito (12/12): app GEE** (`gee/`: `holdridge.js` porte JS, `legend.js`, `app.js` com split panel, camadas,
   slider de normal móvel 1987–2024 calculado ao vivo, filtro país/unidade com composição, clique com séries
   TerraClimate + Sen, trajetória por década, zonas das normais móveis e CSV; `test_parity.js`; `upload_assets.py`
   ainda não rodado). Paridade JS não testada localmente (sem token no node) → rodar `test_parity.js`.
0i. **Feito (12/12): §3.4 F normais móveis** (`p09f_moving_normals.py`; figura `r12_moving_normals_emergence.png`).
   Pontos do V3; janelas de 30 anos terminando em 1930…2024; anomalias mensais por produto vs a própria normal
   1991–2020: CRU TS 4.08 (1901–1957, 0,5° bilinear) emendado com TerraClimate (1958–2024, no ponto); geada interpolada
   em ΔT entre os mapas de geada 1991–2020 e 1961–90. Checagem: janela 1961–90 = mapa 1961–90 em **99,3%** dos pontos.
   Área (ponderada) em outra zona que 1961–90: ~14,5% nas janelas até 1960 (**quase toda hídrica**: mais seco 6 / mais
   úmido 5; térmica ≤ 1,5%) → cai até 0 em 1990 → **20,6% em 2024** (mais quente 10,4%, mais seco 9,3%, mais úmido 3,6%).
   Inclinação da área mudada: −1,2%/década até 1980, **+4,2%/década depois**. Hoje a mudança supera o envelope da
   variabilidade do início do século (~15%) e é de outro tipo (térmica). Até 2024, 28% da área já trocou de zona ao
   menos uma vez após 1990 (mediana do 1º ano 2009); **emergência** (fora do envelope de zonas das janelas 1960–1990 em
   definitivo) em 12,9% (mediana 2018; MEX 26%, CRI 27%, CHL 23%, PER 18%; PRY 0%). Baixo apoio do CRU (stn < 1) em 1930:
   8,5% da área (ECU/CRI 100%, PER 39%, COL 25%) — ler o início do século com cautela nesses países. Pontos super-
   representam bordas (ver 0e). Release `p09f_anomalies_points.npz`, `p09f_windows_{latam,points}.csv`,
   `p09f_emergence_latam.csv`.
0h. **Feito (12/12): §3.4 C espaço de Holdridge e tempo até o limite** (`p09e_holdridge_space.py`; figura `r11_…`).
   Pontos do V3; vetor 1961–90 → 1991–2020 em (Δlog₂P, Δlog₂BTt): **~97% da área no semicírculo "mais quente"**; basal
   tende a quente + úmido, faixas de montanha a quente + seco. Tempo até o limite (tendência 1981–2024 de BTt e log₂P em
   p09 continuada, geada fixa, reclassificação ano a ano até 150 anos): 10,6% da área em ≤ 10 anos, 22,5% em ≤ 30,
   33% em ≤ 50, 51% em ≤ 100 (mediana ~98 anos); ARG mais rápido (52% em 50 anos, mediana 47), BRA/COL lentos (< 40% em
   100). **O eixo que cruza primeiro é a umidade em 74%** (o aquecimento eleva a ETP → razão ETP sobe), térmica 10%,
   ambos 10%. Pontos super-representam bordas → tempos curtos demais; usar como ordem de grandeza/comparação.
   Release `p09e_vectors_points.csv`, `p09e_rose_latam.csv`, `p09e_time_to_limit_latam.csv`.
0g. **Feito (11–12/12): §3.4 G sinal × ruído (H5)** (`p09d_robust.py`). 1961–90 refeito nos 10 000 pontos pelo delta de
   3 produtos (TerraClimate, ERA5-Land via GEE, CRU TS 4.08 0,5° baixado por década e apagado; ΔT médio −0,37 a −0,41 °C).
   Zona muda em 17,5 / 20,3 / 18,8% dos pontos (pesos; bordas super-representadas, ver 0e). **Da área que muda no mapa
   (TerraClimate): 97% muda em ≥ 2 produtos; 67% nos 3; 62% nos 3 e na mesma direção (térmica e umidade)** → área robusta
   ≈ 0,62 × 11,8% ≈ 7,3% da LATAM. Alta em MEX/COL/VEN/ECU (74–76%), baixa em PRY (16%: mudança hídrica, os produtos
   divergem na chuva). Exigir também P(zona 1991–2020) ≥ 0,5 no V9 deixa 15% — critério conservador demais (o ruído do
   V9 é teto e os pontos que mudam estão em bordas, onde o V9 é por definição instável): reportar como limite inferior.
   Release `p09d_{deltas,robust}_points.csv`, `p09d_robust_latam.csv`. Disco: os netCDF do CRU têm 500 MB cada → 1 por vez.
0f. **Feito (11/12): §3.4 D velocidade e subida das faixas (H3)** (`p09c_ascent.py`; figura `r10_velocity_belt_ascent.png`).
   - **Subida (1 km, faixa dos dois mapas + DEM, mediana por banda de 1° de latitude, bootstrap em blocos de 0,5° de
     longitude, 500 réplicas):** Andes — todas as faixas sobem: premontana +65 m (21,8 m/década), montana baixa +46,
     montana +36, subalpina +43, alpina +50, nival +46 m; 62–88% das bandas com IC 95% > 0 e **nenhuma** < 0. México e
     América Central: premontana +81 m, montana +108 m (36 m/década). Esperado pela física: ΔT 0,3–0,45 °C / 6 °C/km =
     50–75 m → consistente. Release `p09c_ascent{,_summary}_latam.csv`.
   - **Velocidade (Loarie 2009; tendência BTt 1981–2024 / gradiente espacial da BTt 1991–2020, 1/4 ≈ 4 km):** mediana
     5,6 km/década (Loarie global ~4); planícies 8,7, faixas de montanha 0,5–1,3; PRY 30, GUY/SUR/GUF ~10, CHL 0,5.
     Release `p09c_velocity_latam.tif`, `p09c_velocity_summary_latam.csv`.
0e. **Feito (11/12): §3.4 E atribuição T × P e §3.4 A intensidade** (`p09b_attribution.py`).
   - **E (10 000 pontos do V3):** 1961–90 refeito no ponto pelo delta (= mapa 1961–90 em 100% dos pontos, confere o p02).
     Contrafactuais: só T (+ geada de 1961–90) × só P. **Da área que mudou de zona: 50% só pela temperatura, 35% só pela
     chuva, 13% por ambas, 2% só pela combinação.** Térmico domina em CRI 89, GTM 100, VEN 73, MEX 69, COL 68, CHL 67;
     hídrico domina em PRY 81, ECU 79, BOL 66, BRA 50 (BRA 43/50 quase empate). **Cuidado:** os pontos do V6 são
     afinados (1 por célula de 10 px por zona) e sobre-representam bordas → % absoluto 17,5 × 11,8 do mapa; usar as
     **partes** (shares) sobre o valor do p05. Release `p09b_attribution_{points,latam}.csv`.
   - **A (Aldwaik & Pontius, 1 intervalo):** intensidade do intervalo 11,8%; 65 de 94 zonas ativas no ganho e 68 na perda.
     Maiores trocas (swap): floresta seca tropical 826 mil km² (perde 13%, ganha 16%), úmida tropical 426 mil, úmida
     premontana tropical perde 30% (sobe para basal com o aquecimento), muito seca tropical ganha 28%.
     Release `p09b_intensity_{category,transition}.csv`.
0d. **Feito (11/12): §3.4 B tendências 1981–2024** (`p09_trends.py`; figura `figuras/results/r09_trends_1981_2024.png`).
   TerraClimate anual via GEE, média para 0,1° (180 mil células); BTt (térmica), BT corrigida, log₂P, log₂ razão ETP.
   MK com correção Hamed–Rao + Sen + BH FDR q 0,10 (implementação vetorizada = pymannkendall, conferido); Pettitt nas
   médias por país. **BTt +0,20 °C/década, 88% da área com alta significativa** (MEX/GTM +0,3; BOL/ECU/PER poucos
   significativos). **BT corrigida cai em 23% da área** (planícies quentes: a correção de Holdridge acima de 24 °C não é
   monotônica — reforça usar BTt nas faixas/linhas; discutir). log₂P: queda significativa em 12% (ARG 33, BOL 39, PRY 40),
   alta em 3% (ECU/SUR/PER costa); razão ETP sobe (mais seco) em 12% (ARG 39, BOL 33, PRY 21). Pettitt na média do domínio:
   BTt muda após 2008 (p < 0,001); P e razão após 2011 (p 0,02–0,04). Release `p09_{annual,trends}_latam_1981_2024.tif`,
   `p09_trends_summary_latam.csv`, `p09_pettitt_latam.csv`. §3.4 completo (A–G).
0c. **Feito (11/12): V3, V9 e V10** (figuras `figuras/results/r07_v09_monte_carlo.png`, `r08_v10_stability.png`).
   - **V3 (`v03_gee_parity.py` + porte GEE `holdridge_ee.py`, base do app):** 10 000 pontos dos V6 (estratificados por
     zona), mesmas entradas (CHELSA tas/pr, DEM, geada) lidas no pixel: GEE × Python **100%** (zona, id38, região, faixa),
     Python × mapa publicado 100%, |ΔBT| < 2e-6 °C (float32 × float64). Teste sintético (300 pontos, 89 zonas) também 100%.
     Release `v03_points_inputs.csv` (reusado por V9/V10), `v03_parity_{points,summary}.csv`.
   - **V9 Monte Carlo (`v09_monte_carlo.py`):** modelo de erro dos resíduos do V1 (T: obs − grade ajustada à altitude da
     estação; P: ln obs/grade anual), variograma robusto + exponencial: T pepita 1,07 + patamar parcial 0,55 °C², alcance
     129 km (66% pepita); lnP sd 0,25, sem estrutura acima de ~25 km (tudo pepita). T e P independentes (ρ −0,02); média
     zero (viés V1 T −0,30 °C, P −7% à parte). Pontos (1000 realizações): P(mesma zona) 0,61 ponderada por área;
     região 0,95 · faixa 0,88 · térmica 0,87 · umidade 0,70. Mapa a 1/4 (~4 km, 100 realizações): média 0,64; 19% da
     área com p < 0,5. Áreas: classes grandes ±2–6% (IC 95%); T6 +26% e perúmida +47% (difusão através dos limites, a
     pepita grande empurra pixels de fronteira) — **teto**, pois o resíduo de estação inclui representatividade.
     Release `v09_error_model.csv`, `v09_points_prob.csv`, `v09_areas.csv`, `v09_map_prob_latam.tif`.
   - **V10 estabilidade (`v10_stability.py`):** cada ano 1991–2020 = normal CHELSA no ponto + anomalia TerraClimate do
     ano-mês (delta, como 1961–90; geada da normal). % dos anos na classe da normal (ponderado): zona 75 · região 98 ·
     faixa 95 · térmica 95 · umidade 79. 35% da área fica na zona em ≥ 90% dos anos; 10,6% em < 50%. Por ano 19–36% da
     área sai da zona; picos 1992, 1998, 2015 (25% mais seca), 2019–20 (seca; 2019 7,8% mais quente). Aquecimento visível:
     "mais quente" sobe de ~1% (1990s) para 4–8% (2015–20). Obs.: média de ln(razão P) ≈ −0,08 (Jensen + piso de 10 mm),
     o que inclina um pouco para "mais seco". Release `v10_{anomalies_points,stability_points,stability_zone,stability_year}.csv`.
0b. **Feito (10/12 ~22:50): V4 entre produtos** (`v04_products.py`, log `logs/v04_products_20261210_2217b.log`; Release
   `v04_products_{agreement,country}.csv`, `v04_zones_005deg.tif`). A 0,05°, mesmo relevo/geada/biblioteca, × CHELSA:
   zona completa — CHIRPS+CHELSA-T 78,7% (κ 0,75) · ERA5-Land 73,0 (0,69) · WorldClim 1.4 69,5 (0,65) · TerraClimate
   69,3 (0,64). **Eixo térmico 91–93%** (região 96–97%, faixa 90–93%); **umidade 74–79%, quase toda alocação
   (18–21 pontos) e pouca quantidade (3–6)** → a P é a maior fonte de incerteza entre produtos, sobretudo em onde fica
   cada limite. Entropia média do conjunto 0,51 bit. Efeito de escala (CHELSA 0,05° × 1 km por moda): 95,4%. Por país
   (zona): BRA 80–90%, URY ~100%, MEX 67–81%; mais baixos nos Andes (PER 53–56, ECU 43–57, BOL 52–65, CHL 42–70) e
   SLV 28–60. ERA5-Land sem correção de relevo (0,1°).
0000a. **Feito (10/12 ~22:20): V7 ecorregiões** — `processamento/v07_ecoregions.py` (log `logs/v07_ecoregions_*`): RESOLVE 2017
   rasterizada no GEE direto na grade CHELSA (computePixels; Release `resolve_ecoregions_latam.{tif,csv}`), contingência
   por área (Release `v07_ecoregions_{assoc,biome_country,zone_biome}.csv`). Zona × bioma: V de Cramér 0,57, NMI 0,39,
   Mapcurves GOF 0,27 (zonas→biomas) / 0,56 (biomas→zonas); zona × ecorregião V 0,35, NMI 0,49. Só o hexágono (id38)
   × bioma V 0,48; região × bioma 0,43; faixa 0,34. Por país (zona × bioma): CHL 0,79 · PER 0,60 · ARG 0,59 · ECU 0,58 ·
   BOL 0,57 · MEX 0,51 · COL 0,47 · BRA 0,44 · PRY 0,31 (URY/SUR quase um bioma só). Bioma dominante cobre 66% da área de
   cada zona (média ponderada); florestas tropicais úmida/muito úmida/pluvial → 88–94% floresta úmida; o bioma
   savana (Cerrado/Chaco/Llanos) parte zonas "dry/moist forest" (tropical seca 41% savana) — esperado: o fogo e o solo
   que definem as savanas não entram no Holdridge.
0000. **Feito (10/12 ~22h): V5 mapas nacionais pela literatura (D12)** — `processamento/v05_literature.py`; dados curados em
   `mapas_nacionais/areas_literatura.csv` (fonte e ressalvas por linha; inventário atualizado); Release
   `v05_literature_{shares,agreement}{,_critline,_bthourly}.csv`. Fontes com tabela: CRI Bolaños & Watson 1993 (áreas em
   Alpízar Vaglio 2014, ITCR), COL Espinal & Montenegro 1963 (tabela em González 1965), BRA Tres et al. 2020, GTM De la
   Cruz 1982 (Melgar 2003/CONAP), ARG Derguy et al. 2019 (região, faixa, umidade, 4 maiores zonas). Sem tabela acessível:
   PER, ECU, VEN, PAN, HND/NIC/SLV; BOL 2025 fora do padrão. **Harmonização:** classe térmica no local (região na basal,
   senão a faixa; "subtropical" colombiano/centro-americano = premontano) × província de umidade (razão de ETP);
   transições na primeira zona. **Concordância de quantidade Σmin (térmica / umidade / zona):** COL 97 / 82 / 80;
   GTM 96 / 73 / 63; CRI 85 / 95 / 82; BRA 77 / 85 / 76. ARG região 60, faixa 79, umidade 82 → com a linha crítica
   (`_critline`, a regra de Derguy et al.) **região 74, faixa 91**: a maior diferença na Argentina é de método (geada ×
   linha crítica), não de dados. Nosso mapa é mais quente que os antigos (CRI tropical basal 43 → 58%; BRA 55 → 78%),
   coerente com aquecimento e com o viés do V2 — separar com o mapa 1961–90 (plano §2.3, ainda não feito). Umidade:
   COL mais úmido (transição úmido→muito úmido 19,7% contada como úmido), GTM mais seco no Petén (muito úmido 46 → 21%).
   `_bthourly` quase não muda o V5.
000. **Feito (10/12 ~21:45): V6 funcional** (`processamento/v06_functional.py`, log `logs/v06_functional_20261210_2120.log`;
   Release `v06_points.csv`, `v06_functional_{points_values,kw,gradient,dunn}.csv`; figura
   `figuras/validation/v06_functional.png`). 30.552 pontos (83 zonas, 1 por célula de 10 km), 15.157 naturais (gHM < 0,1).
   **Kruskal–Wallis nos naturais, ε² por zona completa:** cobertura arbórea 0,78 · biomassa CCI 0,76 · NPP 0,69 ·
   altura 0,66 · GEDI AGBD 0,41 (o GEDI tem lacunas e muito ruído em 1 km). Só o hexágono (umidade) já dá 0,36–0,70;
   região sozinha 0,03–0,22, faixa 0,04–0,33 → a umidade explica a maior parte e a zona completa acrescenta. **Gradiente
   de umidade dentro de cada região × faixa:** Spearman ponderado ρ 0,40–0,50 nos naturais (0,52–0,69 em todos), positivo e
   significativo em 83–93% das fileiras. **Dunn-Holm entre hexágonos vizinhos (naturais):** 35–55% dos pares diferem,
   quase sempre com o mais úmido maior. NPP satura nas florestas muito úmidas e pluviais tropicais (~1,1 kg C m⁻² ano⁻¹).
   **IC 95% por bootstrap em blocos espaciais de 2° (370 blocos, 500 reps; `v06_functional.py bootstrap`, Release
   `v06_functional_bootstrap.csv`):** ε² NPP 0,69 (0,64–0,75) · GEDI 0,41 (0,36–0,51) · CCI 0,76 (0,71–0,79) · altura
   0,66 (0,56–0,74) · cobertura 0,78 (0,74–0,83); ρ ponderado 0,40–0,50, todos os IC > 0,30. Hansen 2023 está
   obsoleto no GEE (há a v1.13 de 2025).
00. **Feito (10/12 ~21h): V2 biotemperatura** (`processamento/v02g_biotemperature.py`, log
   `logs/v02g_biotemperature_20261210_1941.log`; Release `v02g_biotemperature_{stations,summary}.csv`; figura
   `figuras/validation/v02g_biotemperature.png`). 2731 estações (2320 GHCN-D, 2374 no México; só 264 na América do Sul
   e 12 acima de 3000 m → cauda fria mal amostrada). **Método (BT das normais mensais × BT horária da própria
   estação, senoide TMIN–TMAX, 0–30 °C):** mensal superestima +0,40 °C (MAE 0,41; P95 1,1); +0,77 na fileira ≥ 24 °C
   e +0,69 abaixo de 500 m (horas > 30 °C escondidas em meses de média < 30); −0,2 a −0,3 nas fileiras frias (horas
   < 0 °C). Regressão BT_hora = 1,12 + 0,93·BT_mês. **6,3% das estações trocam de fileira** (8,6% na fileira 12–24 →
   o mensal empurra para ≥ 24 °C, o limite tropical/subtropical). Diária sem curva horária já pega quase tudo
   (BT_dia − BT_hora +0,36). **Total (mapa CHELSA × BT horária):** ME +0,60, MAE 1,17 °C, 12,4% trocam de fileira;
   ajuste de altitude 6 °C/km não melhora (como no V1). GSOD (América do Sul) mapa −0,47 °C; GHCN-D (México) +0,79.
   **Variante V8 `_bthourly` (pedida pelo usuário, feita 10/12 21:18; `chain_bt_hourly.sh`, p04 `HOLDRIDGE_BT_HOURLY=1`):**
   cada T mensal vira a BT horária do mês (senoide entre tasmin e Tmax = 2·tas − tasmin, 0–30 °C); só zonas, sem
   vars; CRI não tem normal de tasmin (fica no v02d da LATAM). Nas estações: ME +0,60 → +0,44, MAE 1,17 → 1,04 °C,
   troca de fileira 12,4 → 9,8%; correção média só 0,16 °C (estações 0,40) → amplitude tas − tasmin (mediana 5,4 °C)
   subestima a real; a variante pega ~40% do viés. **Mapa: 2,2% da LATAM troca de zona** (448 mil km²): umidade
   (hexágono) 0,85%, faixa 0,80%, região 0,73%. BT menor → ETP menor → mais úmido (México estepe espinhosa → floresta
   seca; Brasil floresta seca → úmida tropical). Região: 109 mil km² tropical → outra, **só nos Andes altos da
   Argentina e do Chile** (nival a montana, extrapolação ao nível do mar); o limite tropical das terras baixas não
   muda. Chile 11,7%, Argentina 4,8%, México 4,8%, Peru 2,9%. **Mantida a BT mensal no mapa principal** (como
   Holdridge/Lugo); viés e variante vão ao artigo.
0a. **Feito (10/12 19:16): geada calibrada (D20) + validação GSOD + sensibilidade V8** — `chain_frost_calibrated.sh`
   (log `logs/chain_frost_calibrated_20261210_b.log`; 1ª tentativa caiu por rede no CHELSA → `release.retry`).
   **Mudança de zona do mapa principal (v02d):** × campo da Tmin (`_tminfield`) 1,0% da LATAM (200 mil km²), × b −2,4
   1,0% (210 mil km²). Paraguai 23,2% / 21,8% (área com geada 266 / 230 → **179 mil km²**; temperado quente →
   subtropical úmido e seco), México 2,1% / 3,1%, Chile 1,8%, Bolívia 0,8–1,0%, Brasil 0,4% (nos dois sentidos),
   Argentina 0,2%, CRI 0. **GSOD (v02e, ao sul de 10°S):** acerto 93,6% (Tmin 91,6; b −2,4 92,6), estações
   independentes 94,4% (92,1 / 92,1); Paraguai 91,7% (66,7 com o campo da Tmin), MAE 0,26 d; Bolívia 100% (95,5);
   Brasil 95% (MAE 0,10 d). **v02b no mapa novo** (dentro da amostra; o justo é a CV do v02f): geral 89,6%, Brasil
   97,6% (MAE 0,09 d), Argentina 96,6%, México 87,4%. **Sensibilidade do limiar (× 0,5 d/ano):** 0,1 d/ano → 2,8% da
   LATAM troca (Paraguai 49%, México 7,2%, Brasil 1,9%); 1 d/ano → 1,6% (Paraguai 28,6%, México 3,5%, Argentina 1,2%).
   **Sem geada (linha da temperatura crítica da biblioteca, `_critline`):** 18% da LATAM troca (Uruguai 91%,
   Argentina 58%, México 50%, Paraguai 44%, Chile 26%; subtropical → temperado quente) → a geada pesa muito no Cone Sul
   e no México. O Paraguai fica na fronteira da geada: é a zona mais sensível ao limiar → discutir no artigo.
   Figuras de zonas refeitas. Variantes no Release e em `dados/` com sufixos `_tminfield`, `_b-2.4`, `_frost0.1`,
   `_frost1`, `_critline`.
   Por quê do D20: v02e mostrou geada exagerada no centro-sul do Paraguai nas duas versões anteriores (Assunção 0,1 obs ×
   1,2 mapa; Pilar 0,2–0,6 × 2,5) → erro na cauda fria do modelo, não no viés médio. Campo calibrado: b_i resolve
   modelo = dias de geada observados em 1897 estações (INMET, OMM-AR, GHCN-D, GSOD); sem geada só limita b por baixo;
   kernel h 100 km, w0 0,5, k 1,15, recua para o campo da Tmin (v02c) onde faltam estações. CV (estação fora): geral
   89,7% (b −2,4: 89,7; Tmin: 88,7); Paraguai 84,2% (63,2 / 57,9); GSOD 92,3% (88,5 / 86,9); México 87,4% (87,6 /
   86,4); Brasil 97,6%, MAE 0,11 d. Campo da Tmin em `frost_bias_latam_1991_2020_tmin.tif`.
0. **Feito (10/12 12:20): geada com campo regional de viés (D18)** — `chain_frost_field.sh` (p04b ~26 min; p04 só
   zonas). v02d (× b −2,4): **0,7% da área LATAM trocou de zona** (134 mil km²): Paraguai 8,9% (36 mil km²;
   subtropical → temperado quente, área com geada 230 → 266 mil km²), México 3,5% (70 mil km²; idem e premontano →
   montano baixo), Chile 1,2%, Bolívia 0,7%, Brasil 0,1% (10,5 mil km²; nos dois sentidos, geada 451 → 445 mil km²);
   CRI sem mudança. v02b no mapa novo: Brasil 97,6% (MAE 0,26 d), Argentina 97,8% (MAE 7,6 d), México 86,2%.
   Figuras de zonas refeitas. Versão anterior no Release com sufixo `_b-2.4` e em `dados/*_b-2.4.csv`.
   Contexto: v02b mostrou que b = −2,4 (GHCN-D México) não muda o acerto presença/ausência de geada no Sul
   (Brasil 97,6%, Argentina 97,8%), mas o viés medido da Tmin é regional (México −2,5; Argentina −1,5; Brasil −0,6).
   **Usuário decidiu corrigir (10/12)** → D18. V1 (3020 est. t / 3459 p / 697 tmin): T ME +0,21 °C, MAE 1,0,
   d 0,97 (oficiais: MAE 0,5); P viés mediano +3,9%, ≥ 3000 m +36%; Tmin CHELSA +0,8 °C; ajuste por altitude não ajuda.
1. **Feito (07/12 20:05):** p04 LATAM 1.5.2 + geada corrigida no Release (10 faixas de vars + `.vrt`; ~3 h, cada
   faixa sobe e é baixada de novo para conferir o md5). 92 zonas completas (38 id38); % tropical México 47,2%, Paraguai 5,8%
   (esperado ~45% e ~5%); legenda sem nomes duplicados. Figuras refeitas (já leem o VRT). Extremo sul: dados íntegros
   (sem NaN; regiões 2–5); o cinza nos mapas é o traçado das fronteiras/costa nos fiordes (afinar linhas se incomodar).
2. **Feito (07/12):** CRI 1.5.2 + geada × 1.4.0 (linha crítica): **idênticas pixel a pixel** (zona, id38, região, faixa).
   Os 985 px com geada (≥ 0,5 d/ano) estão acima de 2433 m (mediana 2852 m), só nas faixas montana/subalpina, onde a geada
   não muda a classe. Commit dos CSVs/código das faixas: 721c2fa.
3. Geada: validar no sul do Brasil com estações INMET, já que o GHCN-D não tem TMIN diário no Brasil.
   **Bloqueado (08/12):** o portal do INMET (`portal.inmet.gov.br/uploads/dadoshistoricos/<ano>.zip`, horários
   das automáticas desde 2000) recusa o user-agent do curl/requests; o download com user-agent de navegador foi
   barrado pelo modo automático do Claude Code. Falta o usuário decidir: liberar esse acesso ou baixar os zips à mão.
4. **Feito (08/12):** `processamento/` em inglês (D15); commit 7610b8e (09/12).
5. **Rodando sozinho desde 09/12 17:27 — `processamento/chain_validation.sh`** (log `logs/chain_validation_20261209.log`,
   sob `caffeinate`): espera a agregação INMET Tmin → cancela os exports em lote do GEE (fila do mapbiomas-brazil
   parada > 1 h) → roda **v02b** (`v02b_frost_official.py`: dias de geada INMET diário + OMM Argentina + GHCN-D ×
   mapa publicado e modelo reajustado por conjunto → `dados/v02b_frost_{official,fit}.csv`) → espera o V1 →
   2ª passada de download (refaz falhas de rede) → análise V1 (`dados/v01_inputs_{t,p,tmin,summary}_latam.csv`).
   **Ao voltar:** ler os logs `v02b_frost_official_*`, `v01_inputs_latam_*_analyse`. **Aprovado pelo usuário
   (09/12):** se o v02b confirmar que b = −2,4 exagera a geada no Sul, adotar correção regional do viés e refazer
   p04b + p04 CRI + p04 LATAM (versão atual preservada no Release como sensibilidade). Commitar scripts novos
   (`v01_input_stations`, `wmo_normals`, `gee_inmet_tmin`, `v02b_frost_official`, `chain_validation.sh`, `release.py`).
   Detalhes do V1: V1 LATAM, `processamento/v01_input_stations.py` (relançado após a correção do CA do
   GDAL; retoma do cache `dados_brutos/v01_cache_latam/`). Camadas, nessa prioridade na deduplicação (nº WMO ou < 2 km):
   **normais oficiais 1991–2020** (INMET em `inmet/`, coordenadas em `inmet/estacoes_inmet.csv` vindas do asset GEE;
   OMM/NCEI dos outros países em `wmo/` → `dados/wmo_normals_9120_latam.csv` por `processamento/wmo_normals.py`),
   GHCN-D, GSOD. Variáveis t, p e tmin (tmin só oficiais, × `tasmin` CHELSA). Log `logs/v01_inputs_latam_20261209_1605.log`.
   **Achado (teste tmin, 698 estações oficiais):** CHELSA mais quente na Tmin em todo o domínio: ME +0,69 °C BRA
   (INMET), +1,51 ARG, +0,48 COL, +0,75 PER, +1,1 PRY, +1,2 URY; ao sul de 22°S no JJA mediana +1,3 °C. O
   `FROST_BIAS = −2,4` (GHCN-D, 98% México) provavelmente exagera a geada no Sul → **pendente decidir correção
   regional** depois de validar com dias de geada reais: OMM Argentina (99 estações, parâmetro 13 ≤ 0 °C; os outros
   países usam 5/10/15 °C no mesmo código) e Tmin diária do asset GEE `observados_inmet/Tmin` (só `preenchido == 0`).
   Se mudar: refazer p04b + p04 LATAM (~3 h).
6. Depois: V6 funcional, literatura dos mapas nacionais.

## Decisões
| Item | Decisão |
|---|---|
| D1 Domínio | México + América Central + América do Sul continental; sem Antilhas/ilhas oceânicas |
| D8 Nome | `holdridge_latam` |
| D17 Região | `REGION_BY = "corrigida"`: região pela BT0 corrigida pela latitude, monótona (biblioteca 1.5.0, adendo 2); `termica` fica como sensibilidade (registrado a partir do `config.py`) |
| D18 Viés da geada | Campo regional b(x) (kernel gaussiano do viés estação − CHELSA da Tmin, h 100 km, encolhido para a mediana −1,72 °C com w0 = 5; média anual; k = 1,15), escolhido por validação cruzada deixando cada estação de fora nos dias de geada de 1767 estações (`v02c_frost_bias_field.py` → `frost_bias_latam_1991_2020.tif`). CV: acerto Brasil 97,6% e Argentina 97,8% (= b único), MAE em dias menor em todos; México 86,3% × 87,6% (b −2,4 ajustado dentro da amostra). b único −2,4 fica como sensibilidade (`_b-2.4`) (2026-12-10) |
| D20 Geada calibrada | Campo principal do viés = calibrado pelos dias de geada observados (`v02f_frost_calibrated_field.py`), com o campo da Tmin (D18) como fundo; ver Próxima ação 0a (2026-12-10) |
| D19 Tabelas da validação | CSVs da validação (v01, v02*, normais OMM), planilhas do INMET (`inmet_*`) e normais brutas da OMM (`wmo_normals_9120_raw.zip`) no Release; scripts leem com `release.read_csv`/`read_bytes` e gravam com `release.write_csv`. Fora do git (`.gitignore`). Ficam no git só as tabelas do p03/p04 (legenda, composição, unidades, adm1) (2026-12-10) |
| D16 GEE | processar com `ee.Initialize(project="mapbiomas-brazil")`; assets sobem em `projects/fcoliveira/assets/` |
| D15 Idioma | Inglês em figuras, código, comentários (o artigo é em inglês); conversa e memória em português. Contrato dos dados fica como está: nomes de assets, chaves de tags (`escala`…), nomes/colunas dos CSVs em `dados/`, chaves da agrometeorologiapy (2026-12-08) |
| D9 Hexágono | `metodo_hexagono="faixas"` (fileira pela BT real, hexágono por P e razão ETP dentro da fileira); `centroide` só na sensibilidade (2026-12-06) |
| D10 Região | BT0 sem a correção de latitude dos meses quentes; tropical se BT0 ≥ 24 °C; fuzzy de Lugo só nas fileiras frias (2026-12-06) |
| D12 Validação V5 | Sem acesso aos mapas nacionais digitais (CR, ARG etc.): a comparação com eles vai para a **discussão, com dados da literatura** (áreas/percentuais publicados por zona); a validação quantitativa usa os pontos (estações V1/V2, funcional V6, ecorregiões V7). Mapas digitais entram se aparecerem (2026-12-06) |
| D13 Normais LATAM | Um COG por variável e mês no Release, inteiro escalado (tas int16 ×0,01; pr/pet uint16 ×0,1); máquina com 8 GiB de RAM e ~10 GB livres: leitura acumulada, no máx. 3 recortes em memória (2026-12-06) |
| D14 Ilhas | Fica a parte ligada ao continente por cadeia de terras com saltos ≤ 100 km (`DIST_ILHA_KM`); fora também `ADM1_EXCLUIR` (San Andrés y Providencia, Dependencias Federales). Saem Galápagos, Juan Fernández/Desventuradas/Rapa Nui, Revillagigedo, Guadalupe, Islas del Cisne, Noronha, Trindade (2026-12-06) |
| D11 BT térmica | Uma só biotemperatura térmica (sem correção de latitude, meses limitados a [0, 30], >30 vale 30) para região, faixa e fileira do hexágono; a BT corrigida de Holdridge só na ETP e na razão ETP (umidade). Ver Adendo 1 da especificação (2026-12-06) |
| Prova de conceito | Costa Rica (`HOLDRIDGE_DOMAIN=CRI`, padrão do `config.py`) |
| Ambiente | `.venv` do projeto (o Python do Anaconda tem `affine` incompatível com rasterio) |
| Grade | CHELSA V2.1 nativa (~1 km), sem reamostragem, como na série |
| **Arquivos pesados** | **Nada pesado fica na máquina.** Entradas CHELSA lidas por `/vsicurl/` (só a janela), normais calculadas em memória; saídas gravadas como COG em `dados_brutos/_tmp/`, enviadas ao GitHub Release (`processamento/release.py`, tag `dados-v0.1`) e apagadas; leitura posterior pela URL do Release via `/vsicurl/`. Repositório precisa ser público. Limite de 2 GiB por asset (2026-12-06) |
| **Variáveis do p04 em faixas** | `holdridge_vars_<dom>_<per>.vrt` no Release junta `..._rNNNNN.tif` (um COG por faixa de 1200 linhas, sobe e é apagado na hora; fontes relativas ao VRT). Pico em disco ~1 GB em vez de ~8 GB (o disco tem ~9 GB livres). Zonas (uint16, ~10 MB) seguem num .tif só. Ler com `release.vrt_or_tif(name.tif)`. GEE fica para a validação (mapas finais em `projects/fcoliveira/assets`), não como armazenamento (2026-12-07) |

## Lições
- **Overviews de COG:** mapas de categorias (limites, zonas) precisam de overviews por moda (`release.PERFIL_COG_CAT`);
  a interpolação padrão inventa códigos. Ao regravar um COG, usar `OVERVIEWS=IGNORE_EXISTING` (senão o GDAL copia as antigas).
- **CDN do Release:** depois de substituir um asset de mesmo nome, o link público serve a versão antiga por alguns minutos.
  `release.publicar` agora espera o link bater com o arquivo local (md5) antes de apagar a cópia.
- **PATH do shell do Claude Code** é só `/usr/bin:/bin:/usr/sbin:/sbin`: o `gh` (`/usr/local/bin`) some e `release.py`
  falha. Lançar processos com `PATH=/usr/local/bin:$PATH`.

## Ambiente
- Python do sistema: `/opt/anaconda3/bin/python3` (3.10.13); `agrometeorologiapy` 1.2.0 em modo editável de `~/Python/agrobiblioteca`.
- Ainda sem `.venv` próprio. Na série: `rasterio==1.4.3` fixo (Mac Intel; `--only-binary=rasterio,pyproj,pyogrio,shapely`).
- Código de referência: `~/Python/chile_clima/climate_chile/processamento/` (p00–p09) e `~/Python/climate_paraguay/codigo/`.

## Diário

### 2026-12-17 (tarde) — rodada 2 de revisão
- Painel ARS completo (planos da Fase 1 da rodada 1 reaproveitados; papéis rodaram em sequência na sessão principal, registrado na proveniência). Decisão: revisão maior por F2 (D1 e D3 bloqueiam, ambos na Q3). DA C1 validado: a queda da concordância brasileira após 1990 não pode ser lida como idade do mapa (a soma dos mínimos não é aditiva num viés).
- **v05d (deslocamentos uniformes de T):** as curvas por janela seguem a curva de deslocamento (RMS 0,3–1,3 ponto) → janelas não datam os mapas. BRA: concordância sobe até −1,5 °C (zona 90%, térmica 96%), mais frio que qualquer janela desde 1901 (−0,82 °C) → método, não idade. ARG melhor em −0,9/−1,1 °C (dentro do IC). COL melhor em 0 °C.
- **p05e (IPCC com 4 produtos):** 7,1 (TC) · 7,4 (CRU) · 8,9 (ERA5-Land) · 10,5% (GPCC); três produtos sem pluviômetros comuns reproduzem 41% (2,9% da área): 77% da parte térmica, 31% da hídrica. MEX 82%, COL 10%, VEN 0%.
- Texto: §2.9, §3.6 ("Can the windows date the national maps?"), §3.7 (consistência de séries do IPCC: recalcular toda a série ao mudar a estratificação, Vol. 4 Cap. 3 §3.3), Resumo, Conclusão 6, Introdução (idades dos mapas; INRENA 1995), Fig. 9 (curvas pontilhadas de deslocamento; losangos de consistência), Apêndice S4 (nível I, diferenças de método do mapa argentino: >30 °C vira 30 °C, linha de geada recalculada).
- Estilo (artigos-pesquisa): "robust" não estatístico substituído, ponto e vírgula entre orações trocado por ponto, intervalos com "to" nas tabelas do SI.

### 2026-12-17
- Lidos os 14 artigos de `artigo/artigos_holdridge/` (ideia Q3: idade dos mapas nacionais). Achados: ARG (Derguy 2019)
  usa P de isoietas 1921–1961 e T modelada com 1986–2000, BT com teto 30 °C, linha de geada 19,8 °C, e diz que o mapa
  "should be reevaluated periodically"; BRA (Tres 2020) e os estaduais da UFPR (CE, MG, GO/DF) = Alvares 2013, estações
  1950–1990, por município (não independentes); Sul do Brasil (Lima et al., IJERRS 2021, não 2022) = NASA POWER
  1989–2019 a 1°, ETP de Camargo. Uso oficial com fonte: FAO GEZ → fatores Tier 1 do IPCC (AFOLU); GEZ é estática e usa
  mapas Holdridge estáticos na América Central; Audebert et al. (preprint 2023, Nature Sustainability 2024,
  doi 10.1038/s41893-024-01416-5) propõem HLZ CRU 0,5° 1991–2020 refeita a cada 5 anos. Harris (1973): Tosi mapeou
  Costa Rica em parte traçando vegetação → discordância com mapas nacionais não é só envelhecimento.
- Q3 decidida: os períodos dos mapas antigos (PER, COL, VEN, ECU, GTM, CRI) não serão levantados; ficam BRA e ARG.
- `v05c_window_agreement.py` (concordância com mapa nacional × janela móvel; CRU 1930–2023 e TerraClimate; modos
  T+P / só T / só P; regra geada e linha crítica; bootstrap 300). BRA térmico (CRU, geada): 84–85% em todas as janelas
  1935–1990, cai para 83,9 (1990) → 79,2 (2010) → 76,7 (2020); zona 84 → 76. Como o viés quente da BT mensal é o mesmo
  em todas as janelas, a **queda** desde a era do mapa é mudança do clima (o nível absoluto mistura viés e método).
  ARG: região/faixa (linha crítica, só T) ~78/95 até 1970, ~75/93 em 2000–2020 (−2,5 pts, dentro do IC); ARG tem T
  de 1986–2000, então o melhor ajuste nas janelas frias aponta viés, não idade (fraco). Umidade só P: sem pico claro
  (BRA 85–88, ARG 80–84 com máximo em 1955, COL 86 em 1945), ruído de ±2–3 pts. COL zona sobe 72 → 80 depois de 1990
  (contrário ao envelhecimento); não é falta de estações: `stn` (tmp) do CRU ~8 em COL desde 1951, igual a BRA/ARG.
- `p05c_fao_levels.py`: níveis FAO (Audebert et al. 2024) no mapa inteiro; nível I pela regra do código deles
  (github phil-aud/ecological-zoning, remap Level1_GEZ2023; 27 classes conferidas). Mudou 1961–90 → 1991–2020:
  nível III 11,8%, nível II 10,8%, nível I 9,4% (ECU 15,5, MEX 14,4, GTM 14,1, BRA 9,8, ARG 5,9).
- `p05d_ipcc_zones.py`: zonas climáticas IPCC (2019 Refinement, Fig. 3A.5.2 + errata; PDFs em `artigo/artigos_holdridge/`)
  nos 10 000 pontos; ETP Penman-Monteith CHELSA escalada pela ETP de Holdridge (alternativa: Holdridge pura, 6,9%).
  Mudou 7,1% (IC 5,0–9,0): térmica 1,5, hídrica 5,6 (tropical moist↔wet/dry pelos limiares fixos de 1000/2000 mm).
  BRA 9,6 (hídrica 8,4), MEX 6,8 (térmica 5,5), ARG 2,7, PER 3,5. CRU pares de 30 anos até 1990: 2,8–5,8% (térmica
  ≤ 1,1%); 1990→2020: 7,4% (térmica 1,6%).
- Figuras `fig9_map_age` (curvas BRA/ARG + barras FAO I × IPCC por país) e `figS_fao_ipcc_maps` (mapa nível I,
  mudança nível I, mudança IPCC nos pontos) em `figuras/f04_manuscript.py`. Texto da Q3 (introdução, 2.9, 3.6,
  parágrafo de limitações, 3.8 site reduzido, conclusão 5, legendas, refs) em `artigo/draft_q3_map_age.md`, ainda
  não inserido no manuscript_v2.md. Preprint FAO dizia "mapas Holdridge estáticos na América Central" e "a cada 5
  anos"; a versão publicada não confirma → fora do texto.

### 2026-12-12
- Noite: artigo, suplementar e carta aos revisores convertidos para LaTeX (Elsevier CAS), `artigo/latex/`; TinyTeX ganhou makecell, xstring etc.
- Tarde: p07 terminou (13 camadas, `dados/camadas.json`). Checagem de citações e revisão simulada ARS (5 revisores + síntese): revisão maior; ver item 0m.
- Madrugada: normais móveis 1930–2024 (§3.4 F), item 0i. §3.4 completo.

### 2026-12-11
- Noite: tendências 1981–2024 (§3.4 B), item 0d; atribuição T × P e intensidade (§3.4 E, A), item 0e; velocidade e subida das faixas (§3.4 D), item 0f; sinal × ruído com 3 produtos (§3.4 G), item 0g; espaço de Holdridge e tempo até o limite (§3.4 C), item 0h.
- Tarde: V3 (GEE × Python 100%), V9 Monte Carlo e V10 estabilidade; figuras r07–r08. Item 0c.
- Fila da noite terminou (só `_hex-centroid` falhou, corrigido e relançado). Resultados no item 0. Novo
  `figuras/f02_results.py` com as figuras de resultados em `figuras/results/`.

### 2026-12-10
- Noite (4): V5 pela literatura (item 0000).
- Noite (3): variante V8 `_bthourly` (2,2% da LATAM muda) e V6 funcional (item 000).
- Noite (2): V2 biotemperatura (v02g) — resultados no item 00. Commit da geada calibrada (06c2cd4) enviado.
- Noite: GSOD diário (v02e) achou geada exagerada no Paraguai → campo calibrado pela geada (v02f, D20); cadeia
  `chain_frost_calibrated.sh` refez p04b/p04 LATAM/CRI, validação e sensibilidade V8 (limiar 0,1/1 d e linha
  crítica). Resultados no item 0a. `release.retry` nas leituras remotas (p02, p04) após queda de rede.
- Retomada: `chain_validation.sh` terminou sem erro (v02b, 2ª passada e análise do V1). Resultados no item 0 da
  Próxima ação. O bloqueio do portal INMET (item 3) ficou contornado pelo asset GEE `observados_inmet/Tmin`.
- Usuário decidiu corrigir a geada regionalmente (D18) e mandar CSVs/planilhas ao Release (D19). Feito: helpers
  `release.src/read_bytes/read_csv/write_csv`; v01, v02, v02b, wmo_normals, gee_inmet_tmin leem/gravam no Release
  (leitura conferida igual aos arquivos locais antes de apagar `inmet/`, `wmo/` e os CSVs). Novo `v02c` (campo de
  viés; CV em `v02c_frost_bias_{cv,sets}.csv`), `v02d` (mudança × b −2,4); p04b usa o campo (`C.FROST_BIAS_FIELD`);
  p04 pula as vars se já estão no Release. Assets antigos renomeados pela API para `_b-2.4`.

### 2026-12-09
- Fontes oficiais de normais 1991–2020: INMET (planilhas em `inmet/`, 146–234 estações convencionais, método OMM
  1203, TMC = média compensada; sem geada) e normais OMM/NCEI (accession 0253808; 11 países da AS + MEX, GTM, BLZ,
  SLV, CRI; faltam EC, BO, HN, NI, PA, GF). Bug do ambiente: GDAL do rasterio não reconhecia a cadeia nova da
  Let's Encrypt (YR2) de release-assets.githubusercontent.com → `GDAL_CURL_CA_BUNDLE=certifi.where()` em `release.py`.
- Commit da tradução (7610b8e). V1 escrito (`v01_input_stations.py`, critérios da série como no Chile p08) e
  lançado para LATAM. GHCN-D no domínio: 4.094 estações na máscara (≈ 2.900 no México); GSOD completa o resto
  (≈ 260 no Brasil). INMET (geada) segue aguardando a decisão do usuário.

### 2026-12-08
- `processamento/` traduzido para o inglês (D15): identificadores, docstrings, comentários e mensagens. Arquivos
  renomeados com `git mv`: `p02_normals`, `p03_boundaries`, `p04_classify`, `run_all`, `rebuild_overviews`,
  `chain_*.sh`. `config`: `DOMAIN`, `WEST/SOUTH/EAST/NORTH`, `FROST_THRESHOLD`, `HEXAGON_METHOD`, `REGION_BY`,
  `normal_name`, períodos `current`/`reference`; `release`: `temp_path`, `publish`, `exists`, `vrt_or_tif`,
  `COG_PROFILE(_CAT)`, `SCALE_TAG`. Variável de ambiente `HOLDRIDGE_DOMAIN` (a antiga ainda vale);
  `HOLDRIDGE_SEM_GEADA` → `HOLDRIDGE_NO_FROST`. `f01_exploratory.py`, `CLAUDE.md` e `plan.md` atualizados.
  Conferência: p04 CRI rodado com o código novo sem publicar → idêntico ao Release pixel a pixel (5 bandas de
  zonas + 8 de variáveis); CSVs de `dados/` iguais.
- Validação da geada com INMET: bloqueada no download (ver Próxima ação 3).

### 2026-12-07
- p04 LATAM (1.5.2) interrompido por desligamento da máquina às 09:04 (shutdown_stall, não panic); geada e CRI já tinham subido.
- Usuário sugeriu GEE para não ocupar disco; decidido: GEE para validação, e o disco resolvido gravando as
  variáveis do p04 em faixas + VRT. Testado na CRI: VRT por `/vsicurl/` idêntico ao .tif antigo (resolução cheia e
  overviews; transform exata). LATAM relançado às 09:39.

### 2026-12-06
- Repositório iniciado: `plan.md` (v2, LATAM) + esqueleto (pastas do plan.md §4, `.gitignore`, `CLAUDE.md`,
  `memoria_projeto.md`, `retomar.sh`, `processamento/config.py`, `processamento/executar_tudo.py`,
  `mapas_nacionais/inventario.csv`). `git init` feito, sem commit.
- Usuário pediu: arquivos grandes só no Release, lidos por URL (raw/`/vsicurl/`), para não pesar a máquina → `processamento/release.py`.
- Repositório público criado pelo usuário: https://github.com/fcoliveira-utfpr/holdridge_latam; primeiro commit com o esqueleto.
- Criado `.venv` (Python 3.13). Teste do Release ok. Escrito `p02_normais.py` (normais direto do CHELSA remoto,
  checkpoint por mês, publica no Release). Lançado para CRI. Usuário está corrigindo a biblioteca (3.0) em paralelo.
- `p03_limites.py` (GADM remoto + DEM GLO-90 médio por pixel), `classif.py`, `p04_classificar.py` (código
  id38*100+região*10+faixa; área exata na esfera). CRI classificada: 17 zonas completas, 9 id38. Encontrados os
  problemas (A) e (B) da biblioteca (ver Estado atual). Usuário avisou que a biblioteca está pronta (1.3.0).
- Usuário concordou com as correções A e B → `espec_biblioteca_holdridge.md` (para o projeto da biblioteca); decisões D9 e D10.
- A sessão da biblioteca apontou 2 efeitos da correção B (premontana ao nível do mar; BT0 = 0 com T₀ > 30) → decisão D11, Adendo 1 em `espec_biblioteca_holdridge.md`.
- Biblioteca 1.4.0 (correções A, B e Adendo 1) conferida com os casos da especificação; CRI reclassificada (resultado acima).
- Busca dos mapas nacionais digitais: CR e ARG sem download direto (ver inventário). Aguardando decisão do usuário.
- Usuário sem acesso aos mapas nacionais → D12 (literatura na discussão; validação por pontos). Lançada a normal LATAM (D13).
- p03 (DEM por tile, lista oficial GLO-90) e p04 (faixas de linhas, moda com sobreposição) reescritos para LATAM e conferidos na CRI (idênticos). p03 LATAM lançado.
- Limites LATAM v1 tinham San Andrés e Dependencias Federales → regra de ilhas por cadeia ≤ 100 km (D14), testada país a país; refazer limites após o DEM.
- Overviews cúbicas inventavam códigos nos mapas de categorias → moda + `refazer_overviews.py` (limites CRI/LATAM, zonas CRI refeitos; conferidos via API = 0 inventados). Descoberto atraso da CDN após substituição → `publicar` espera o md5. Limites LATAM v2 (370 unidades, regra D14) e GeoJSON refeitos.
- **2026-12-06 (noite):** pasta `figuras/` com figuras exploratórias em inglês (CRI: faixas, umidade, BT, heatmap
  província×zona, espaço de Holdridge; LATAM: entradas, heatmap lat×mês, T×elevação, máscara por país).
  Achado: gradiente T×elevação ajustado (acima de 500 m) fica entre −4,3 e −5,3 °C/km, abaixo do −6 usado (BT0);
  vale sensibilidade do lapse rate (V8). Área da máscara 20,5 M km² (Brasil 8,56). Decisão D15: tudo em inglês.
- **2026-12-07 (madrugada):** normais LATAM completas; p04 LATAM rodou em 38 min. Tropical 80,3% da área; faixas basal 69,4%,
  premontana 17%. Maiores zonas: floresta úmida tropical 31,2%, seca tropical 17,6%, úmida premontana 7,5%.
  México 92% tropical, Bolívia 100%: suspeito para o norte do México → geada (p04b) e sensibilidade do lapse rate.
  Figuras LATAM de zonas em `figuras/exploratory/`.
- **2026-12-07 (manhã):** diagnóstico do México tropical: a causa principal é a região pela BT0t sem correção de
  latitude (D11); a correção crua traz de volta o problema B. Pedido à biblioteca: **Adendo 2** (correção monotônica,
  BT0c para a região, BTef = BT0c − (BT0t − BTt) para a faixa) em `espec_biblioteca_holdridge.md`; aguardando 1.5.0.
  Geada (p04b): ERA5-Land diário via GEE (mapbiomas-brazil) → `era5land_tmin_stats_latam_1991_2020.tif` no Release;
  modelo Φ(−Tmin/σ) calibrado: k = 0,996, MAE 0,51 dia/ano, 96,9% de concordância geada/sem geada a 0,5 d/ano.
  Rodando: p02 tasmin (~17 min/mês) → `encadear_p04b.sh` lança `p04b_frost.py frost` (mapa de dias de geada a 1 km).
  Depois: biblioteca 1.5.0 + geada → refazer p04 CRI e LATAM (versão anterior vira sensibilidade).
- **2026-12-07 (manhã, cont.):** biblioteca 1.5.0 conferida (281 testes, casos A–E, monotonicidade). Pipeline: `REGIAO_POR`,
  novas saídas BT0c/BTef, geada lida de `frost_days_latam` quando existir (p04 LATAM exige o mapa de geada).
  Rodadas antigas preservadas no Release com sufixo `_v140termica` (CRI, LATAM) e `_v150efetiva` (CRI); CSVs idem.
  **Problema da 1.5.0:** a faixa pela BTef põe a premontana a ~150 m na CRI (BT0c achatada ~24,8 a 10°). Pedido
  **Adendo 3** (faixa pela BTt com trava basal; paridade com 1.4.0 onde a região é tropical). Aguardando 1.5.1.
  Lição: renomear um asset e subir outro com o mesmo nome → CDN serviu o antigo; `publicar` agora sempre confere o md5.
- **2026-12-07 (cont.):** biblioteca 1.5.1 (Adendo 3) e 1.5.2 (montana baixa = BTt < 16,97 OU geada) conferidas.
  V2 geada com GHCN-D: 1.423 estações (98% México; AR 25, UY 4; Brasil/Chile/Peru sem TMIN diário no GHCN).
  Tmin estação − CHELSA = −2,4 °C (mediana, ajustada pela altitude; AR/UY −1,9). Mapa ERA5 cru perdia 51% das
  geadas (concordância 75,8%); com b = −2,4 °C e k = 1,05: 87,8% (perde 17%, falsa 8%). `FROST_BIAS/FROST_K` no config.
  Mapa cru preservado como `frost_days_latam_1991_2020_era5raw.tif`; CRI 1.5.1 como `_v151`.
  Rodando `encadear_final.sh`: geada corrigida → CRI → LATAM (1.5.2). Pendente: estações do INMET (Brasil sul)
  para validar a geada onde o GHCN não tem dados.
- **2026-12-12 (manhã):** app GEE (`gee/`), resumo por país/unidade (p06), camadas do site (p07), atlas trilíngue
  (`figuras/f03_atlas.py`) e páginas `index.html`/`mapa.html`. Próximo: artigo.
- **2026-12-12 (tarde):** reanálises da revisão rodada 1 (ver `reanalysis_numbers.md`). p09g falhou após baixar o CRU
  (`cru_data` alterava `F.FIRST_YEAR` e não restaurava) → corrigido e relançado com `.venv`; concluído. Todas as reanálises da rodada 1 rodadas.
- **2026-12-12 (fim da tarde):** manuscript_v2 + resposta aos revisores escritos (ver Próxima ação 0l).
- **2026-12-12 (noite):** figuras do manuscrito v2, camada de pontos de incerteza; listras do MC explicadas (limites de classe).
- **2026-12-12 (fim da noite):** referências resolvidas e checadas, corpo cortado para ~5.300 palavras, material suplementar escrito; falta o recorte de Elsen (download manual do Dryad).
- **2026-12-14:** novo título ("Thermal or hydric? Partitioning the observed change in Holdridge life-zone climates of
  continental Latin America"); Figs. 5–8 renumeradas pela ordem de citação (antigas 8→5, 7→6, 6→7, 5→8); no cas-sc a
  posição da figura é `[pos=!htbp]` (o `[!htbp]` era ignorado e tudo ia para o fim) + flafter; pandoc em
  `/Applications/RStudio.app/Contents/Resources/app/quarto/bin/tools/x86_64/pandoc`. mapa.html com fundo Esri reserva.
  GitHub Pages ativado.
