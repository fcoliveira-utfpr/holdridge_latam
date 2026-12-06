# Memória do projeto — Zonas de vida de Holdridge da América Latina continental (`holdridge_latam`)

Diário de decisões, etapas e resultados. O plano completo está em `plan.md`.
**Para retomar:** leia "Estado atual" e "Próxima ação"; depois rode `./retomar.sh` para ver logs e processos.

## Estado atual
- **Fase:** semana 1 do cronograma: esqueleto do repositório criado.
- **Feito:** estrutura de pastas, `processamento/config.py` (domínio LATAM + prova de conceito CRI),
  `executar_tudo.py`, inventário inicial em `mapas_nacionais/inventario.csv`.
- **Em andamento:** nada rodando.
- **Pendências externas:** biblioteca Holdridge completa (3.0) em desenvolvimento em outro projeto
  (`~/Python/agrobiblioteca`, hoje na 1.2.0, sem faixas altitudinais); `refs/us.pdf` (Lugo et al. 1999) ainda não está em `refs/`.

## Próxima ação
1. Inventário dos mapas nacionais (plan.md §2.3): completar `mapas_nacionais/inventario.csv`, começando pela Costa Rica.
2. Prova de conceito na Costa Rica: p01 (CHELSA 1991–2020, recorte CRI) → p02 (normal) → p03 (GADM CRI) →
   classificação (provisória com a biblioteca 1.2.0 até a 3.0 chegar) → comparação com Bolaños & Watson (1993).

## Decisões
| Item | Decisão |
|---|---|
| D1 Domínio | México + América Central + América do Sul continental; sem Antilhas/ilhas oceânicas |
| D8 Nome | `holdridge_latam` |
| Prova de conceito | Costa Rica (`HOLDRIDGE_DOMINIO=CRI`, padrão do `config.py`) |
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
