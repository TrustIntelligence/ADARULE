import os
import sys
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.append(project_root)
from src.prompt_speedup import *
from src.config import Config
config = Config()
config.my_init(feed_num_step=1, use_guideline_num=16, gen_guideline_num=1)



# train_file = "FinalDataset/train_calibration_AP_200.xlsx"
# valid_file = "FinalDataset/valid_calibration_AP_100.xlsx"
train_file = "FinalDataset/train_final_400.xlsx"
valid_file = "FinalDataset/valid_calibration_AP_100.xlsx"

output_dir = "FinalEXP/mobility/final-lang"
# prompt_file_path = "FinalEXP/random-selection/nl2spec/empty_prompt_better_4.txt"
prompt_file_path = "FinalEXP/mobility/final-lang/empty_prompt_better_4.txt"
guidelines_file_path = "FinalEXP/mobility/final-lang/exp_0701_s1161_guidelines.pkl"

engine = "deepseek-chat"
exp_name = "exp_mobility_final-lang"
# mode = "similar"
# mode = "use_all"
mode = "similar"
epoch = 1

'''
def translate_from_file(filename, guidelines_save, valid=False, engine = "gpt-3.5-turbo",mode="pick_rules", output_filedir_path="", prompt_file_path = "", exp_name="", epoch_str="",test=False,TrainFile="Dataset/preprocess2_train-v6-300.xlsx"):
'''
guidelines_save = []

with open(guidelines_file_path, 'rb') as f:
    guidelines_save = pickle.load(f)

# with open(prompt_file_path, 'r', encoding='utf-8') as f:
#     oriprompt = f.read()
# guidelines = oriprompt.split("Guidelines:")[1].split("<guidelines>")[0].strip()
# for line in guidelines.split("\n"):
#     if line.strip():  
#         guidelines_save.append({
#             "from": [],
#             "text": line.strip(),
#             "used_valid": [],  # valid data
#             "used": []  # train data
#         })
print("guidelines_save lenth:", len(guidelines_save))

data = translate_from_file(filename=valid_file, guidelines_save=guidelines_save, engine=engine, valid=True, mode=mode, output_filedir_path=output_dir, prompt_file_path=prompt_file_path, exp_name=exp_name, epoch_str=f"epoch_{epoch}_valid", test=False,TrainFile=train_file)

print("done!!!")