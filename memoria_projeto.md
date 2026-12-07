# Memória do projeto — Zonas de vida de Holdridge da América Latina continental (`holdridge_latam`)

Diário de decisões, etapas e resultados. O plano completo está em `plan.md`.
**Para retomar:** leia "Estado atual" e "Próxima ação"; depois rode `./retomar.sh` para ver logs e processos.

## Estado atual
- **Fase:** semana 1: prova de conceito na Costa Rica (CRI); classificação ok, falta a comparação com o mapa oficial.
- **Feito (Release `dados-v0.1`):** normais CHELSA 1991–2020 tas/pr/pet; `limites_cri.tif`; `dem_cri.tif`;
  `holdridge_cri_1991_2020.tif` + `holdridge_vars_cri_1991_2020.tif` com agrometeorologiapy **1.4.0**
  (`metodo_hexagono="faixas"`, BT térmica; 272 testes da biblioteca passando).
  CRI: 100% região tropical; faixas basal 58,6% · premontana 32,0% · montana baixa 6,7% · montana 2,6% · subalpina 0,1%;
  11 zonas completas, nomes únicos. Maiores: úmida tropical 37,6%, muito úmida premontana 24,7%, muito úmida tropical 19,9%.
- **Pendências externas:** `refs/us.pdf` (Lugo et al. 1999) ainda não está em `refs/`.

## Próxima ação
1. **Feito (07/12 02h26):** p02 LATAM (36 normais mensais) e p04 LATAM (`holdridge_latam_1991_2020.tif` 6 MiB,
   `holdridge_vars_latam_1991_2020.tif` 479 MiB; 107 zonas, 38 id38, 20,33 M km²; overviews sem códigos inventados;
   bandas coerentes). **Problema a resolver:** México 92% "tropical" (49% do país é tropical acima de 1.000 m);
   causa: BT0 com −6 °C/km nos planaltos (medido ~−4,8) e falta da linha de geada (p04b). Próximo: p04b geada.
0. (antigo) `p02_normais.py` LATAM (log `logs/p02_normais_latam_*.log`; ~1080 leituras de 208 MiB). Se cair, relançar:
   `cd processamento && HOLDRIDGE_DOMINIO=LATAM nohup caffeinate -i ../.venv/bin/python -u -W ignore p02_normais.py > ../logs/p02_normais_latam_$(date +%Y%m%d_%H%M).log 2>&1 &`
   (pula os meses já no Release).
2. **Feito:** `limites_latam.tif` (v2, 370 unidades, sem ilhas oceânicas) e `dem_latam.tif` (−144 a 6.663 m) no Release.
3. Depois de p02 e p03: `HOLDRIDGE_DOMINIO=LATAM ... p04_classificar.py` (em faixas de 1.200 linhas; testado na CRI: idêntico).
4. Quando p04 LATAM terminar: traduzir `processamento/` para inglês (D15) e acrescentar ao
   `figuras/f01_exploratory.py` os mapas de zonas/faixas da LATAM.
5. Validação por pontos (V1/V2 estações GHCN-D/GSOD) e funcional (V6); literatura dos mapas nacionais para a discussão.

## Decisões
| Item | Decisão |
|---|---|
| D1 Domínio | México + América Central + América do Sul continental; sem Antilhas/ilhas oceânicas |
| D8 Nome | `holdridge_latam` |
| D16 GEE | processar com `ee.Initialize(project="mapbiomas-brazil")`; assets sobem em `projects/fcoliveira/assets/` |
| D15 Idioma | Inglês em figuras, código, comentários (o artigo é em inglês); conversa e memória em português |
| D9 Hexágono | `metodo_hexagono="faixas"` (fileira pela BT real, hexágono por P e razão ETP dentro da fileira); `centroide` só na sensibilidade (2026-12-06) |
| D10 Região | BT0 sem a correção de latitude dos meses quentes; tropical se BT0 ≥ 24 °C; fuzzy de Lugo só nas fileiras frias (2026-12-06) |
| D12 Validação V5 | Sem acesso aos mapas nacionais digitais (CR, ARG etc.): a comparação com eles vai para a **discussão, com dados da literatura** (áreas/percentuais publicados por zona); a validação quantitativa usa os pontos (estações V1/V2, funcional V6, ecorregiões V7). Mapas digitais entram se aparecerem (2026-12-06) |
| D13 Normais LATAM | Um COG por variável e mês no Release, inteiro escalado (tas int16 ×0,01; pr/pet uint16 ×0,1); máquina com 8 GiB de RAM e ~10 GB livres: leitura acumulada, no máx. 3 recortes em memória (2026-12-06) |
| D14 Ilhas | Fica a parte ligada ao continente por cadeia de terras com saltos ≤ 100 km (`DIST_ILHA_KM`); fora também `ADM1_EXCLUIR` (San Andrés y Providencia, Dependencias Federales). Saem Galápagos, Juan Fernández/Desventuradas/Rapa Nui, Revillagigedo, Guadalupe, Islas del Cisne, Noronha, Trindade (2026-12-06) |
| D11 BT térmica | Uma só biotemperatura térmica (sem correção de latitude, meses limitados a [0, 30], >30 vale 30) para região, faixa e fileira do hexágono; a BT corrigida de Holdridge só na ETP e na razão ETP (umidade). Ver Adendo 1 da especificação (2026-12-06) |
| Prova de conceito | Costa Rica (`HOLDRIDGE_DOMINIO=CRI`, padrão do `config.py`) |
| Ambiente | `.venv` do projeto (o Python do Anaconda tem `affine` incompatível com rasterio) |
| Grade | CHELSA V2.1 nativa (~1 km), sem reamostragem, como na série |
| **Arquivos pesados** | **Nada pesado fica na máquina.** Entradas CHELSA lidas por `/vsicurl/` (só a janela), normais calculadas em memória; saídas gravadas como COG em `dados_brutos/_tmp/`, enviadas ao GitHub Release (`processamento/release.py`, tag `dados-v0.1`) e apagadas; leitura posterior pela URL do Release via `/vsicurl/`. Repositório precisa ser público. Limite de 2 GiB por asset (2026-12-06) |

## Lições
- **Overviews de COG:** mapas de categorias (limites, zonas) precisam de overviews por moda (`release.PERFIL_COG_CAT`);
  a interpolação padrão inventa códigos. Ao regravar um COG, usar `OVERVIEWS=IGNORE_EXISTING` (senão o GDAL copia as antigas).
- **CDN do Release:** depois de substituir um asset de mesmo nome, o link público serve a versão antiga por alguns minutos.
  `release.publicar` agora espera o link bater com o arquivo local (md5) antes de apagar a cópia.

## Ambiente
- Python do sistema: `/opt/anaconda3/bin/python3` (3.10.13); `agrometeorologiapy` 1.2.0 em modo editável de `~/Python/agrobiblioteca`.
- Ainda sem `.venv` próprio. Na série: `rasterio==1.4.3` fixo (Mac Intel; `--only-binary=rasterio,pyproj,pyogrio,shapely`).
- Código de referência: `~/Python/chile_clima/climate_chile/processamento/` (p00–p09) e `~/Python/climate_paraguay/codigo/`.

## Diário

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

