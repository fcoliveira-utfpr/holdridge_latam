# Parecer da Revisão (rodada 2)

## Decisão

Revisão maior, restrita à nova pergunta Q3. As partes revistas após a rodada 1 (Q1 e Q2) não receberam bloqueio: todos os revisores reconhecem que a conclusão principal agora segue os resultados, que as frações de pontos são ponderadas, que a emenda entre produtos saiu e que a subida das faixas é apresentada como consequência da construção. Os dois problemas que bloqueiam estão na Q3. Primeiro, a concordância por janela móvel não separa a idade de um mapa nacional de um viés do mapa atual, porque a concordância em quantidade não é aditiva num viés constante; o próprio texto diz isso na §3.2, mas a §3.6, o resumo e a conclusão 6 leem a queda brasileira como idade. Segundo, a recomendação de recalcular as zonas de inventário apoia-se numa mudança sobretudo hídrica, que o artigo considera incerta, e não trata da consistência das séries de inventário. Ambos se resolvem com uma reanálise pequena e reescrita.

## Pontos fortes

- A pergunta geral (mudança térmica contra hídrica) está respondida, e a resposta é transferível: a parte robusta da mudança é térmica.
- A comparação entre níveis FAO e zonas IPCC mostra que o modo como um esquema traça seus limites decide quanto da mudança robusta ele registra.
- A comparação de 1990 a 2020 com todos os pares de janelas de 30 anos do CRU TS é a referência certa de variabilidade.
- Classificar cada janela só com a temperatura ou só com a precipitação separa bem os eixos.
- Os períodos de dados dos mapas brasileiro e argentino vêm das fontes, e os dois eixos argentinos são tratados com idades diferentes.
- As zonas IPCC foram calculadas com a árvore de decisão do Refinamento de 2019 e a errata, com as partes térmica e hídrica separadas.

## Alterações obrigatórias

Idade dos mapas nacionais

1. [§2.9; §3.6; Figura 9a,b; resumo; conclusão 6] A §2.9 afirma que o viés quente desloca o nível da concordância mas não sua variação entre janelas. Isso não vale para a soma dos mínimos: se o mapa atual é mais quente que o nacional, qualquer aquecimento reduz a concordância; se é mais frio, aumenta. A queda no Brasil e a alta na Colômbia são o que se espera do sinal do viés relativo, qualquer que seja a idade do mapa. Além disso, as janelas anteriores a 1990 quase não diferem em temperatura, então não podem datar um mapa. Calcule a concordância contra deslocamentos uniformes de temperatura do mapa de 1991-2020 e compare com as curvas por janela; reescreva a §2.9, a §3.6, o resumo e a conclusão 6 segundo o resultado.

Zonas de inventário

2. [§2.9; §3.6; §3.7; conclusão 6] A mudança de zona IPCC é três quartos hídrica, mas não foi testada contra a diferença entre produtos, como foi a mudança de Holdridge. Reporte a mudança com a anomalia de cada produto e a fração reproduzida pelos produtos sem pluviômetros em comum; recomende o recálculo junto com uma camada de consistência e reclassificação só onde os produtos concordam.
3. [§3.7; conclusão 6] Recalcular zonas num ciclo conflita com a consistência das séries de inventário: fatores padrão mudariam para terras sem mudança de uso, criando emissões ou remoções artificiais. Diga como as zonas recalculadas devem entrar no inventário (recalcular toda a série, ou sinalizar estratos em vez de trocar fatores) e nomeie os usuários e os países sem estimativa.
4. [§3.6] O texto diz que o Brasil teve a maior mudança de zona IPCC (9,6%), mas a Figura 9c mostra Venezuela e Bolívia acima, com intervalos que se sobrepõem. Corrija e retire classificações entre países quando os intervalos se sobrepõem.
5. [§3.6] Dê um exemplo numérico de quanto diferem os fatores padrão entre as zonas trocadas (por exemplo, tropical úmida e tropical seca).

Premissas e fontes

6. [§1] A afirmação de que os mapas nacionais foram feitos com dados de meados do século XX não vale para os mapas brasileiro e argentino, e há edições posteriores dos mapas da Colômbia e do Peru. Corrija e diga que edição de cada mapa foi comparada.
7. [§3.7] Os usos oficiais dos mapas de zonas de vida (classificação de terras, zoneamento ecológico) são citados sem fonte. Dê fontes ou restrinja a lista ao inventário.

## Alterações sugeridas

