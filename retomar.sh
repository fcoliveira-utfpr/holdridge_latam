#!/bin/bash
# Retomar o projeto depois de uma queda ou desligamento.
#   ./retomar.sh      mostra onde paramos (estado, próxima ação, logs, processos, git)
#   ./retomar.sh -c   idem e abre o Claude Code já retomando o projeto
cd "$(dirname "$0")" || exit 1

linha() { printf '%*s\n' 70 '' | tr ' ' '-'; }

echo "== holdridge_latam — $(date '+%Y-%m-%d %H:%M')"; linha
# Estado atual + Próxima ação (até a seção Decisões)
awk '/^## Estado atual/{p=1} /^## Decisões/{p=0} p' memoria_projeto.md
linha
echo "Última entrada do diário:"
awk '/^### /{buf=""} {buf=buf $0 "\n"} END{printf "%s", buf}' memoria_projeto.md | head -20
linha
echo "Processos do projeto rodando:"
pgrep -fl "holdridge_latam|processamento/p[0-9]" | grep -v retomar || echo "  nenhum"
linha
echo "Logs mais recentes:"
ultimo=$(ls -t logs/*.log 2>/dev/null | head -1)
if [ -n "$ultimo" ]; then
  ls -lt logs/*.log | head -5
  echo "  … fim de $ultimo:"; tail -5 "$ultimo" | sed 's/^/    /'
else
  echo "  nenhum"
fi
linha
if [ -d .git ]; then
  echo "Git:"; git status --short | head -15; git log --oneline -3 2>/dev/null
fi

if [ "$1" = "-c" ]; then
  exec claude "Retome o projeto: leia memoria_projeto.md (Estado atual e Próxima ação), confira logs/ e processos, resuma onde paramos e siga com a próxima ação."
fi
