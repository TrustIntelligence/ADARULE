import os
import sys
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.append(project_root)
import json
import pandas as pd
from src.prompt_speedup import *
import pickle

from src.config import Config
config = Config()


config.my_init(feed_num_step=1, use_guideline_num=16, gen_guideline_num=1)

train_data_path = "FinalDataset/"
# train_data_name = "train_nl2spec_18.xlsx"
# train_data_name = "train_final_400.xlsx"
# train_data_name = "train_lang2ltl1_400.xlsx"
train_data_name = "preprocess_train_lang2ltl1_400.xlsx"
# train_data_name = "train_calibration_AP_200.xlsx"
train_file = os.path.join(train_data_path, train_data_name)

validate_data_path = "FinalDataset/"
# validate_data_name = "valid_nl2spec_18.xlsx"
# validate_data_name = "valid_final_100.xlsx"
# validate_data_name = "valid_lang2ltl1_100.xlsx"
validate_data_name = "preprocess_valid_lang2ltl1_100.xlsx"
valid_file = os.path.join(validate_data_path, validate_data_name)

# guidelines_files_path = "FinalEXP/direct-learning/nl2spec"
# guidelines_files_path = "FinalEXP/direct-learning/final"
# guidelines_files_path = "FinalEXP/direct-learning/lang2ltl1"
guidelines_files_path = "FinalEXP/direct-learning/lang2ltl1AP"
# guidelines_files_path = "FinalEXP/direct-learning/calibration-AP"
guidelines_file_path = os.path.join(guidelines_files_path, f"_direct_learn_guidelines.pkl")
if not os.path.exists(guidelines_files_path):
    os.makedirs(guidelines_files_path)

llm2_prompt_file = "prompts/llm2_prompt_v5_eq.txt"
engine = "deepseek-chat"

# ori_prompt_path = "prompts/empty_prompt.txt"
ori_prompt_path = "prompts/empty_prompt_calibration.txt"
with open(ori_prompt_path, 'r') as f:
    ori_prompt = f.read()

guidelines_save = []
pickle.dump(guidelines_save, open(guidelines_file_path, "wb"))

data = []
data = pd.read_excel(train_file)
# data = data.head(2)
data = data.apply(lambda row: row.dropna().tolist(), axis=1).tolist()
sample_data = [(id, x) for id, x in enumerate(data)]
# print("sample_data: ", sample_data)
print(f"sample_data length: {len(sample_data)}")


guidelines_save, text = generate_better_prompt_rule(sample_data, guidelines_save, engine, sample_data, len(data), "NAN", llm2_prompt_file)

better_prompt = "\n".join([guideline['text'] for i, guideline in enumerate(guidelines_save)])

better_prompt = ori_prompt.replace("<Guidelines>", better_prompt)


better_prompt_path = guidelines_files_path

better_prompt_name = train_data_name.replace(".xlsx", "_direct_learn_prompt.txt")
better_prompt_path = os.path.join(guidelines_files_path, better_prompt_name)
with open(better_prompt_path, 'w') as f:
    f.write(better_prompt)

guidelines_file_path = os.path.join(guidelines_files_path, f"_direct_learn_guidelines.pkl")
with open(guidelines_file_path, 'wb') as f:
    pickle.dump(guidelines_save, f)

out_path = guidelines_files_path
exp_name = "direct_learn"
epoch = 0
mode = "similar"
new_data = translate_from_file(filename=valid_file, valid=True, guidelines_save=guidelines_save, engine = engine, output_filedir_path= out_path, prompt_file_path=better_prompt_path,exp_name=exp_name, epoch_str=f"epoch_{epoch}_valid", mode=mode,test=False, TrainFile= train_file)