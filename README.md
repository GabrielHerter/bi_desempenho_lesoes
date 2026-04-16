# bi_desempenho_lesoes

BI Esportivo: A Trajetória da Recuperação Pós-Lesão

Sobre o Projeto

Lesões graves, como a ruptura do Ligamento Cruzado Anterior (LCA), são os maiores fantasmas na carreira de atletas de alto rendimento. Mas qual é o real impacto estatístico dessas lesões? O jogador volta a atuar com a mesma frequência? A sua eficiência técnica cai?

Este projeto de Business Intelligence (BI) tem como objetivo extrair, tratar e visualizar a trajetória de desempenho de jogadores de futebol de elite antes e depois de lesões severas. O foco da análise longitudinal é observar não apenas o ano de retorno do atleta, mas também o ano de consolidação (2 anos pós-lesão), medindo a sua Disponibilidade Física (volume de jogos) e sua Eficiência Técnica (média de gols por jogo).

O que ele faz

Pipeline ETL Automatizado: Raspagem de dados estruturados diretamente da Wikipedia utilizando Python, sem necessidade de chaves de API.

Limpeza e Transformação: Conversão de tabelas HTML complexas (com cabeçalhos duplos e notas de rodapé) em dados numéricos limpos usando Pandas.

Armazenamento em Data Warehouse: Carga automatizada dos dados transformados em um banco de dados relacional PostgreSQL.

Dashboard Interativo: Uma interface gráfica construída com Streamlit e Plotly para visualização da linha do tempo da carreira dos atletas.

Arquitetura e Tecnologias

Linguagem: Python
Extração (Scraping): requests, io
Transformação (Tratamento): pandas, numpy
Carga (Banco de Dados): PostgreSQL, sqlalchemy, psycopg2-binary
Visualização (BI): streamlit, plotly

Passo a Passo de Como Executar

Crie um banco de dados no PostgreSQL chamado bi_futebol

- CREATE DATABASE bi_futebol;

Baixe o zip do projeto e instale as dependencias

- pip install pandas numpy requests sqlalchemy psycopg2-binary streamlit plotly lxml html5lib

Com o banco criado e os arquivos salvos abra o terminal na pasta do projeto e execute na ordem:

- python etl_lesoes_jogos.py

- python -m streamlit run dashboard_lesoes.py

Uma aba no navegador padrão será aberta com dashboard com os dados do banco.