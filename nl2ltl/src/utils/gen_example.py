import os
import random
import pandas as pd

def gen_example(llm2_prompt_file, data_file,output_file, better_prompt_file,ori_prompt_file):
    with open(llm2_prompt_file, 'r') as f:
        llm2_prompt = f.read()

    with open(ori_prompt_file, 'r') as f:
        ori_prompt = f.read()

    with open(better_prompt_file, 'r') as f:
        better_prompt = f.read()

    data = pd.read_excel(data_file)
    print(data.columns)

    # [NL, LTL, Truth_LTL, Result, BLEU, Equivalence, Diffprob, Buchi_Res, Buchi_Truth, word, aut_C]
    data_len = len(data)
    data_acc = sum([1 if x == True else 0 for x in data['Equivalence']]) / data_len
    sample_num = 1
    sample_data = data[data['Equivalence'] == False]
    sample_data = sample_data.sample(n=sample_num)
    text = ""

    text += "Sample data format is as follows:\n"
    if "eq" in llm2_prompt_file:
        # only [NL, LTL, Truth_LTL, Equivalence]
        sample_data = sample_data[['NL', 'LTL', 'Truth_LTL', 'Equivalence']].values.tolist()
        text += "[NL, LTL, Truth_LTL, Equivalence]\n"
    elif "buchi" in llm2_prompt_file:
        # only [NL, LTL, Truth_LTL, ProbDiff, Buchi_Res, Buchi_Truth, word, aut_C]
        sample_data = sample_data[['NL', 'LTL', 'Truth_LTL', 'ProbDiff', 'Buchi_Res', 'Buchi_Truth', 'word', 'aut_C']].values.tolist()
        text += "[NL, LTL, Truth_LTL, ProbDiff, Buchi_Res, Buchi_Truth, word, aut_C]\n"
    else:
        sample_data = sample_data[['NL', 'LTL', 'Truth_LTL', 'Result', 'BLEU', 'Equivalence', 'ProbDiff', 'Buchi_Res', 'Buchi_Truth', 'word', 'aut_C']].values.tolist()
        text += "[NL, LTL, Truth_LTL, Result, BLEU, Equivalence, ProbDiff, Buchi_Res, Buchi_Truth, word, aut_C]\n"

    sample_data_str = "\n".join(map(str, sample_data))
    llm2_prompt = llm2_prompt.replace("<ori_prompt>", ori_prompt)
    llm2_prompt = llm2_prompt.replace("<sample_data>", sample_data_str)
    llm2_prompt = llm2_prompt.replace("<data_len>", str(data_len))
    llm2_prompt = llm2_prompt.replace("<data_acc>", str(data_acc))

    print("llm2_prompt is:\n", llm2_prompt)

    text += "\n--------------------------------------------------------------------------------\n"
    for row in sample_data:
        text += "Sample data is:\n"
        for col in row:
            text += str(col) + "\n\n"
        text += "\n--------------------------------------------------------------------------------\n"
    text += "llm2_prompt is:\n" + llm2_prompt
    text += "\n--------------------------------------------------------------------------------\n"
    text += "New prompt is:\n" + better_prompt
    text += "\n--------------------------------------------------------------------------------\n"
    

    with open(output_file, 'w') as f:
        f.write(text)

    print("Done!")


# llm2_prompt_file = "role/llm2_prompt_v2_buchi.txt"
# data_file_path = "MyExp/v2-100/deepseek-buchi"
# data_file_name = "deepseek-reasoner_roleplay_empty_prompt_better_1_1.xlsx"    # training data
# data_file = os.path.join(data_file_path, data_file_name)
# ori_prompt_file_name = "empty_prompt_better_1.txt"
# better_prompt_file_name = "empty_prompt_better_2.txt"
# better_prompt_file = os.path.join(data_file_path, better_prompt_file_name)
# ori_prompt_file = os.path.join(data_file_path, ori_prompt_file_name)
# output_file_path = data_file_path
# output_file_name = "Example_deepseek-reasoner_1_epoch3.txt"
# output_file = os.path.join(output_file_path, output_file_name)
# gen_example(llm2_prompt_file, data_file, output_file, better_prompt_file, ori_prompt_file)
