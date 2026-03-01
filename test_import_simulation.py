#!/usr/bin/env python3
"""Simulate import of NU_38253896_01FEV2026_28FEV2026.csv to check for issues."""

import sys
from csv_parser import parse_nu_format, detect_csv_format
from categorizer import apply_categorization, normalize_title

# Simulate the file path
file_path = "NU_38253896_01FEV2026_28FEV2026.csv"

print("=" * 80)
print("SIMULAÇÃO DE IMPORTAÇÃO DO ARQUIVO")
print("=" * 80)
print(f"\nArquivo: {file_path}\n")

# Check format detection
format_type = detect_csv_format(file_path)
print(f"Formato detectado: {format_type}")
print()

# Parse the file
transactions = parse_nu_format(file_path)

print(f"Total de transações encontradas: {len(transactions)}\n")
print("-" * 80)

# Analyze each transaction
for i, trans in enumerate(transactions, 1):
    print(f"\nTransação {i}:")
    print(f"  Data: {trans['date']}")
    print(f"  Título: {trans['title']}")
    print(f"  Valor: R$ {trans['amount']:.2f}")
    print(f"  É despesa? {trans['is_expense']} ({'Sim' if trans['is_expense'] == 1 else 'Não'})")
    print(f"  Identificador: {trans['identifier']}")
    print(f"  Arquivo origem: {trans['source_file']}")
    print(f"  Categoria: {trans.get('category', 'Não categorizada')}")
    print(f"  Subcategoria: {trans.get('subcategory', 'Não categorizada')}")

    # Show normalized title for categorization
    normalized = normalize_title(trans['title'])
    print(f"  Título normalizado (para categorização): {normalized}")

print("\n" + "=" * 80)
print("APLICAÇÃO DE CATEGORIZAÇÃO")
print("=" * 80)

# Apply categorization
transactions_categorized = apply_categorization(transactions.copy())

print("\nTransações após categorização:\n")
for i, trans in enumerate(transactions_categorized, 1):
    category = trans.get('category', 'Não categorizada')
    subcategory = trans.get('subcategory', 'Não categorizada')
    print(f"Transação {i}: {category} / {subcategory}")

print("\n" + "=" * 80)
print("ANÁLISE DE PROBLEMAS POTENCIAIS")
print("=" * 80)

# Check for potential issues
issues = []

# Check 1: Verify expense/income logic
print("\n1. Verificação de lógica de despesa/receita:")
for i, trans in enumerate(transactions, 1):
    title_lower = trans['title'].lower()
    is_expense = trans['is_expense'] == 1

    # Check if "Transferência Recebida" is correctly marked as income
    if 'transferência recebida' in title_lower:
        if is_expense:
            issues.append(f"Transação {i}: 'Transferência Recebida' marcada como despesa (deveria ser receita)")
        else:
            print(f"  ✓ Transação {i}: 'Transferência Recebida' corretamente marcada como receita")

    # Check if negative values (expenses) are correctly marked
    if 'transferência enviada' in title_lower or 'pagamento de fatura' in title_lower:
        if not is_expense:
            issues.append(f"Transação {i}: '{trans['title'][:50]}...' marcada como receita (deveria ser despesa)")
        else:
            print(f"  ✓ Transação {i}: Corretamente marcada como despesa")

# Check 2: Verify amounts are positive
print("\n2. Verificação de valores (devem ser positivos no banco):")
for i, trans in enumerate(transactions, 1):
    if trans['amount'] < 0:
        issues.append(f"Transação {i}: Valor negativo encontrado: {trans['amount']}")
    else:
        print(f"  ✓ Transação {i}: Valor positivo: R$ {trans['amount']:.2f}")

# Check 3: Check categorization
print("\n3. Verificação de categorização:")
uncategorized = [i for i, trans in enumerate(transactions_categorized, 1)
                 if not trans.get('category')]
if uncategorized:
    print(f"  ⚠ Transações sem categoria: {uncategorized}")
    for i in uncategorized:
        trans = transactions_categorized[i-1]
        print(f"    - Transação {i}: '{trans['title'][:60]}...'")
else:
    print("  ✓ Todas as transações foram categorizadas")

# Summary
print("\n" + "=" * 80)
print("RESUMO")
print("=" * 80)

total_expenses = sum(trans['amount'] for trans in transactions if trans['is_expense'] == 1)
total_income = sum(trans['amount'] for trans in transactions if trans['is_expense'] == 0)

print(f"\nTotal de despesas: R$ {total_expenses:.2f}")
print(f"Total de receitas: R$ {total_income:.2f}")
print(f"Saldo: R$ {total_income - total_expenses:.2f}")

if issues:
    print(f"\n⚠ PROBLEMAS ENCONTRADOS ({len(issues)}):")
    for issue in issues:
        print(f"  - {issue}")
else:
    print("\n✓ Nenhum problema encontrado na simulação!")

print("\n" + "=" * 80)
