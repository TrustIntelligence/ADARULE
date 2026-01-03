
import os
import sys
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.append(project_root)
from src.prompt_speedup import *

prompt_path = "prompts/reduce_prompt.txt"
file_path = "MyExp/v2-100/test-reduce-prompt/"
file_name = "empty_prompt_better_19.txt"
guidelines_file_path = os.path.join(file_path, file_name)
model = "deepseek-chat"
text = ""

with open(prompt_path, 'r') as f:
    reduce_prompt = f.read()

with open(guidelines_file_path, 'r') as f:
    before_reduce_prompt = f.read()

ori_prompt1 = before_reduce_prompt.split("Guidelines:")[0]
guidelines_before = before_reduce_prompt.split("Guidelines")[1].split("<guidelines>")[0]
ori_prompt2 = before_reduce_prompt.split("<guidelines>")[-1]


guidelines_all = []
guidelines_before = guidelines_before.strip()
for guideline in guidelines_before.split("\n"):
    if guideline.strip() != "":
        guidelines_all.append(guideline.strip())
guidelines_all_text = "\n".join([f'{i}: <start>{guideline}<end>' for i, guideline in enumerate(guidelines_all)])
# print("guidelines before reduce:")
# print(guidelines_all_text)
before_file_path = os.path.join(file_path, "before_reduce.txt")
with open(before_file_path, 'w') as f:
    f.write(guidelines_all_text)
reduce_prompt = reduce_prompt.replace("<guidelines_all_text>", guidelines_all_text)

while True:
    try:
        response, _ = infrence(reduce_prompt, model)
        print("response is:\n", response)
        if response.startswith("[") and response.endswith("]"):
            response = response[1:-1]
            response_guidelines_id = response.split(",")
            response_guidelines_id = [int(guideline_id) for guideline_id in response_guidelines_id]
            # retain the guidelines with the id in response_guidelines_id
            guidelines_all = [guidelines_all[i] for i in response_guidelines_id]
            # print("guidelines_all after Reduce is:\n", guidelines_all)
            break
    except Exception as e:
        print(f"Error: {e}")
        print("Retrying in reduce guidelines after 1 s...")
        time.sleep(1)

after_reduce = ""
for i, guideline in enumerate(guidelines_all):
    # print(f"{i}: {guideline}")
    after_reduce += f"{i}: <start>{guideline}<end>\n"
    
after_file_path = os.path.join(file_path, "after_reduce.txt")
with open(after_file_path, 'w') as f:
    f.write(after_reduce)