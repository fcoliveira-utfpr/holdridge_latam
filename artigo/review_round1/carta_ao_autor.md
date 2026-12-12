# Parecer da Revisão

## Decisão

Revisão maior. O mapa em si foi construído com cuidado e validado de forma aberta, e nenhum revisor apontou falha irreparável. Os problemas estão na análise de mudança e na forma como seus resultados são redigidos. A conclusão principal do resumo não corresponde aos resultados de atribuição e das normais móveis. Vários percentuais centrais vêm de uma amostra de pontos tratada como área, de um teste de consistência com produtos não independentes e de uma subida das faixas que em grande parte reproduz a anomalia imposta. A validação contra os mapas nacionais, que está no título, compara apenas áreas. Tudo isso se corrige com reanálise de dados que o projeto já tem e com reescrita, e uma nova rodada de revisão será necessária.

## Pontos fortes

- Primeiro mapa continental da classificação completa de Holdridge a 1 km, com regiões latitudinais e faixas altitudinais além dos hexágonos.
- Comparação com os mapas nacionais feitos com o mesmo sistema, algo original, e a constatação de que o mapa de 1961-1990 concorda melhor com eles.
- Separação entre mudança bruta (11,8%) e mudança consistente entre produtos (7,3%), que mostra com franqueza a incerteza dos dados observados.
- Análises de sensibilidade publicadas em vez de escondidas, como a regra de geada contra a linha de temperatura crítica (18% do domínio) e a biotemperatura mensal contra a horária nas estações.
- Teste de paridade entre as implementações em Python e no Earth Engine (100% em 10.000 pontos) e tendências com correção de Hamed-Rao e controle de FDR.
- Liberação aberta, com atlas em espanhol, português e inglês, resumos por unidade e um aplicativo no Earth Engine.

## Alterações obrigatórias

Conclusões e redação

1. [Resumo, conclusões principais; §3.3; §3.4; §4] A conclusão principal diz que a mudança ocorre sobretudo nos limites de umidade nas terras baixas e já supera a variabilidade do início do século XX. Os resultados mostram que só a componente térmica supera aquela variabilidade e que o próprio texto chama a mudança atual de térmica. Reescreva a conclusão em torno do sinal térmico, com a mudança de umidade descrita como em grande parte resultante do aumento da ETP com o aquecimento.
2. [Título; Resumo; §3.3; §3.6; §4] O texto apresenta a troca de classe bioclimática como deslocamento ecológico das zonas de vida, sem evidência de vegetação. Use termos como classe bioclimática ou clima da zona de vida e diga que a vegetação pode atrasar ou não acompanhar a classe.
3. [Resumo, objetivo; §1] O artigo parte de lacunas regionais e de hipóteses com limiares regionais. Reformule o objetivo em torno de uma ou duas perguntas gerais, com a América Latina como caso de teste, como a parte térmica e hídrica da mudança observada e quanto dela resiste à incerteza dos dados.
4. [§1; §3.3] A contribuição em relação ao estudo global a 1 km de Elsen et al. (2022) é afirmada, não demonstrada. Compare em números a mudança deste trabalho com o recorte latino-americano daquele estudo e posicione o artigo diante dos estudos de mudança de classes climáticas.

Análise de mudança

