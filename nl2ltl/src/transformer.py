import os
import re
from openpyxl import load_workbook, Workbook
import sys
from spot_eq import *
import pandas as pd

OPERATOR_ARITY = {
    '!': 1, 'X': 1, 'F': 1, 'G': 1, 'M': 1,  # M -> G F(operand)
    '&': 2,
    '|': 2,
    'U': 2, 'R': 2,
    'i': 2, '->': 2, '<->': 2 # i ->
}

PRECEDENCE = {
    '!': 5, 'X': 5, 'F': 5, 'G': 5, 'M': 5,
    '&': 4,
    '|': 3,
    'U': 2, 'R': 2,
    'i': 1, '->': 1, '<->': 1
}


ALL_OPERATORS = sorted(OPERATOR_ARITY.keys(), key=lambda op: len(op), reverse=True)


def tokenize_ltl_prefix(expression):
    tokens = []
    i = 0
    while i < len(expression):
        char = expression[i]

        found_operator = False
        for op in ALL_OPERATORS:
            if expression.startswith(op, i):
                tokens.append(op)
                i += len(op)
                found_operator = True
                break
        if found_operator:
            continue

        if char.isalnum():
            j = i
            while j < len(expression) and (expression[j].isalnum() or expression[j] == '_'):
                j += 1
            tokens.append(expression[i:j])
            i = j
        elif char.isspace():  
            i += 1
        else:
            raise ValueError(f"Unknown character '{char}' in LTL expression '{expression}' at position {i}.")
    return tokens


def parse_ltl_prefix(tokens_iterator):
    try:
        current_token = next(tokens_iterator)
    except StopIteration:
        raise ValueError("Unexpected end of LTL expression.")

    if current_token not in OPERATOR_ARITY: # (Operand)
        return current_token, PRECEDENCE.get(current_token, 6)

    operator = current_token
    arity = OPERATOR_ARITY[operator]
    op_precedence = PRECEDENCE[operator]

    if arity == 1: # Unary operator
        operand_expr, operand_prec = parse_ltl_prefix(tokens_iterator)
        
        
        if operator == 'M':
            return f"G F({operand_expr})", op_precedence
        
        return f"{operator}({operand_expr})", op_precedence

    elif arity == 2: # Binary operator
        left_expr, left_prec = parse_ltl_prefix(tokens_iterator)
        right_expr, right_prec = parse_ltl_prefix(tokens_iterator)

       
        display_operator = operator if operator != 'i' else '->'

        
        if left_prec < op_precedence:
            left_expr = f"({left_expr})"
        if right_prec <= op_precedence:
            right_expr = f"({right_expr})"
        
        return f"{left_expr} {display_operator} {right_expr}", op_precedence
    
    return "", -1 # Should not reach here


def ltl_prefix_to_infix(ltl_expression):
    if not isinstance(ltl_expression, str):
        return ""

    # 移除多余的空格，以便精确分词
    expression = ltl_expression.strip()
    
    # 如果表达式是空的，直接返回空字符串
    if not expression:
        return ""

    try:
        tokens = tokenize_ltl_prefix(expression)
        tokens_iterator = iter(tokens)
        
        result_expr, _ = parse_ltl_prefix(tokens_iterator)
        
        try:
            next(tokens_iterator)
            return f"Error: Extra tokens found after parsing '{ltl_expression}'"
        except StopIteration:
            pass # All tokens consumed, which is good
            
        return result_expr
    except ValueError as e:
        return f"Error: {e} in '{ltl_expression}'"
    except Exception as e:
        return f"Unexpected error during parsing: {e} in '{ltl_expression}'"


input_folder_path = "MyExp/dataset2/deepseek-eq-0612/valid"
output_folder_path = "MyExp/dataset2/ds-eq-0612-trans/valid"

# process_excel_files(input_folder_path, output_folder_path)
input_folder = "lang2ltl/symbolic_batch1_perm.csv"
output_folder = "lang2ltl/symbolic_batch1_perm.xlsx"

df = pd.read_csv(input_folder)

df['ltl_formula'] = df['ltl_formula'].apply(ltl_prefix_to_infix)
df.to_excel(output_folder, index=False)