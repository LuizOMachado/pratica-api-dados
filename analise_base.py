import pandas as pd

# Carrega o CSV na memória usando a tabela de caracteres europeia
df = pd.read_csv("data.csv", encoding="latin1")

# Mostra a quantidade de (linhas, colunas)
print("Tamanho da base:", df.shape)

# Exibe as 5 primeiras linhas para conferir se as colunas alinharam corretamente
print(df.head())

# Mostra o tipo de cada coluna e quantos registros preenchidos existem
print("\n--- INFORMAÇÕES GERAIS ---")
df.info() 

# Conta exatamente quantos valores vazios existem por coluna
print("\n--- VALORES NULOS ---")
print(df.isnull().sum())

# Gera contagem, média, desvio padrão, mínimo, quartis e máximo das colunas numéricas
print("\n--- ESTATÍSTICAS ---")
print(df.describe())

# Filtra apenas as linhas onde Quantity é menor que zero
negativos = df[df["Quantity"] < 0]
print("\n--- EXEMPLOS DE QUANTIDADE NEGATIVA ---")
print(negativos[["InvoiceNo", "Description", "Quantity", "UnitPrice"]].head(5))

# Filtra apenas as linhas onde UnitPrice é zero ou negativo
sem_preco = df[df["UnitPrice"] <= 0]
print("\n--- PREÇOS ZERADO OU NEGATIVO ---")
print(sem_preco[["InvoiceNo", "Description", "Quantity", "UnitPrice"]].head(5))

# Multiplica a coluna Quantity pela UnitPrice e cria uma nova coluna no DataFrame
df["TotalPrice"] = df["Quantity"] * df["UnitPrice"]

print("\n--- CONFERÊNCIA DO VALOR TOTAL ---")
print(df[["Quantity", "UnitPrice", "TotalPrice"]].head())

# Mantém apenas vendas reais (quantidade maior que 0 E preço maior que 0)
df_limpo = df[(df["Quantity"] > 0) & (df["UnitPrice"] > 0)].copy()

print(f"\nLinhas originais: {len(df)} | Linhas após limpeza: {len(df_limpo)}")