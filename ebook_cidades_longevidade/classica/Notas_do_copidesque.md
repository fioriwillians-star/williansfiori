# Notas do copidesque: Cidades da Longevidade (versão clássica, primeira versão)

Texto-base: documento "Cidades da Longevidade: O Novo Pacto entre Urbanismo, Saúde e Sociedade" (Google Drive).
Formato: A5, 35 páginas, só miolo (sem capa), assinatura "Will", paleta A (azul #0B2A4A, laranja #F26B21, off-white #F7F4EE).

## O que foi alterado
1. Aspas retas trocadas por aspas curvas.
2. Parágrafos colados no original (ponto final sem espaço, como "...cidadãos.Essa ineficiência") foram separados.
3. Títulos em caixa de frase, mantendo siglas e nomes (CEP, DNA, Medellín, Observatório de Saúde Urbana).
4. Travessões trocados: "sarcopenia social" (vírgula) e a frase das práticas intergeracionais (vírgulas).
5. Itálico em termos estrangeiros: scorecard, co-housing, Walking Football.
6. "Co-housing" passou para minúscula no corpo do texto, dentro de parênteses.
7. Espaço não separável após palavras de uma letra e hifenização suave em português.
8. As listas do original viraram elementos gráficos com o mesmo conteúdo: três pilares (seção 2), faixas do índice (seção 5).
9. Frases de abertura de seção e citações de destaque são trechos literais do texto, sem atribuição.

## Elementos acrescentados (sem conteúdo novo)
- Ilustrações geométricas vetoriais, uma por seção.
- Gráfico de pesos das 7 dimensões e escala 0 a 100 do índice (só valores do texto, com título, unidade e fonte).
- Quadro de números da seção 4 (66 milhões, 62 milhões, 20%, 80,3%), todos citados no texto.
- Anexo com linha do tempo e roadmap: marcos das atas de reunião; roadmap a partir da estrutura do texto.
- Páginas de "Notas" pontilhadas, usadas apenas para manter as aberturas em página ímpar.

## Decisões em aberto (não alterei, precisam de fonte ou confirmação do autor)
1. "11ª economia do mundo" e "metade da população carece de saneamento básico": sem fonte e sem ano.
2. "780 mil jovens por ano" e "quase 9 milhões de jovens que não trabalham nem estudam": sem fonte.
3. "40 a 50 autópsias diárias" e "96 distritos de São Paulo": sem fonte; o "Professor Saldiva" aparece sem nome completo e sem referência ao estudo.
4. "Em uma década a Europa levou um século": comparação sem fonte e sem ano.
5. "66 milhões de idosos até 2050" e "62 milhões de consumidores acima de 50 anos": conferir fontes e definição de idoso.
6. "20% das mortes em países desenvolvidos" atribuídas ao isolamento: sem fonte.
7. "80,3% dos idosos brasileiros possuem celular": sem fonte e sem ano.
8. Pesos do Índice de Longevidade Territorial somam 100% (20+15+15+15+15+15+10), conferido. As faixas 0 a 39, 40 a 54, 55 a 69, 70 a 84 e 85 a 100 foram mantidas como no texto.
9. O texto cita "catástrofes recentes no Rio Grande do Sul" sem data nem referência.
10. Linha do tempo: o seminário técnico híbrido estava agendado para 01/12/2026 nas atas. Confirmar se ocorreu antes de publicar.
11. Linha do tempo: confirmar com a Paula Gobi quais marcos podem ser públicos.
12. Assinatura: está "Will". Confirmar se deve constar nome completo, Insper ou CEP Lab como autoria.
13. Rótulo "Insper Longevidade | CEP Lab" na folha de rosto foi incluído por contexto; confirmar uso institucional e logos.
14. Fontes tipográficas: Crimson e Anton indisponíveis no ambiente; usadas Liberation Serif e Inter.

## Atualização v2 (imagens)
- Entraram 5 imagens geradas por IA, na página anterior à abertura das seções 2, 3, 4, 6 e 7 (destino próximo, praça à noite, isolamento, agente de saúde, co-housing). Legendas são trechos literais do texto, com a nota "Imagem ilustrativa gerada por IA".
- As seções 1, 5 e 8 seguem com ilustração geométrica até chegarem as imagens correspondentes (03, 13 e 22 da lista de prompts).
- Resolução das imagens: 1536 x 1024 px, cerca de 260 dpi na largura da página A5. Suficiente para tela; para gráfica, gerar em tamanho maior.
- Cores e tipografia estão concentradas no bloco TEMA do build.py, prontas para trocar pela identidade do Insper.

## Atualização v3 (19 imagens)
- Capa com a imagem aérea de São Paulo (01) e a rolagem do título; a capa conta como página 1.
- Aberturas com foto: seção 1 (conjuntos habitacionais), 2 (díptico rua arborizada e rua sem árvores), 3 (Medellín), 4 (isolamento), 6 (ilha de calor), 7 (co-housing) e 8 (Laboratório Vivo). A seção 5 mantém ilustração geométrica.
- Imagens dentro do texto: calçada interrompida (seção 2), praça (3), agente de saúde (6), idoso e celular (7), letramento digital (7).
- Tríptico Casa, Percurso e Destino (seção 2), página de fecho com a imagem da cidade que acolhe (seção 8) e a frase final do texto.
- Imagens 02 (capa da versão visual), e as demais não usadas, ficam em img/ para a versão curta e visual.
- Todas as legendas são trechos literais do texto ou rótulos do próprio conteúdo, com a nota "Imagem ilustrativa gerada por IA". Colofão no anexo informa que as imagens são geradas por IA.

## Pontos de atenção nas imagens
1. 08b (rua sem árvores): aparece um emblema de marca no carro prata e uma placa; vale regerar sem marca ou desfocar.
2. Resolução: a maioria tem 1536 x 1024 px; a capa tem 1024 x 1536 px (cerca de 175 dpi em A5). Bom para tela, fraco para gráfica.
3. A imagem 19 do tríptico foi recortada em faixa horizontal (cerca de 2,1:1); verifique rostos nos cortes.
4. Páginas de "Notas" pontilhadas entram apenas para manter as aberturas em página ímpar (cerca de oito).
