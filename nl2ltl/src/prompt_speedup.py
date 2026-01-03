import os
import pickle
import json
from ltldiff.ltldiffprob3 import compute_diff_prob
import openai
from openai import OpenAI
from tqdm import tqdm
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from nltk.translate.bleu_score import sentence_bleu
import pandas as pd
import time
import logging
import sys
# from src.recommendation import *
from src.Global import *
from src.spot_eq import *
from datetime import datetime
from src.ltldiff.ltldiffprob3 import *
# from recommendation import *
# from Global import *
# from spot_eq import *
import re
import ast
from similarity import *

from src.config import Config
config = Config()

start_time = time.time()


def infrence(final_prompt, model, temperature=0):
    reasoning_content = None
    engine = None
    
    print("Using Openai lib for model ", model)
    if model == "deepseek-reasoner":
        response, reasoning_content = openai_answer(final_prompt, model, temperature)
        # print("Reasoning Content: \n", reasoning_content)
    else:
        response = openai_answer(final_prompt, model,temperature)

    # print(response)
    return response, reasoning_content

def gpt_answer(prompt, engine_model):
    while True:
        try:
            response = openai.ChatCompletion.create(
                model=engine_model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0,
                stop="FINISH",
            )
            output = response["choices"][0]["message"]["content"]
            return output
        except openai.error.RateLimitError as e:
            print("Rate limit reached, sleeping for 10 seconds...")
            time.sleep(10)
        



def gemini_answer(prompt):
  while True:
        try:
            response = Gemini_model.generate_content(prompt)
            return response.text
        except Exception as e:
            print(f"Error! :{e} retry after for 10 seconds...")
            time.sleep(10)


def openai_answer(prompt, model, temperature=0):
    # if model in ["deepseek-chat", "deepseek"]:
    if model in ["deepseek-chat", "deepseek-reasoner"]:
        model_path = model
        base_url = "https://api.deepseek.com"
        api_key = DEEPSEEK_API_KEY
    elif model in ["gpt-4o-2024-11-20"]:
        # pass
        model_path = model
        base_url = "YOUR API BASE URL"  # Replace with your actual base URL
        api_key = openai.api_key
    elif model in ["gemini-2.5-flash"]:
        model_path = model
        base_url = "YOUR API BASE URL"  # Replace with your actual base URL
        api_key = "YOUR_API_KEY"  # Replace with your actual API key
    else:
        # Qwen2.5-72B-Instruct
        model_path = model
        base_url = "YOUR API BASE URL"  # Replace with your actual base URL
        api_key = "YOUR_API_KEY"  # Replace with your actual API key
    while True:
        try:
            client = OpenAI(api_key=api_key, base_url=base_url)
            response = client.chat.completions.create(
                model=model_path,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
                stream=False
                # maxToken = 30000
            )
            # print("response.choices[0].message.reasoning_content is: \n")
            # print(response.choices[0].message.reasoning_content)
            
            # tokens
            prompt_tokens = response.usage.prompt_tokens
            completion_tokens = response.usage.completion_tokens
            total_tokens = prompt_tokens + completion_tokens

            config.prompt_tokens += prompt_tokens
            config.completion_tokens += completion_tokens
            config.total_tokens += total_tokens
            
            if hasattr(response, 'usage'):
                print(f"Total tokens used: {response.usage.total_tokens}")

            
            if model in ["deepseek-reasoner"]:
                return response.choices[0].message.content, response.choices[0].message.reasoning_content
            return response.choices[0].message.content
        except Exception as e:
            print(f"Error! :{e} retry after for 3 seconds...")
            time.sleep(3)