5. [§2.4; §3.4; Figura 7] As normais móveis usam o CRU TS até 1957 e o TerraClimate depois, de modo que a diferença de cerca de 15% nas janelas antigas mistura variabilidade e troca de produto. Rode a série inteira só com o CRU TS (e só com o TerraClimate após 1958), meça a diferença entre os produtos de 1958 a 1990 como piso de ruído e expresse a variabilidade antiga como dispersão de diferenças entre janelas.
6. [§2.5; §3.3 a §3.5; Figura 7] Os resultados da amostra de 10.000 pontos, que concentra pontos nas bordas das zonas, aparecem como percentuais de área. A curva da janela que termina em 2020 marca cerca de 17 a 18%, e não os 11,8% do mapa. Pondere cada ponto pelo inverso da probabilidade de amostragem do estrato, dê intervalos por bootstrap e confira se a janela de 2020 reproduz os 11,8%.
7. [§2.5; §3.5] O teste com três produtos trata como independentes o TerraClimate e o CRU TS, mas as anomalias do TerraClimate derivam do CRU TS. Declare essa dependência, acrescente uma fonte independente de precipitação e de temperatura e informe a consistência por par de produtos.
8. [§2.5; §3.3; Figura 5] A subida das faixas concorda com o aquecimento dividido pelo gradiente térmico em grande parte por construção da normal de 1961-1990. Apresente-a como consequência do campo de anomalias. Estime a altitude dos limites diretamente, informe quantos blocos há em cada faixa de latitude, inclua a dispersão entre produtos nos intervalos e explique o valor maior no México.
9. [§2.6, V9; §3.1; §3.2] No Monte Carlo, as áreas do mapa ficam fora do próprio intervalo de 95% em T7, T6, perúmido e úmido, provavelmente porque a perturbação de ln P não preserva a média. Use uma perturbação que preserve a média, separe o viés da dispersão, justifique a estrutura espacial do campo de ln P e só então dê os intervalos ao lado das áreas principais.

Validação e regras de classificação

10. [§2.6, V5; §3.2; título] A concordância com os mapas nacionais é a soma dos mínimos de duas distribuições de área. Ela não testa localização e não tem linha de base, e os países andinos ficam de fora. Calcule a concordância de um mapa nulo ou de referência. Obtenha ao menos um mapa nacional (Costa Rica ou Peru) para medir concordância espacial, com a separação entre quantidade e alocação. Mantenha o termo concordância de quantidade no título, no resumo e na conclusão 2, e publique a tabela de correspondência das legendas.
11. [§2.3; §3.1; §3.2] A regra de 0,5 dia de geada por ano decide 18% do mapa e não é justificada diante da linha de temperatura crítica, e o mapa argentino concorda melhor com a linha. Justifique o critério com fontes, mostre a concordância com todos os mapas nacionais sob as duas regras e publique as duas variantes ou defenda a escolha.
12. [§2.6, V6; §3.2] Os valores de ε² da validação funcional não mostram que as zonas acrescentam informação além das variáveis climáticas que as definem. Compare com Köppen-Geiger a 1 km, com ecorregiões e com classes de BT e P em número igual de classes.
13. [§3.3; §3.6] A subida das faixas não é comparada com subidas observadas de árvores, linhas de árvores ou vegetação nos Andes, nem se discutem as implicações bióticas. Acrescente essa comparação e discuta o atraso da vegetação.

Figuras, produtos e uso

14. [Figura 8; §3.5] A legenda da Figura 8 promete atribuição e consistência, mas o arquivo mostra a rosa de direções, os vetores e o tempo até o próximo limite. Nenhuma figura mostra a atribuição nem a consistência entre produtos. Monte a figura prometida ou corrija a legenda e acrescente um painel para o §3.5.
15. [Disponibilidade de dados; Figura 4] As camadas de incerteza (probabilidade do Monte Carlo, máscara de consistência e estabilidade interanual) não estão listadas, e não há orientação sobre escala de uso. Publique essas camadas, inclua um parágrafo de uso pretendido e limites e marque a mudança consistente na Figura 4.
16. [§3.2; §3.6; Figuras 1 e 4] Cerrado, Chaco e Llanos recebem nomes de florestas, e a transição de floresta seca para úmida (250.000 km²) pode ser lida como apoio ao plantio de árvores em biomas campestres. Informe a fração do mapa e da mudança em biomas de savana e campo, marque-a nos mapas e acrescente a ressalva com a literatura de savanas.

## Alterações sugeridas

