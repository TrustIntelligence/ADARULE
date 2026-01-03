import re
import pandas as pd
import os

def extract_atomic_propositions_ordered(ltl):
    operators = {"G", "F", "X", "U", "|", "&", "->", "<->", "!"}
    stack = []
    atomic_props = []
    current_token = ""
    
    i = 0
    while i < len(ltl):
        char = ltl[i]
        
        if char in {"(", ")"}:
            if current_token.strip() and current_token.strip() not in operators:
                if current_token.strip() not in atomic_props:
                    atomic_props.append(current_token.strip())
            current_token = ""
            
            if char == "(":
                stack.append(char)
            elif char == ")":
                if stack:
                    stack.pop()
        
        elif char in {" ", "\t"}:
            if current_token.strip() and current_token.strip() not in operators:
                if current_token.strip() not in atomic_props:
                    atomic_props.append(current_token.strip())
            current_token = ""
        
        elif char in "|&":
            if current_token.strip() and current_token.strip() not in operators:
                if current_token.strip() not in atomic_props:
                    atomic_props.append(current_token.strip())
            current_token = ""
        
        elif ltl[i:i+2] in {"->", "<->"}: # Changed "<-" to "<->" as it's the correct biconditional operator
            if current_token.strip() and current_token.strip() not in operators:
                if current_token.strip() not in atomic_props:
                    atomic_props.append(current_token.strip())
            current_token = ""
            i += 1 # Consume the second character of the operator
        
        elif char.isalnum() or char == "_":
            current_token += char
        
        else:
            if current_token.strip() and current_token.strip() not in operators:
                if current_token.strip() not in atomic_props:
                    atomic_props.append(current_token.strip())
            current_token = ""
        
        i += 1
    
    if current_token.strip() and current_token.strip() not in operators:
        if current_token.strip() not in atomic_props:
            atomic_props.append(current_token.strip())
    
    return atomic_props


def replace_nl_and_ltl_consistently(nl, ltl):
    atomic_propositions = extract_atomic_propositions_ordered(ltl)
    
    ap_mapping = {ap: f"AP{i + 1}" for i, ap in enumerate(atomic_propositions)}
    
    replaced_ltl = ltl
    for ap, ap_code in ap_mapping.items():
        replaced_ltl = re.sub(rf"\b{re.escape(ap)}\b", ap_code, replaced_ltl)
    
    replaced_nl = nl
    for ap, ap_code in ap_mapping.items():
        replaced_nl = re.sub(rf"\b{re.escape(ap)}\b", ap_code, replaced_nl, flags=re.IGNORECASE)
        
        ap_with_spaces = ap.replace("_", " ")
        if ap_with_spaces != ap: 
            replaced_nl = re.sub(rf"\b{re.escape(ap_with_spaces)}\b", ap_code, replaced_nl, flags=re.IGNORECASE)
            
    return replaced_nl, replaced_ltl

file_name = "lang2ltl_batch1.xlsx"
file_path = os.path.join("lang2ltl/", file_name)
df = pd.read_excel(file_path)

# Process each row in the DataFrame
processed_data = []
for index, row in df.iterrows():
    original_nl = row['en']
    original_ltl = row['ltl']
    
    replaced_nl, replaced_ltl = replace_nl_and_ltl_consistently(original_nl, original_ltl)
    processed_data.append({'en': replaced_nl, 'ltl': replaced_ltl})

# Create a new DataFrame with processed data
processed_df = pd.DataFrame(processed_data)

# Save the new DataFrame to a file with "preprocessed_" prefix
output_path = file_path.replace(file_path.split("/")[-1], f"preprocess_{file_path.split('/')[-1]}")
processed_df.to_excel(output_path, index=False)

print(f"Processed file saved to {output_path}")