def generate_better_prompt_rule(sample_datas, guidelines_save, model, all_data, data_len, data_acc=0, llm2_prompt_file="prompts/llm2_prompt_v5_eq.txt"):
    '''
    input:
        sample_data: list of [NL, LTL, Truth_LTL, Equivalence] 
        ori_prompt: original prompt
        model: model name

    output:
        better_prompt: new prompt
    '''

    prompt_path = llm2_prompt_file
    with open(prompt_path, 'r') as file:
        llm2_prompt_mem = file.read()

    response_all = ""
    response_pre = ""
    text = ""
    
    guidelines_text = '\n'.join([guideline['text'] for guideline in guidelines_save])     
    guidelines_all = guidelines_save.copy()

    # input all the guidelines
    llm2_prompt_mem = llm2_prompt_mem.replace("<ori_prompt>", guidelines_text)

    step = config.FEED_NUM_STEP
    print("config step is: ", step)
    for i in range(0,len(sample_datas),step):
        if i+step > len(sample_datas):
            sample_data = sample_datas[i:]
        else:
            sample_data = sample_datas[i:i+step]

        # call llm for similar sentence id
        # similar_data_ids = find_similar_data_id([x[1][0] for x in sample_data],[x[1][0] for x in all_data],model)

        sample_data_text = [str(x[1]) for x in sample_data]
        # for id in similar_data:
        #     similar_data_text.append(all_data[i][1] for i in len(all_data) if all_data[i][0] == id)
        # similar_data_text = [str(x[1]) for x in similar_data_text]

        # similar_data_text = [str(x[1]) for x in all_data if x[0] in similar_data_ids] 

        # similar_data_text = [str(x[1]) for x in all_data if (x[0] in similar_data_ids) and (x[0] not in sample_data_id)] 

        sample_data_id = [x[0] for x in sample_data]
        print("sample_data_id is:\n", sample_data_id)

        # print("similar_data_ids is:\n", similar_data_ids)
        # sample_data_str = "\n".join(sample_data_text + similar_data_text)
        sample_data_str = "\n".join(sample_data_text) 

        guidelines_str = ""
        # guideline_id = []
        for j, guideline in enumerate(guidelines_save):
            if isinstance(guideline['from'], list):
                if set(guideline['from']) == set(sample_data_id):
                    guidelines_str = guideline['text'] 
                    # guideline_id.append(j)
            elif isinstance(guideline['from'], int):
                if guideline['from'] in sample_data_id:
                    guidelines_str = guideline['text'] 
                    # guideline_id.append(j)
        
        llm2_prompt = llm2_prompt_mem
        # llm2_prompt = llm2_prompt.replace("<ori_prompt>", guidelines_str) # only the related guidelines

        llm2_prompt = llm2_prompt.replace("<sample_data>", sample_data_str)
        # print("llm2_prompt is:\n", llm2_prompt)
        print("========================================================================")

        temperature = 0
        while True:
            try:
                response, reasoning_content = infrence(llm2_prompt, model, temperature)
                new_guidelines = []
                response_num = config.GEN_GUIDELINE_NUM
                print("config response_num is: ", response_num)
                if response.count("<start>") > response_num:
                    print("generate better prompt rule: More than one match found")
                    continue
                else:
                    # replace guidelines_save[i]['text']
                    if guidelines_str.strip() == "":
                        print("generating new guidelines...")
                        response_list = response.strip().split("\n")
                        for response_item in response_list:
                            assert response_item.startswith("<start>") and response_item.endswith("<end>")
                            new_guidelines.append({
                                'text': response_item[7:-5],
                                'from': sample_data_id, 
                            })
                    else:
                        print("replacing existing guidelines...")
                        guideline_id = []
                        for j, guideline in enumerate(guidelines_save):
                            if isinstance(guideline['from'], list):
                                if set(guideline['from']) == set(sample_data_id):
                                    guideline_id.append(j)
                            elif isinstance(guideline['from'], int):
                                if guideline['from'] in sample_data_id:
                                    guideline_id.append(j)
                        response_list = response.strip().split("\n")

                        for j, response_item in enumerate(response_list):
                            assert response_item.startswith("<start>") and response_item.endswith("<end>")
                            if j >= len(guideline_id):
                                new_guidelines.append({
                                    'text': response_item[7:-5],
                                    'from': sample_data_id, 
                                })
                                print(f"New guideline added")
                            else:
                                guidelines_all[guideline_id[j]]['text'] = response_item[7:-5]
                                print(f"guidelines_all[{guideline_id[j]}]['text'] has been replaced:\n", guidelines_all[guideline_id[j]]['text'])
                        # else:
                        #     print("generate better prompt rule: No match found")
                        #     continue
                    break
            except Exception as e:
                print(f"Error: {e}")
                if temperature >= 1.0:
                    print("Temperature is too high, stopping retries.")
                    break
                temperature += 0.1
                print("temperature is: ", temperature)
                print("Retrying in generate better prompt rule...")
                time.sleep(1)
        
        text += "\n--------------------------------------------------------------------------------\n"
        text += "LLM2 Prompt: \n" + llm2_prompt
        text += "\n--------------------------------------------------------------------------------\n"
        if model == "deepseek-reasoner":
            text += "Response: \n" + response
            text += "\n--------------------------------------------------------------------------------\n"
            text += "Reasoning Content: \n" + reasoning_content
        else:
            text += "Response: \n" + response
        # TODO maybe need to extract the prompt content from response
        print("===============Model Response================")
        print("Response is:\n", response)
        # response_all += response
        # response_all = response
        # response_all = response_pre + "\n" + new_guidelines_text
        # response_all = response_all.strip()
        guidelines_all.extend(new_guidelines)
        guidelines_all_text = "\n".join([f'{i}: <start>{guideline["text"]}<end>' for i, guideline in enumerate(guidelines_all) ])

    return guidelines_all, text
 

