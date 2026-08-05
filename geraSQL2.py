"""
Script para gerar SQL UPDATE do campo CODTABELA na tabela PESSOA
a partir de um arquivo Excel (.xlsx) - VERSÃO 2

O arquivo Excel deve conter as colunas:
  - CodPes      → usado no WHERE CODIGO = ...
  - CODTABELA   → usado no SET CODTABELA = ...
  - tabela      → nome da tabela (usado apenas para documentação no SQL)

Basta configurar as variáveis abaixo e rodar:
  python gerar_sql_update_v2.py
"""

import os
from datetime import date

try:
    import openpyxl
except ImportError:
    print("Erro: o módulo 'openpyxl' não está instalado.")
    print("Instale com: pip install openpyxl")
    exit(1)

# =====================================================
# CONFIGURAÇÃO - Altere aqui conforme necessário
# =====================================================

# Caminho ou nome do arquivo Excel de entrada
ARQUIVO_EXCEL = "CLIENTES PARA AJUSTE DE TABELA 02-07.xlsx"

# Nome do arquivo SQL de saída
ARQUIVO_SQL = "codtabela_MES07.sql"

# =====================================================

def gerar_sql() -> None:
    if not os.path.isfile(ARQUIVO_EXCEL):
        print(f"Erro: arquivo não encontrado: {ARQUIVO_EXCEL}")
        exit(1)

    nome_excel = os.path.basename(ARQUIVO_EXCEL)

    # Ler o Excel
    wb = openpyxl.load_workbook(ARQUIVO_EXCEL, data_only=True)
    ws = wb.active

    # Identificar colunas pelo cabeçalho
    headers = [cell.value for cell in ws[1]]

    try:
        codpes_idx = headers.index("CodPes")
    except ValueError:
        print(f"Erro: coluna 'CodPes' não encontrada. Colunas disponíveis: {headers}")
        exit(1)

    try:
        codtabela_idx = headers.index("CODTABELA")
    except ValueError:
        print(f"Erro: coluna 'CODTABELA' não encontrada. Colunas disponíveis: {headers}")
        exit(1)

    # Buscar coluna 'tabela' para documentação (opcional)
    try:
        tabela_nome_idx = headers.index("tabela")
    except ValueError:
        tabela_nome_idx = None

    # Gerar as linhas SQL
    linhas = [
        "-- =============================================================",
        "-- Script de Atualização do campo CODTABELA na tabela PESSOA",
        f"-- Baseado no arquivo: {nome_excel}",
        "-- Coluna de referência: CODTABELA",
        f"-- Data de geração: {date.today()}",
        "-- =============================================================",
        "",
        "BEGIN TRANSACTION;",
        "",
    ]

    count = 0
    registros_por_tabela = {}  # Para estatísticas
    
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row, values_only=True):
        codpes = row[codpes_idx]
        codtabela = row[codtabela_idx]
        
        if codpes is not None and codtabela is not None:
            # Obter nome da tabela para comentário (se disponível)
            tabela_nome = ""
            if tabela_nome_idx is not None and row[tabela_nome_idx]:
                tabela_nome = f" -- {row[tabela_nome_idx]}"
                # Contar para estatísticas
                if row[tabela_nome_idx] not in registros_por_tabela:
                    registros_por_tabela[row[tabela_nome_idx]] = 0
                registros_por_tabela[row[tabela_nome_idx]] += 1
            
            linhas.append(
                f"UPDATE PESSOA SET CODTABELA = {int(codtabela)} WHERE CODIGO = {int(codpes)};{tabela_nome}"
            )
            count += 1

    linhas.append("")
    linhas.append(f"-- Total de UPDATEs: {count}")
    linhas.append("")
    
    # Adicionar estatísticas por tabela
    if registros_por_tabela:
        linhas.append("-- Distribuição por tabela:")
        for tabela, qtd in sorted(registros_por_tabela.items()):
            linhas.append(f"--   {tabela}: {qtd} registros")
        linhas.append("")
    
    linhas.append("-- Se os resultados estiverem corretos, execute:")
    linhas.append("-- COMMIT TRANSACTION;")
    linhas.append("")
    linhas.append("-- Caso contrário, execute:")
    linhas.append("-- ROLLBACK TRANSACTION;")

    # Escrever o arquivo SQL
    with open(ARQUIVO_SQL, "w", encoding="utf-8") as f:
        f.write("\n".join(linhas) + "\n")

    print(f"Arquivo SQL gerado com sucesso: {ARQUIVO_SQL}")
    print(f"Total de UPDATEs: {count}")
    
    if registros_por_tabela:
        print("\nDistribuição por tabela:")
        for tabela, qtd in sorted(registros_por_tabela.items()):
            print(f"  {tabela}: {qtd} registros")


if __name__ == "__main__":
    gerar_sql()