8. [Resumo] Divida a última frase dos resultados e inclua os resultados da Argentina e da Colômbia.
9. [§3.6; Figura 9] Calcule o nível I da FAO nos pontos ponderados, com intervalo, e diga na legenda de que estimador vem cada barra; leve os percentuais por país para a figura ou o material suplementar.
10. [§3.6] Restrinja a afirmação baseada em Harris (1973) à Costa Rica ou acrescente fontes.
11. [§2.9] A série só de precipitação não está livre do viés, que entra pela ETP; troque a expressão.
12. [§3.6; material suplementar] Mostre as séries só de temperatura e só de precipitação da Colômbia e o número de estações.
13. [§3.6] Generalize a comparação FAO/IPCC: o que um esquema registra depende de como seus limites térmicos e tropicais são traçados.
14. [§3.3; cabeçalho; parte final] Preencha ou retire os marcadores pendentes.
15. [Material suplementar] Liste as diferenças de método do mapa argentino além da regra de geada.
16. [§2.9; material suplementar] Cite o repositório de código com versão e dê a tabela hexágono para nível I.
17. [§2.9] Diga que o mapa padrão do IPCC não foi reproduzido e como seus dados diferem.
18. [Conclusão 6] Chame as zonas de Holdridge da FAO de propostas.

## Perguntas aos autores

- O bootstrap reamostra só os pontos ou também a tabela de áreas nacional?
- A janela que termina em 2020 é idêntica ao mapa por construção? Se for, diga isso na legenda da Figura 9.
- A seção do site (§2.8 e §3.8) precisa ficar no texto principal, ou pode ir para o material suplementar com uma frase na disponibilidade de dados?

## Apêndice

### Como a revisão foi feita

A revisão foi simulada por IA, com cinco papéis: revisor de adequação à revista, Revisor 1 (metodologia, dados climáticos), Revisor 2 (domínio, mapas nacionais de Holdridge), Revisor 3 (inventários de gases de efeito estufa) e advogado do diabo, seguidos de uma síntese editorial. Os critérios de cada papel, fixados sem ler o artigo, são os mesmos da rodada 1. Nesta rodada os cinco papéis rodaram em sequência na mesma sessão, de modo que os últimos puderam ver os relatórios anteriores; por isso as concordâncias entre revisores valem menos como evidência do que na rodada 1. Todos usaram a mesma família de modelo. Esta carta é para leitura; uma nova rodada usa o pacote de decisão.

### Limites desta revisão

A revisão é simulada por IA e não foi calibrada contra revisores humanos. Foram lidos o corpo do texto, as equações, as referências, o material suplementar nas partes ligadas à Q3 e as Figuras 3, 6, 9 e S2; as Figuras 1, 2, 4, 5, 7, 8 e S1 não mudaram desde a rodada 1 e não foram reabertas. A revista-alvo foi confirmada pelo autor, mas nenhuma lista de critérios da revista foi carregada.

### Resumo de cada revisor

- Revisor de adequação à revista: a pergunta térmica contra hídrica serve aos leitores; a Q3 precisa de uma mensagem geral mais clara, e a conclusão 6 exagera a §3.6.
- Revisor 1 (metodologia): Q1 e Q2 estão bem desenhadas; o desenho por janelas não separa idade do mapa e viés relativo, e a mudança hídrica das zonas IPCC não tem teste entre produtos.
- Revisor 2 (domínio): os mapas nacionais são tratados com mais justiça; a premissa sobre a idade dos mapas, a leitura de Harris (1973) e os usos oficiais pedem correção ou fontes.
- Revisor 3 (inventários): útil para quem compila inventários, mas a recomendação precisa tratar da consistência das séries, do tamanho da mudança dos fatores e dos usuários deixados de fora.
- Advogado do diabo: a Q3 mostra que o mapa atual é mais quente que o mapa brasileiro, não quão velho é o mapa; a recomendação de política apoia-se na componente hídrica.

### Verificações auxiliares

- Referências sugeridas: das três obras sugeridas, o mapa ecológico do Peru (INRENA, 1995) foi encontrado em índice; a memória do mapa da Colômbia (Espinal, 1977) e o capítulo de consistência de séries das diretrizes do IPCC de 2006 não foram encontrados por título, o que não indica que não existam.
- Afirmações dos revisores: um juiz separado conferiu 29 achados contra o manuscrito. Marcou 1 como contradito (o do Revisor 2 sobre a idade dos mapas nacionais), mas o trecho que citou trata do número de pontos por país e não da idade dos mapas, então a marcação parece não se aplicar. 11 achados não podem ser conferidos só pelo texto. O juiz recebeu acesso a arquivos para ler o pedido e gravar a resposta.
- Siglas: 31 siglas aparecem sem definição, entre elas CHELSA, ERA5, CRU, GPCC e GEDI; algumas são falsos positivos de marcadores em maiúsculas.
- Essas verificações não alteram a decisão nem as alterações pedidas.

### Correspondência dos itens

| Item | Referência no registro |
|------|------------|
| 1 | R1 |
| 2 | R2 |
| 3 | R3 |
| 4 | R4 |
| 5 | R5 |
| 6 | R6 |
| 7 | R7 |
| 8 | S1 |
| 9 | S2 |
| 10 | S3 |
| 11 | S4 |
| 12 | S5 |
| 13 | S6 |
| 14 | S7 |
| 15 | S8 |
| 16 | S9 |
| 17 | S10 |
| 18 | S11 |