# TODO
def find_similar_data_id(sample_data_text,all_data_text,model):
    similardata_prompt_path = "prompts/pick_similar_sentence_id.txt"
    with open(similardata_prompt_path, 'r') as file:
        similar_prompt = file.read()
    print("now_data_text is:", sample_data_text)
    similar_prompt.replace("<nl>", str(sample_data_text))
    
    # print("nl list is: ", all_data_text)
    # print("--------------------------------\n")
    similar_prompt.replace("<nl_list>", str(all_data_text))

    max_retries = 10
    while True and max_retries > 0:
        try:
            final_indices = []
            max_retries -= 1
            response, _ = infrence(similar_prompt, model)
            # print("response in find_similar_data_id is:\n", response)
            if response.startswith("[") and response.endswith("]"):
                response = response[1:-1]
                response_sentence = response.split(",")
                response_sentence_id = [int(guideline) for guideline in response_sentence]
                # 0-len(all_data_text)
                all_data_len = len(all_data_text)
                final_indices = [idx for idx in response_sentence_id if (0 <= idx < all_data_len)]
                break
        except Exception as e:  
            print(f"Error: {e}")
            print("Retrying in find similar after 1 s...")
            time.sleep(1)
    return final_indices


def check_LTL_format(ori_ltl):
    ltl_list = list(ori_ltl)
    stack = []
    for i, char in enumerate(ltl_list): 
        if char == '(':
            stack.append(i)
        elif char == ')':
            if stack:
                stack.pop()
            else:
                ltl_list[i] = ''
    
    while stack:
        ltl_list[stack.pop()] = ''
    
    return ''.join(ltl_list)




def extract_ltl_formula(text):
    patterns = [
        r"the final LTL translation is:\s*(.*?)\.FINISH", 
        r"LTL translation is:\s*(.*?)\.FINISH",           
        r"translation is:\s*(.*?)\.FINISH",               
        r":\s*(.*?)\.FINISH",                             
        r":\s*(.*?)\.",                                  
    ]

    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(1).strip()
    return None



def split_formula_to_get_final_LTL(original_answer):
    logging.info("Original answer: %s", original_answer)
    extract_ltl = extract_ltl_formula(original_answer)
    logging.info("Extracted LTL formula: %s", extract_ltl)

    final_ltl = check_LTL_format(extract_ltl) if extract_ltl else ""

    return final_ltl


def translate_single_nl(source_nl, index, guidelines_save, mode, similarity, valid=False, model = "GPT35",  prompt_file_path="", TrainFile="Dataset/preprocess2_train-v5-100.xlsx",output_filedir_path=""):
    init_answer = ""
    status = STATUS.SUCCESS
    try:
        if prompt_file_path != "":
            file = prompt_file_path
        else:
            file = "prompts/empty_prompt.txt"

        
        with open(file, 'r') as prompt_file:
            prompt_profix = prompt_file.read()
            # ori_prompt = (prompt_profix + "\nNatural Language: "  + source_nl )
            ori_prompt = prompt_profix
            
            final_prompt = gen_final_prompt(ori_prompt, source_nl, index, guidelines_save, model, similarity, valid, mode, TrainFile, output_filedir_path)
            # print("final_prompt is:\n", final_prompt)
            # temperature = 0

            response, reasoning_content = infrence(final_prompt, model)
            
            # first infrence: final_prompt -> response 
            init_answer = split_formula_to_get_final_LTL(response)
            

    except Exception as e:
        status = STATUS.ERROR
        print("Error: {}".format(e))
    return init_answer, status

