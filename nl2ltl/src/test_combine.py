
import os
import sys
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.append(project_root)
from src.prompt_speedup import *


def read_guidelines(guidelines_file_path):
    sorted_files = [guidelines_file_path]
    guidelines_saves = []
    for file in sorted_files:
        guidelines_save = pd.read_pickle(file)
        

        for guideline in guidelines_save:
            if 'from' in guideline:
                guideline['from'] = set(guideline['from'])
            if 'used' in guideline:
                guideline['used'] = set(guideline['used'])
            if 'used_valid' in guideline:
                guideline['used_valid'] = set(guideline['used_valid'])

        for guideline in guidelines_save:
            if 'from' in guideline:
                guideline['from'] = sorted(list(guideline['from']))
            if 'used' in guideline:
                guideline['used'] = sorted(list(guideline['used']))
            if 'used_valid' in guideline:
                guideline['used_valid'] = sorted(list(guideline['used_valid']))

        # print("guidelines_save", guidelines_save)
        guidelines_saves.append(guidelines_save)
    return guidelines_saves[0]

def combine_guidelines(guidelines_all, combine_prompt, model):
    while True:
        try:
            response, _ = infrence(combine_prompt, model)
            print("Response in combine_guidelines is:\n", response)
            try:
                response_array = ast.literal_eval(response)
                if not isinstance(response_array, list) or not all(isinstance(sublist, list) for sublist in response_array):
                    raise ValueError("Response is not a valid 2D array format.")
                if not all(all(isinstance(item, int) for item in sublist) for sublist in response_array):
                    raise ValueError("Response contains non-integer elements.")
            except Exception as e:
                print(f"Invalid response format: {e}")
                print("Retrying in combine guidelines after 1 s...")
                time.sleep(1)
                continue 
            # combine
            for group in response_array:
                if len(group) < 2:
                    continue  
                main_index = group[0]
                for idx in group[1:]:
                    guidelines_all[main_index]['from'].extend(guidelines_all[idx]['from'])
                    guidelines_all[main_index]['from'] = list(set(guidelines_all[main_index]['from']))
                    
            return guidelines_all
        except Exception as e:
            print(f"Error: {e}")
            print("Retrying in combine guidelines after 1 s...")
            time.sleep(1)

prompt_path = "prompts/combine_prompt.txt"
file_path = "MyExp/v2-100/test-combine-prompt/"
file_name = "empty_prompt_guidelines_19.pkl"
guidelines_file_path = os.path.join(file_path, file_name)
model = "deepseek-chat"
text = ""
with open(prompt_path, 'r') as f:
    combine_prompt = f.read()

guidelines_all = read_guidelines(guidelines_file_path)

guidelines_all_text = "\n".join([f'{i}: <start>{guideline['text']}<end>' for i, guideline in enumerate(guidelines_all)])
# print("guidelines before reduce:")
# print(guidelines_all_text)
before_file_path = os.path.join(file_path, "before_combine.txt")
with open(before_file_path, 'w') as f:
    f.write(guidelines_all_text)
combine_prompt = combine_prompt.replace("<guidelines_all_text>", guidelines_all_text)

guidelines_all = combine_guidelines(guidelines_all, combine_prompt, model)

after_combine = ""
for i, guideline in enumerate(guidelines_all):
    # print(f"{i}: {guideline}")
    after_combine += f"{i}: <start>{guideline['text']}<end>\n"
    
after_file_path = os.path.join(file_path, "after_combine.txt")
with open(after_file_path, 'w') as f:
    f.write(after_combine)