17. [§2.5; §3.3; legenda da Figura 4] A categoria de troca entre região e faixa aparece na Figura 4 e não é definida. Defina-a, informe a área de troca de rótulo e a área próxima ao limite cruzado e explique as linhas de limiar na legenda.
18. [Figura 3] A Figura 3 ainda são três arquivos soltos, e a matriz de variantes mistura sensibilidade com validação. Monte uma figura única de validação e leve a matriz para o material suplementar.
19. [§4] A conclusão 2 transforma a probabilidade média de 0,64 em estabilidade em 64% da área. Reescreva como probabilidade média ou informe a área com probabilidade de pelo menos 0,5.
20. [§3.1] As frações das faixas não fecham, porque a Figura 2 soma 11,2% para as faixas de montano baixo a nival e o texto diz 13,2%. Corrija e confira todas as frações de área contra as figuras.
21. [§2.5; §3.3] As categorias de mudança são exclusivas no §2.5 e se sobrepõem no §3.3. Alinhe a definição e o relato.
22. [§2.6, V9] Os mapas de probabilidade e entropia do Monte Carlo têm faixas diagonais sobre o Paraguai, o sul do Brasil e o norte da Argentina. Corrija o gerador de campos aleatórios e refaça as estatísticas.
23. [§2.6; §3] Há análises demais para um só artigo, e o texto fala em seis linhas de validação enquanto numera de V1 a V10. Leve para o material suplementar o que não responde à pergunta reformulada e renumere as linhas.
24. [§3.3] A comparação com Loarie et al. (2009) trata como clima presente uma estimativa projetada e usa outra resolução. Informe período e cenário ou compare com velocidades observadas na mesma resolução, e retire o marcador pendente.
25. [§2.3] O limiar de 0,5 dia de geada é atribuído a Lugo et al. (1999) sem página. Dê a página ou declare o limiar como escolha operacional.
26. [§2.6; Referências] O mapa nacional do Brasil usado na V5 não é citado. Cite a fonte ou retire o Brasil da V5.
27. [§1; §2.4] Faltam a literatura de mudança de classes climáticas, a origem do conceito de tempo de emergência e as velocidades observadas. Acrescente-as.
28. [§2.4] O piso de 10 mm e o corte da eq. 4 não foram testados, e não se diz de onde vem a temperatura mínima de 1961-1990. Informe a fração de mudança com pisos de 1, 10 e 30 mm e sem corte, e declare a fonte.
29. [§2.3] A acurácia de 89,7% da validação cruzada da geada não tem linha de base. Informe a prevalência das classes e a acurácia balanceada ou o kappa.
30. [§3.4] As tendências usam só o TerraClimate, e o teste de Pettitt é aplicado a uma série com tendência. Repita as tendências com o ERA5-Land e aplique o Pettitt à série sem tendência, ou retire a afirmação sobre pontos de mudança.
31. [§1; §3.6] Não se diz quem são os usuários, para que servem os mapas e quais regiões ficam pouco validadas. Acrescente esse parágrafo.
32. [Figura 3, painel funcional] Algumas medianas por província parecem vir de poucos sítios, como o ponto subtropical de produtividade na província 2. Mostre o n de cada ponto e omita medianas abaixo de um limite declarado.
33. [Cabeçalho; Referências] O tipo de artigo está indefinido e restam marcadores entre colchetes. Escolha o tipo e resolva todos os marcadores.

## Perguntas aos autores

- Qual pergunta geral um leitor de fora da América Latina deve levar do artigo?
- Como a mudança bruta e a consistente se comparam com o recorte latino-americano de Elsen et al. (2022)?
- As frações de atribuição e de consistência são ponderadas por área?
- A diferença delta da temperatura mínima de 1961-1990 vem do TerraClimate?
- Quantos blocos de 0,5° caem numa faixa típica de 1° de latitude nos Andes?
- Dos 250.000 km² que passaram de floresta seca a úmida, que parte está em biomas de savana ou campo e que parte é hoje agricultura?
- Quais produtos de incerteza serão publicados como raster, e em que resolução?
- Como foram harmonizadas as unidades das legendas nacionais que abrangem dois hexágonos ou usam nomes locais?
- Qual a fonte e o período climático das áreas de referência do Brasil?
- Quanto do viés quente de 0,77 °C acima de 24 °C está nas terras baixas equatoriais, onde a correção da eq. 1 se anula?
- O advogado do diabo pede ainda resposta a três pontos que só ele levantou. O primeiro é que a H1 é dada como apoiada pelos 11,8% brutos, embora a mudança consistente (7,3%) fique abaixo do limiar de 10%. O segundo é que a melhor concordância do mapa de 1961-1990 também aparece na variante T −0,5 °C, e por isso não distingue dados antigos de um viés quente. O terceiro é que as frações por país (Guatemala, Paraguai) não informam quantos pontos têm nem seus intervalos.