def gen_final_prompt(ori_prompt, source_nl, index, guidelines_save, model, similarity, valid=False, mode="pick_rules", TrainFile="Dataset/preprocess2_train-v5-100.xlsx", output_filedir_path=""):
    ori_prompt_1 = ori_prompt.split("Guidelines:")[0]
    ori_prompt_2 = ori_prompt.split("<guidelines>")[-1]

    # guidelines_id = guidelines.strip().split("\n")
    # guidelines_id = [f'{i}:' + guideline for i, guideline in enumerate(guidelines_id)]
    # guidelines_id_text = "\n".join(guidelines_id)

    # 0. ....
    # 1. ....
    guidelines = '\n'.join([guideline['text'] for guideline in guidelines_save])
    guidelines_id_text = '\n'.join([f'{i}:' + guideline['text'] for i, guideline in enumerate(guidelines_save)])

    # print("ori_prompt:\n", ori_prompt)
    # print("=" * 50)
    # print("guidelines is:\n", guidelines)

    if guidelines.strip() == "":
        tmp_guidelines = ""
        tmp_guidelines_text = ""
    elif mode == "use_all":
        tmp_guidelines = guidelines
        tmp_guidelines_text = guidelines
        # print("guidelines is:\n", tmp_guidelines_text)
    elif mode == "random":
        # random selection config.USE_GUIDELINE_NUM' guidelines
        guideline_num = config.USE_GUIDELINE_NUM
        print("config guideline_num is: ", guideline_num)
        guideline_num = min(guideline_num, len(guidelines_save))
        tmp_guidelines = np.random.choice(guidelines_save, size=guideline_num, replace=False)
        tmp_guidelines_text = '\n'.join([guideline['text'] for guideline in tmp_guidelines])
        print("tmp_guidelines_text is:\n", tmp_guidelines_text)
    elif mode == "similar":
        # print("similarity is:\n", similarity)
        similarity_with_id = [{"id": idx, "similarity": sim.item()} for idx, sim in enumerate(similarity)]
        sorted_similarity = sorted(similarity_with_id, key=lambda x: x["similarity"], reverse=True)
        # print("sorted_similarity is:\n", sorted_similarity)
        tmp_guidelines = []
        for item in sorted_similarity:
            data_id = item['id']    
            similarity_value = item["similarity"]
            # tmp_guidelines.extend([j for j in range(len(guidelines_save)) if guidelines_save[j]['from'] == data_id] )
            tmp_guidelines.extend([j for j in range(len(guidelines_save)) if data_id in guidelines_save[j]['from']] )
        
        # tmp_guidelines = tmp_guidelines[:8] # 对于1对1生成够了
        guideline_num = config.USE_GUIDELINE_NUM
        print("config guideline_num is: ", guideline_num)
        guideline_num = min(guideline_num, len(tmp_guidelines))
        tmp_guidelines = list(dict.fromkeys(tmp_guidelines))[:guideline_num] 
        print("guideline_num is: ", guideline_num)
        print("tmp_guidelines is:\n", tmp_guidelines)
        tmp_guidelines_text = '\n'.join([guidelines_save[i]['text'] for i in tmp_guidelines])

        for i in tmp_guidelines:
            used_name = 'used' if not valid else 'used_valid'
            if used_name not in guidelines_save[i]:
                guidelines_save[i][used_name] = []
            guidelines_save[i][used_name].append(index)
    elif mode == "llm_pick_similar":
        # call llm for similarity
        # train_file = "Dataset/preprocess2_train-v5-500.xlsx" 
        # train_file = TrainFile
        # all_data = pd.read_excel(train_file)
        # all_data = all_data['en'].tolist()
        # all_data_text = [(id, x) for id, x in enumerate(all_data)]
        # similarnl_with_ids = find_similar_data_id(source_nl, all_data_text, model)
        # print("similarnl_with_ids is:\n", similarnl_with_ids,type(similarnl_with_ids))

        # llm_similarity read from file
        if not valid:
            llm_similarity_file = os.path.join(output_filedir_path, "train_llm_similarity.json")
        else:
            llm_similarity_file = os.path.join(output_filedir_path, "valid_llm_similarity.json")
        with open(llm_similarity_file, 'r', encoding='utf-8') as f:
            llm_similarity_data = json.load(f)

        llm_similarity = []
        for item in llm_similarity_data:
            if item['id'] == index:
                llm_similarity = item['similarity']
                break

        similarity_with_id = [{"id": sim['sentence_id'], "similarity": sim['similarity']} for sim in llm_similarity]
        sorted_similarity = sorted(similarity_with_id, key=lambda x: x["similarity"], reverse=True)
        # print("sorted_similarity is:\n", sorted_similarity)

        tmp_guidelines = []
        for item in sorted_similarity:
            data_id = item["id"]
            tmp_guidelines.extend([j for j in range(len(guidelines_save)) if data_id in guidelines_save[j]['from']] )
        
        guideline_num = config.USE_GUIDELINE_NUM
        guideline_num = min(guideline_num, len(tmp_guidelines))
        # tmp_guidelines = list(dict.fromkeys(tmp_guidelines))[:min(guideline_num, len(tmp_guidelines))] 
        tmp_guidelines = list(dict.fromkeys(tmp_guidelines))[:guideline_num] 
        print("tmp_guidelines is:\n", tmp_guidelines)
        tmp_guidelines_text = '\n'.join([guidelines_save[i]['text'] for i in tmp_guidelines])
     
        for i in tmp_guidelines:
            used_name = 'used' if not valid else 'used_valid'
            if used_name not in guidelines_save[i]:
                guidelines_save[i][used_name] = []
            guidelines_save[i][used_name].append(index)
    else: # pick_rules (llm_pick_guidelines)
        tmp_prompt_path = "prompts/pick_rules_id.txt"
        with open(tmp_prompt_path, 'r') as tmp_prompt_file:
            tmp_prompt = tmp_prompt_file.read()
            tmp_prompt = tmp_prompt.replace("<NL>", source_nl)
            tmp_prompt = tmp_prompt.replace("<rules>", guidelines_id_text)
        # print("tmp_prompt is:\n", tmp_prompt)
        # print("=" * 50)
        tmp_guidelines_text = ""
        retry_count = 0
        max_retries = 10
        while  True:
            try:
                if retry_count < max_retries:
                    tmp_guidelines, _ = infrence(tmp_prompt, model)
                else:
                    print("Max retries reached. Assigning default value to tmp_guidelines.")
                    tmp_guidelines = ""
                # if tmp_guidelines is empty
                if tmp_guidelines.strip() == "":
                    print("tmp_guidelines is empty.")
                    break
                # if tmp_guidelines in format of [X, X, X...]
                if tmp_guidelines.startswith("[") and tmp_guidelines.endswith("]"):
                    if tmp_guidelines.strip() == "":
                        print("tmp_guidelines is empty. ")
                        break
                    print("tmp_guidelines is not empty. ") 
                    # print("tmp_guidelines is:\n", tmp_guidelines)
                    tmp_guidelines = tmp_guidelines[1:-1]
                    tmp_guidelines = tmp_guidelines.split(",")
                    tmp_guidelines = [int(guideline) for guideline in tmp_guidelines]
                    print("tmp_guidelines is:\n", tmp_guidelines)
                    tmp_guidelines_text = '\n'.join([guidelines_save[i]['text'] for i in tmp_guidelines])
                    for i in tmp_guidelines:
                        used_name = 'used' if not valid else 'used_valid'
                        if used_name not in guidelines_save[i]:
                            guidelines_save[i][used_name] = []
                        guidelines_save[i][used_name].append(index)
                    break
            except Exception as e:
                retry_count += 1
                print(f"Error: {e}")
                # stack trace
                print("Error stack trace: ", sys.exc_info())
                print("Retrying pick rules in single nl translate after 1 s...")
                time.sleep(1)

    print("souce_nl is: ", source_nl)
    # if tmp_guidelines_text.strip() == "":
    #     print("tmp_guidelines_text is empty")
    # else:
    #     print("tmp_guidelines_text is: \n",tmp_guidelines_text)
    final_prompt = ori_prompt_1 + "Guidelines:\n" + tmp_guidelines_text + "\n<guidelinse>" + ori_prompt_2 + "\nNatural Language: "  + source_nl 
    # print("final_prompt is:\n", final_prompt)
    print("=" * 50)


    return final_prompt

