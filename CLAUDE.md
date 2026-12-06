# holdridge_latam

Zonas de vida de Holdridge (classificação completa) da América Latina continental, 1 km, com validação contra
os mapas nacionais e mudanças observadas. Projeto da série ClimaTec (CL · AR · PY · BR).

## Ao iniciar ou retomar uma sessão
1. Leia `memoria_projeto.md` (seções "Estado atual" e "Próxima ação"). É a fonte da verdade sobre onde paramos.
2. Consulte `plan.md` só na seção relevante para a tarefa (é longo).
3. Confira `logs/` (último `*.log`) e se há processo rodando (`pgrep -fl processamento/`) antes de relançar algo.
4. Diga ao usuário em 2–3 linhas onde paramos e qual é a próxima ação; depois siga.

## Ao fechar uma etapa (ou antes de algo longo)
- Atualize "Estado atual", "Próxima ação" e o "Diário" (com data) em `memoria_projeto.md`.
- Processos longos: rodar em segundo plano com log em `logs/<etapa>_<data>.log` e scripts **retomáveis**
  (pular arquivos já baixados/gerados), para sobreviver a quedas.

## Convenções
- Textos, código e comentários em português; saídas do site em ES · PT · EN.
- Estrutura `processamento/pNN_*.py` + `executar_tudo.py`, como em `~/Python/chile_clima/climate_chile/processamento/`.
- **Arquivos pesados nunca ficam na máquina:** saídas vão ao GitHub Release via `processamento/release.py`
  (`temporario` → `publicar`, que apaga o local) e são lidas por `release.vsi(nome)` (`/vsicurl/`). Entradas remotas
  (CHELSA etc.) também por `/vsicurl/`, só a janela. Scripts checam `release.existe(nome)` para retomar.
- Domínio por variável de ambiente `HOLDRIDGE_DOMINIO` (`CRI` ou `LATAM`).
- Biblioteca: `agrometeorologiapy` (`~/Python/agrobiblioteca`). O Holdridge completo (3.0) é feito em outro projeto;
  aqui só se consome e se testa (plan.md §3.0).
