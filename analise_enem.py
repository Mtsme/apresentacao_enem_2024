import pandas as pd
from sqlalchemy import create_engine
import matplotlib.pyplot as plt
import seaborn as sns
from loguru import logger

# Configurações de conexão fornecidas
usuario = 'data_iesb'
senha = 'iesb'
host = 'bigdata.dataiesb.com'
banco = 'iesb'
porta = '5432'

# Criando a conexão
conn_string = f'postgresql://{usuario}:{senha}@{host}:{porta}/{banco}'
engine = create_engine(conn_string)

print("Conectando ao banco de dados BigData-IESB...")

try:
    # Carregando apenas o necessário da tabela ed_enem_2024_resultados
    query = """
    SELECT nome_uf_prova, tp_lingua, nota_mt_matematica, nota_lc_linguagens_e_codigos 
    FROM ed_enem_2024_resultados
    """
    df = pd.read_sql(query, engine)
    logger.success("Dados carregados com sucesso!\n")

    # --- Distribuições de Frequência ---
    print("--- Frequência por UF ---")
    logger.info(f'\n{df['nome_uf_prova'].value_counts()}')
    
    print("\n--- Frequência por Língua (0: Inglês, 1: Espanhol) ---")
    logger.info(f'\n{df['tp_lingua'].value_counts()}')

    # --- Estatísticas Descritivas ---
    print("\n--- Resumo Estatístico das Notas ---")
    logger.info(f'\n{df[['nota_mt_matematica', 'nota_lc_linguagens_e_codigos']].describe()}')

    # --- Visualização Gráfica ---
    sns.set_theme(style="whitegrid")
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))

    # Histogramas
    sns.histplot(df['nota_mt_matematica'].dropna(), kde=True, ax=axes[0, 0], color='#3498db')
    axes[0, 0].set_title('Distribuição: Nota de Matemática')

    sns.histplot(df['nota_lc_linguagens_e_codigos'].dropna(), kde=True, ax=axes[0, 1], color='#e74c3c')
    axes[0, 1].set_title('Distribuição: Nota de Linguagens')

    # Boxplots
    sns.boxplot(x=df['nota_mt_matematica'], ax=axes[1, 0], color='#3498db')
    axes[1, 0].set_title('Boxplot: Matemática')

    sns.boxplot(x=df['nota_lc_linguagens_e_codigos'], ax=axes[1, 1], color='#e74c3c')
    axes[1, 1].set_title('Boxplot: Linguagens')

    plt.tight_layout()
    plt.show()

except Exception as e:
    logger.error(f"Ocorreu um erro durante a execução: {e}")

finally:
    engine.dispose()