def calc_llm_similarity(train_file, calc_file, model="gpt-3.5-turbo", output_filedir_path=""):         
    train_df = pd.read_excel(train_file)
    calc_df = pd.read_excel(calc_file)

    train_en = train_df['en'].tolist()
    calc_en = calc_df['en'].tolist()

    train_data = [(i, x) for i, x in enumerate(train_en)]

    step = 100
    data = []
    for id, nl in enumerate(calc_en):
        now_res = []
        for j in range(0,len(train_data),step):
            if j + step > len(train_data):
                train_data_tmp = train_data[j:]
            else:
                train_data_tmp = train_data[j:j+step]
            # prompt
            tmp_prompt_path = "prompts/pick_similar_sentence_id.txt"
            with open(tmp_prompt_path, 'r') as tmp_prompt_file:
                tmp_prompt = tmp_prompt_file.read()
                tmp_prompt = tmp_prompt.replace("<nl>", nl)
                tmp_prompt = tmp_prompt.replace("<nl_list>", str(train_data_tmp))
                # print("tmp_prompt in calc_llm_similarity is:\n", tmp_prompt)
            # call llm , check format : [id,score],[id,score],...
            max_retries = 5
            while True and max_retries > 0:
                try:
                    max_retries -= 1
                    response, _ = infrence(tmp_prompt, model)
                    print("response in calc_llm_similarity is:\n", response)
                    try:
                        parsed_response = ast.literal_eval(response)
                        now_res.extend([{'sentence_id': sentence_id, 'similarity': similarity} for sentence_id, similarity in parsed_response])
                        break
                    except Exception as e:
                        print(f"Error parsing response: {e}")
                except Exception as e:
                    print(f"Error: {e}")
                    print("Retrying in calc llm similarity after 1 s...")
                    time.sleep(1)
        
        data.append({
            'id': id,
            'similarity': now_res
        })

    # save the results to a json file
    if "train" in calc_file:
        output_file = os.path.join(output_filedir_path, "train_llm_similarity.json")
    else:
        output_file = os.path.join(output_filedir_path, "valid_llm_similarity.json")
    
    with open(output_file, 'w', encoding='utf-8') as json_file:
        json.dump(data, json_file, ensure_ascii=False, indent=4)
    print(f"Results saved to {output_file}")


