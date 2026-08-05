"""
Script para gerar SQL UPDATE do campo CODTABELA na tabela PESSOA
a partir de um arquivo Excel (.xlsx).

O arquivo Excel deve conter as colunas:
  - CodPes      → usado no WHERE CODIGO = ...
  - TABELA NOVA → usado no SET CODTABELA = ...

Basta configurar as variáveis abaixo e rodar:
  python gerar_sql_update.py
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
ARQUIVO_SQL = "codtabela_mes07.sql"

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
        tabela_nova_idx = headers.index("TABELA NOVA")
    except ValueError:
        print(f"Erro: coluna 'TABELA NOVA' não encontrada. Colunas disponíveis: {headers}")
        exit(1)

    # Gerar as linhas SQL
    linhas = [
        "-- =============================================================",
        "-- Script de Atualização do campo CODTABELA na tabela PESSOA",
        f"-- Baseado no arquivo: {nome_excel}",
        "-- Coluna de referência: TABELA NOVA",
        f"-- Data de geração: {date.today()}",
        "-- =============================================================",
        "",
        "BEGIN TRANSACTION;",
        "",
    ]

    count = 0
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row, values_only=True):
        codpes = row[codpes_idx]
        tabela_nova = row[tabela_nova_idx]
        if codpes is not None and tabela_nova is not None:
            linhas.append(
                f"UPDATE PESSOA SET CODTABELA = {int(tabela_nova)} WHERE CODIGO = {int(codpes)};"
            )
            count += 1

    linhas.append("")
    linhas.append(f"-- Total de UPDATEs: {count}")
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


if __name__ == "__main__":
    gerar_sql()
