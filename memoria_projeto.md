# Memória do projeto — Zonas de vida de Holdridge da América Latina continental (`holdridge_latam`)

Diário de decisões, etapas e resultados. O plano completo está em `plan.md`.
**Para retomar:** leia "Estado atual" e "Próxima ação"; depois rode `./retomar.sh` para ver logs e processos.

## Estado atual
- **Fase:** semana 1: prova de conceito na Costa Rica (CRI).
- **Feito (tudo no Release `dados-v0.1`):** normais CHELSA 1991–2020 tas e pr (pet rodando/concluída: ver log);
  `limites_cri.tif` (7 províncias, 62.353 px); `dem_cri.tif` (GLO-90, máx. 3.680 m; T × elev = −5,74 °C/km, r = −0,98);
  `holdridge_cri_1991_2020.tif` + `holdridge_vars_cri_1991_2020.tif` (agrometeorologiapy 1.3.0). Tabelas em `dados/`.
- **Bloqueio (biblioteca, decisão do usuário):** a classificação CRI expõe 2 problemas na 1.3.0:
  (A) o hexágono sai do centroide mais próximo (3D), mas região/faixa saem dos limiares de BT → códigos diferentes
      com o mesmo nome (2960/2970, 3660/3670); ex.: 2970 = terras baixas (49 m, BT 24–25) "muito úmida subtropical".
  (B) com a correção de latitude nos meses > 24 °C, a BT0 na CR não passa de ~24,9 e a regra fuzzy exige 26,89 para
      "tropical" → região tropical inalcançável pela BT0; **nenhum pixel na faixa premontana**; as encostas médias
      (2960, ~850 m) saem "subtropical basal", e o mapa de Bolaños & Watson é dominado por zonas premontanas tropicais.

## Próxima ação
1. Usuário aprovou as correções (A: `metodo_hexagono="faixas"`; B: BT0 sem correção dos meses quentes, tropical ≥ 24 °C, fuzzy só nas fileiras frias), especificadas em `espec_biblioteca_holdridge.md`, a implementar no projeto da biblioteca; depois: apagar `holdridge_*cri*` do Release e rodar `p04_classificar.py` de novo.
2. Inventário dos mapas nacionais; obter Bolaños & Watson (1993) digital para comparar (V5).
3. Linha de geada (p04b) e normal 1961–90 (método delta).

## Decisões
| Item | Decisão |
|---|---|
| D1 Domínio | México + América Central + América do Sul continental; sem Antilhas/ilhas oceânicas |
| D8 Nome | `holdridge_latam` |
| D9 Hexágono | `metodo_hexagono="faixas"` (fileira pela BT real, hexágono por P e razão ETP dentro da fileira); `centroide` só na sensibilidade (2026-12-06) |
| D10 Região | BT0 sem a correção de latitude dos meses quentes; tropical se BT0 ≥ 24 °C; fuzzy de Lugo só nas fileiras frias (2026-12-06) |
| D11 BT térmica | Uma só biotemperatura térmica (sem correção de latitude, meses limitados a [0, 30], >30 vale 30) para região, faixa e fileira do hexágono; a BT corrigida de Holdridge só na ETP e na razão ETP (umidade). Ver Adendo 1 da especificação (2026-12-06) |
| Prova de conceito | Costa Rica (`HOLDRIDGE_DOMINIO=CRI`, padrão do `config.py`) |
| Ambiente | `.venv` do projeto (o Python do Anaconda tem `affine` incompatível com rasterio) |
| Grade | CHELSA V2.1 nativa (~1 km), sem reamostragem, como na série |
| **Arquivos pesados** | **Nada pesado fica na máquina.** Entradas CHELSA lidas por `/vsicurl/` (só a janela), normais calculadas em memória; saídas gravadas como COG em `dados_brutos/_tmp/`, enviadas ao GitHub Release (`processamento/release.py`, tag `dados-v0.1`) e apagadas; leitura posterior pela URL do Release via `/vsicurl/`. Repositório precisa ser público. Limite de 2 GiB por asset (2026-12-06) |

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