def translate_from_file(filename, guidelines_save, valid=False, engine = "gpt-3.5-turbo",mode="pick_rules", output_filedir_path="", prompt_file_path = "", exp_name="", epoch_str="",test=False,TrainFile="Dataset/preprocess2_train-v5-100.xlsx"):
    ### time print
    logging.info("Doing the translation process...")
    df = pd.read_excel(filename)
    if test:
        df = df.head(10)

    if mode == "similar":
        if "train" in filename:
            similarity = calc_list_similarity(df['en'].tolist(), df['en'].tolist())
        else :
            train_file = TrainFile
            valid_file = filename
            similarity = preprocess(valid_file, train_file)
    # llm similarity for llm_pick_similar
    # if mode == "llm_pick_similar" and "_1_" in epoch_str:
    #     train_file = TrainFile
    #     calc_file = filename
    #     calc_llm_similarity(train_file=train_file, calc_file=calc_file, model=engine, output_filedir_path=output_filedir_path)
    

    data = []
    print("Start")
    print("=" * 50)
    ltl_exists = 'ltl' in df.columns

    pickle_file_dir = os.path.join(output_filedir_path, 'epoch_pkl')
    if not os.path.exists(pickle_file_dir):
        os.makedirs(pickle_file_dir)
    pickle_file_path = os.path.join(pickle_file_dir, f"{exp_name}_current_res_epoch_{epoch_str}.pkl")

    try:
        if os.path.getsize(pickle_file_path) > 0: 
            with open(pickle_file_path, 'rb') as f:
                current_res = pickle.load(f)
                start_index = current_res['index']
                data = current_res['data']
                print(f"Got previous results at filepath {pickle_file_path}, start from index {start_index}")
        else:
            start_index = 0
            print(f"File is empty at {pickle_file_path}, start from index 0")
    except FileNotFoundError:
        start_index = 0
        print(f"File not found at {pickle_file_path}, start from index 0")

    for index, row in tqdm(df.iterrows(), total=df.shape[0], initial=start_index):

        if index < start_index:
            continue

        nl = row['en']  
        ltl = row['ltl'] if ltl_exists else None  
    
        similarity_index = similarity[index] if mode == "similar" else None 
        nl_translation = translate_single_nl(source_nl=nl, valid=valid, index=index, guidelines_save=guidelines_save, mode=mode,            model=engine,prompt_file_path=prompt_file_path, similarity=similarity_index, TrainFile=TrainFile,                          output_filedir_path=output_filedir_path)
        
        if ltl_exists:
            truth_ltl = ltl.strip()
            final_res = nl_translation[0]
            print(final_res)
            # final_res = final_res.replace("`", "")
            # truth_ltl = truth_ltl.replace(" ", "")
            result = final_res.replace(" ", "").replace("`", "") == truth_ltl.replace(" ", "")
            reference = list(truth_ltl.replace(" ",""))  
            candidate = list(final_res)  
            
            # MY Format Change
            eq = spot_equivalent(final_res.upper(), truth_ltl.upper())
            score = sentence_bleu([reference], candidate, weights=(0.5,0.5,0,0))
            # [prob_diff, Buchi automaton A for final_res, Buchi automaton B for truth_ltl]
            # ltldiff
            diffprob, strA, strB, word, aut_c = [None, None, None, None, None]
            # try:
            #     diffprob, strA, strB, word, aut_c = compute_diff_prob(final_res, truth_ltl,"model.pm","prop.pctl",0.1)
            # except Exception as e:
            #     diffprob, strA, strB, word, aut_c = [1, None, None, None, None]
            #     print(f"Error: {e}")
            data.append([nl, final_res, truth_ltl, result, score, eq, diffprob, strA, strB, word, aut_c])
            print(data[-1])
        else:
            data.append([nl, final_res])

        current_res = {
            "index": index+1,
            "data": data
        }
        with open(pickle_file_path, 'wb') as f:
            pickle.dump(current_res, f)
            print(f"Saved current results at filepath {pickle_file_path}, index {current_res['index']}")

    if ltl_exists:
        columns = ['NL', 'LTL', 'Truth_LTL', 'Result', 'BLEU', 'Equivalence', 'ProbDiff', 'Buchi_Res', 'Buchi_Truth', 'word', 'aut_C']
    else:
        columns = ['NL', 'LTL']   
 
    result_df = pd.DataFrame(data, columns=columns)

    end_time = time.time()
    execution_time = end_time - start_time
    rounded_value = round(execution_time, 3)

    # prompt_file_name
    prompt_file_name = prompt_file_path.split("/")[-1].split(".")[0]

    if output_filedir_path != "":
        # base_file_name = output_filedir_path + f"/{engine}_{prompt_type}_mathematician"
        # base_file_name = output_filedir_path + f"/{engine}_{prompt_type}_{prompt_file_name}_{datetime.today().strftime('%Y%m%d')}"
        engine = engine.split('/')[0]
        base_file_name = output_filedir_path + f"/{engine}_{prompt_file_name}"
    else:    
        base_file_name = "Error" + f"/error_{output_filedir_path}_empty"
    
    # Check for existing file and increment the suffix number until an unused name is found
    counter = 1
    file_name = f"{base_file_name}_1.xlsx"  # start with _1
    while os.path.exists(file_name):  # if file exists, increment the counter and try a new file name
        counter += 1
        file_name = f"{base_file_name}_{counter}.xlsx"
    
    result_df.to_excel(file_name, index=False)


    logging.info("tokens used: prompt: {}, completion: {}, total: {}".format(config.prompt_tokens, config.completion_tokens, config.total_tokens))
    print(f"The code execution is completed and it takes {execution_time} seconds in total.")
    print(f'Results for {exp_name} exp {epoch_str} epoch saved to {file_name}')
    return data
    