## Apêndice

### Como a revisão foi feita

A revisão foi simulada por IA, com cinco papéis separados: revisor de adequação à revista, Revisor 1 (metodologia), Revisor 2 (domínio), Revisor 3 (transdisciplinar e aplicado) e advogado do diabo, seguidos de uma síntese editorial. Cada papel rodou num contexto próprio, sem ver os relatórios dos outros, e se comprometeu com seus critérios antes de ler o artigo. Todos usaram a mesma família de modelo, então a separação de papéis não elimina o risco de erros correlacionados. Esta carta é para leitura; uma nova rodada de revisão ou o treinador de revisão usam o pacote de decisão, não esta carta.

### Limites desta revisão

A revisão é simulada por IA e não foi calibrada contra revisores humanos. Foram lidos o corpo do texto, as equações, as referências e as figuras 1 a 8, estas a partir dos arquivos de imagem listados no manuscrito. As Figuras 3 e 8 ainda são provisórias. A revista-alvo (Global Ecology and Biogeography) foi confirmada pelo autor, mas nenhuma lista de critérios da revista foi carregada, então a revisão não afirma que o artigo cumpre os critérios formais da revista.

### Resumo de cada revisor

- Revisor de adequação à revista: produto novo e validação original contra mapas nacionais, mas a pergunta geral e a novidade diante do estudo global a 1 km não estão demonstradas para os leitores da revista.
- Revisor 1 (metodologia): a cadeia do mapa é reproduzível, mas vários resultados de mudança dependem de produtos não independentes, de uma emenda entre produtos, de frações de pontos não ponderadas, de um modelo de erro enviesado e de uma verificação quase circular da subida das faixas.
- Revisor 2 (domínio): a implementação de Holdridge é cuidadosa, mas a troca de classe climática é redigida como deslocamento ecológico, a subida das faixas não é comparada com observações e a regra de geada e a validação por áreas não estão justificadas.
- Revisor 3 (transdisciplinar e aplicado): os produtos estão perto de servir às agências, mas faltam camadas de incerteza, orientação de uso, a ressalva das savanas e uma comparação de referência para a validação funcional.
- Advogado do diabo: o resultado firme é um sinal térmico, e a conclusão principal atribui à componente de umidade um excesso sobre a variabilidade do início do século que essa componente não tem.

### Verificações auxiliares

- Referências sugeridas: as 15 obras sugeridas pelos Revisores 2 e 3 foram encontradas em índices bibliográficos, o que não confirma que apoiem a recomendação nem que autores e ano estejam certos.
- Afirmações dos revisores: um juiz separado conferiu 51 achados contra o manuscrito. Marcou 1 como contradito (a legenda da Figura 3 não promete a validação contra estações, como dizia o revisor de adequação), e 25 não podem ser conferidos só pelo texto. O juiz recebeu acesso de leitura ao arquivo do prompt em vez de recebê-lo no próprio pedido.
- Siglas: 32 siglas aparecem sem definição no texto (36 ocorrências contando o resumo; algumas são falsos positivos de marcadores em maiúsculas), entre elas CHELSA, CRU TS, ERA5, PET, BT, FDR e GEDI.
- Essas verificações não alteram a decisão nem as alterações pedidas.

### Correspondência dos itens

| Item | Referência no registro |
|------|------------|
| 1 | R1 |
| 2 | R8 |
| 3 | R12 |
| 4 | R11 |
| 5 | R2 |
| 6 | R3 |
| 7 | R4 |
| 8 | R5 |
| 9 | R10 |
| 10 | R7 |
| 11 | R13 |
| 12 | R16 |
| 13 | R6 |
| 14 | R9 |
| 15 | R14 |
| 16 | R15 |
| 17 | S1 |
| 18 | S2 |
| 19 | S3 |
| 20 | S4 |
| 21 | S5 |
| 22 | S6 |
| 23 | S7 |
| 24 | S8 |
| 25 | S9 |
| 26 | S10 |
| 27 | S11 |
| 28 | S12 |
| 29 | S13 |
| 30 | S14 |
| 31 | S15 |
| 32 | S16 |
| 33 | S17 |
