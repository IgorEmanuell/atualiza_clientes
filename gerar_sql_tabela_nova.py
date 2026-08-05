"""
Script para gerar SQL UPDATE do campo CODTABELA na tabela PESSOA
a partir do arquivo: CLIENTES PARA AJUSTE DE TABELA 02-07.xlsx

O arquivo Excel deve conter as colunas:
  - CÓDIGO CLIENTE → usado no WHERE CODIGO = ...
  - NOME CLIENTE   → usado como comentário em cada UPDATE
  - TABELA NOVA    → usado no SET CODTABELA = ...

Basta configurar as variáveis abaixo e rodar:
  python gerar_sql_tabela_nova.py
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
ARQUIVO_SQL = "codtabela_ajuste_tabela_02_07_novo.sql"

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
        cod_cliente_idx = headers.index("CÓDIGO CLIENTE")
    except ValueError:
        print(f"Erro: coluna 'CÓDIGO CLIENTE' não encontrada. Colunas disponíveis: {headers}")
        exit(1)

    try:
        nome_cliente_idx = headers.index("NOME CLIENTE")
    except ValueError:
        print(f"Erro: coluna 'NOME CLIENTE' não encontrada. Colunas disponíveis: {headers}")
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
        "-- Colunas: CÓDIGO CLIENTE, NOME CLIENTE, TABELA NOVA",
        f"-- Data de geração: {date.today()}",
        "-- =============================================================",
        "",
        "BEGIN TRANSACTION;",
        "",
    ]

    count = 0
    registros_por_tabela = {}  # Para estatísticas

    for row in ws.iter_rows(min_row=2, max_row=ws.max_row, values_only=True):
        cod_cliente = row[cod_cliente_idx]
        nome_cliente = row[nome_cliente_idx]
        tabela_nova = row[tabela_nova_idx]

        if cod_cliente is not None and tabela_nova is not None:
            # Comentário com o nome do cliente para rastreabilidade
            comentario = f" -- {nome_cliente}" if nome_cliente else ""

            linhas.append(
                f"UPDATE PESSOA SET CODTABELA = {int(tabela_nova)} "
                f"WHERE CODIGO = {int(cod_cliente)};{comentario}"
            )
            count += 1

            # Estatísticas por tabela nova
            tabela_key = int(tabela_nova)
            if tabela_key not in registros_por_tabela:
                registros_por_tabela[tabela_key] = 0
            registros_por_tabela[tabela_key] += 1

    linhas.append("")
    linhas.append(f"-- Total de UPDATEs: {count}")
    linhas.append("")

    # Adicionar estatísticas por tabela
    if registros_por_tabela:
        linhas.append("-- Distribuição por TABELA NOVA:")
        for tabela, qtd in sorted(registros_por_tabela.items()):
            linhas.append(f"--   Tabela {tabela}: {qtd} registros")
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
        print("\nDistribuição por TABELA NOVA:")
        for tabela, qtd in sorted(registros_por_tabela.items()):
            print(f"  Tabela {tabela}: {qtd} registros")


if __name__ == "__main__":
    gerar_sql()
