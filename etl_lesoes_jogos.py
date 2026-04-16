import pandas as pd
import numpy as np
import requests
import io
from sqlalchemy import create_engine

def extrair_dados_wiki():
    print("Iniciando extração da Wikipedia...")
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

    jogadores_config = [
        {
            "nome": "Fernando Torres",
            "url": "https://en.wikipedia.org/wiki/Fernando_Torres",
            "lesao": "Cirurgia Menisco (Abr 2010)",
            "temporada_antes": "2008-09",
            "temporada_depois_1": "2010-11",
            "temporada_depois_2": "2011-12"
        },
        {
            "nome": "Radamel Falcao",
            "url": "https://en.wikipedia.org/wiki/Radamel_Falcao",
            "lesao": "Ruptura LCA (Jan 2014)",
            "temporada_antes": "2012-13",
            "temporada_depois_1": "2014-15",
            "temporada_depois_2": "2015-16"
        },

        {
            "nome": "Memphis Depay",
            "url": "https://en.wikipedia.org/wiki/Memphis_Depay",
            "lesao": "Ruptura LCA (Dez 2019)",
            "temporada_antes": "2018-19",
            "temporada_depois_1": "2020-21",
            "temporada_depois_2": "2021-22"
        },
        {
            "nome": "Leroy Sané",
            "url": "https://en.wikipedia.org/wiki/Leroy_San%C3%A9",
            "lesao": "Ruptura LCA (Ago 2019)",
            "temporada_antes": "2018-19",
            "temporada_depois_1": "2020-21",
            "temporada_depois_2": "2021-22"
        }
    ]

    dados_finais = []

    for jog in jogadores_config:
        print(f"Buscando dados de: {jog['nome']}.")
        try:
            resposta = requests.get(jog['url'], headers=headers)
            tabelas = pd.read_html(io.StringIO(resposta.text))

            df_stats = None
            for tb in tabelas:
                if isinstance(tb.columns, pd.MultiIndex):
                    tb.columns = ['_'.join(str(c) for c in col).strip() for col in tb.columns]
                else:
                    tb.columns = [str(c) for c in tb.columns]

                colunas_str = " ".join(tb.columns)
                if "Season" in colunas_str and "Total" in colunas_str and "Apps" in colunas_str:
                    df_stats = tb
                    break

            if df_stats is not None:
                col_season = [c for c in df_stats.columns if "Season" in c][0]
                col_total_apps = [c for c in df_stats.columns if "Total" in c and "Apps" in c][0]
                col_total_goals = [c for c in df_stats.columns if "Total" in c and "Goals" in c][0]

                df_stats[col_season] = df_stats[col_season].astype(str).str.replace('–', '-').str.replace('—', '-')

                stats_antes = df_stats[df_stats[col_season].str.contains(jog['temporada_antes'], na=False)]
                stats_dep_1 = df_stats[df_stats[col_season].str.contains(jog['temporada_depois_1'], na=False)]
                stats_dep_2 = df_stats[df_stats[col_season].str.contains(jog['temporada_depois_2'], na=False)]

                def processar_metrica(df_filtrado, nome_coluna):
                    if df_filtrado.empty: return 0
                    total = 0
                    for val in df_filtrado[nome_coluna]:
                        val_str = str(val).replace('*', '').split('[')[0]
                        try:
                            total += int(val_str)
                        except ValueError:
                            pass
                    return total

                dados_finais.append({
                    'jogador': jog['nome'],
                    'lesao': jog['lesao'],
                    'temporada_antes': jog['temporada_antes'],
                    'jogos_antes': processar_metrica(stats_antes, col_total_apps),
                    'gols_antes': processar_metrica(stats_antes, col_total_goals),
                    'temporada_depois_1': jog['temporada_depois_1'],
                    'jogos_depois_1': processar_metrica(stats_dep_1, col_total_apps),
                    'gols_depois_1': processar_metrica(stats_dep_1, col_total_goals),
                    'temporada_depois_2': jog['temporada_depois_2'],
                    'jogos_depois_2': processar_metrica(stats_dep_2, col_total_apps),
                    'gols_depois_2': processar_metrica(stats_dep_2, col_total_goals)
                })
                print(f" Dados capturados!")
            else:
                print(f" Tabela não encontrada.")

        except Exception as e:
            print(f"  Erro: {e}")

    return pd.DataFrame(dados_finais)

def transformar_dados(df):
    print("\nAjustando dados")
    
    for col in ['jogos_antes', 'jogos_depois_1', 'jogos_depois_2']:
        df[col] = df[col].replace(0, np.nan)
    
    df['media_gols_antes'] = (df['gols_antes'] / df['jogos_antes']).fillna(0).round(2)
    df['media_gols_depois_1'] = (df['gols_depois_1'] / df['jogos_depois_1']).fillna(0).round(2)
    df['media_gols_depois_2'] = (df['gols_depois_2'] / df['jogos_depois_2']).fillna(0).round(2)
    
    df = df.fillna(0)
    return df

def carregar_dados(df):
    print("Iniciando PostgreSQL")
    engine = create_engine('postgresql://postgres:postgres@localhost:5432/bi_futebol')
    df.to_sql('desempenho_lesoes', engine, if_exists='replace', index=False)
    print("Dados enviados para o banco")

if __name__ == "__main__":
    dados_brutos = extrair_dados_wiki()
    if not dados_brutos.empty:
        carregar_dados(transformar_dados(dados_brutos))