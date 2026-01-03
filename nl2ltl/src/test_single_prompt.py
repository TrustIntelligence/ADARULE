import os
import sys
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.append(project_root)
from src.prompt_speedup import *

#python src/file_translation.py --model deepseek-chat  
# --output_dir MyExp/v2-100/deepseek-eq-v3/  --exp_name exp_4_6_1 --llm2_prompt_file prompts/llm2_prompt_v2_eq.txt

# train_file = "Dataset/train-v2-100.xlsx"
valid_file = "Dataset/valid-v2-100.xlsx"

engine = "deepseek-chat"
output_dir = "MyExp_old/v2-100/test-diffprob-v3-epo0"
prompt_file_name = "empty_prompt_better_0.txt"
prompt_file_path = os.path.join("MyExp_old/v2-100/test-diffprob-v3-epo0", prompt_file_name)
exp_name = "exp_4_6_1"
epoch = 1

data = translate_from_file(filename=valid_file, engine=engine, output_filedir_path=output_dir, prompt_file_path=prompt_file_path, exp_name=exp_name, epoch_str=f"epoch_{epoch}_valid")

print("done!!!")