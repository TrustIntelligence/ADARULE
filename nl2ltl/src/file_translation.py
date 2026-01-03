import os
current_path = os.getcwd()
import pickle
import random
import sys
sys.path.append(current_path)
from src.prompt_speedup import *
from tqdm import tqdm
import numpy as np
from nltk.translate.bleu_score import sentence_bleu
import pandas as pd
import time
from datetime import datetime
import parameter_parser

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import wandb

from src.config import Config
config = Config()


import logging


def call(args):
    base_file_path = args.output_dir
    engine = args.model
    mode = args.mode
    llm2_prompt_file = args.llm2_prompt_file
    llm1_prompt_file = args.llm1_prompt_file
    exp_name=args.exp_name  
    test=args.test
    train_file = args.train_file
    valid_file = args.valid_file


    if test:
        # import os
        # offline wandb
        os.environ["WANDB_MODE"] = "offline"
        # TODO
    os.environ["WANDB_MODE"] = "offline"
    
    project_name = "LTL_Translation"
    run_name = base_file_path.replace("/", "_").replace("\\", "_").replace(" ", "_")
    wandb.init(
        project=project_name,
        name=exp_name,
        config={
            "base_file_path": run_name,
            "engine": engine,
            "llm2_prompt_file": llm2_prompt_file,
            "mode": mode,
            "exp_name": exp_name
        }
    )


    pickle_file_path = os.path.join(base_file_path, f"{exp_name}_current_res.pkl")
    guidelines_files_path = os.path.join(base_file_path, 'guidelines_pkl')
    guidelines_save_path = os.path.join(base_file_path, 'guidelines_pkl')
    if not os.path.exists(guidelines_files_path):
        os.makedirs(guidelines_files_path)

    guidelines_file_path = os.path.join(guidelines_files_path, f"{exp_name}_guidelines.pkl")
    
    if os.path.exists(guidelines_file_path):
        with open(guidelines_file_path, 'rb') as f:
            guidelines_save = pickle.load(f)
    else:
        guidelines_save = []
        pickle.dump(guidelines_save, open(guidelines_file_path, "wb"))

    '''
    Structure of guidelines_save:
    guidelines_save = [
        {
            "from": list,
            # "from": int,
            "text": str,
            "used_valid": list, # valid data
            "used": list, # train data
        },
        ..
    ]
    '''

    print("base_file_path is : ", base_file_path)  
    print("engine is : ", engine)
    print("pickle_file_path is : ", pickle_file_path)
    print("llm2_prompt_file is : ", llm2_prompt_file)

    # ori prompt
    # empty_prompt_path = "prompts/empty_prompt.txt"
    empty_prompt_path = llm1_prompt_file
    # train_file = "Dataset/preprocess2_train-v5-500.xlsx"
    # valid_file = "Dataset/preprocess2_valid-v5-100.xlsx"
    train_file = train_file
    valid_file = valid_file
    if test:
        epoches = 3
    else:
        # epoches = 20
        # epoches = 15
        epoches = 5
    
    prompt_file_path = empty_prompt_path
    prompt_file_name = prompt_file_path.split("/")[-1].split(".")[0]


    if os.path.exists(pickle_file_path):
        pre_res = pickle.load(open(pickle_file_path, "rb"))
        now_epoch, Spot_Equivalents, BLEU_Scores, better_prompt_pre, text = \
            pre_res["current_epoch"]+1, pre_res["Spot_Equivalents"], pre_res["BLEU_Scores"], pre_res["better_prompt_pre"], pre_res["text"]
    else:
        # Spot_Equivalents = [[None for _ in range(epoches+1)] for _ in range(2)]
        # BLEU_Scores = [[None for _ in range(epoches+1)] for _ in range(2)]
        Spot_Equivalents = []
        BLEU_Scores = []
        now_epoch = 0
        better_prompt_pre = ""
        text = ""


    print("now_epoch is : ", now_epoch)

    for epoch in range(now_epoch, epoches):
        # print(f"Epoch {epoch}")
        logging.info(f"Epoch {epoch}")
        if epoch == 0:
            prompt_file_path = empty_prompt_path
        else:
            prompt_file_path = os.path.join(base_file_path, f"{prompt_file_name}_better_{epoch-1}.txt")

        # Step 1   NL -> [NL, LTL, Truth_LTL, Result, BLEU, Equivalence, Diffprob, Buchi_Res, Buchi_Truth, word, aut_C]
        data = translate_from_file(filename = train_file, guidelines_save=guidelines_save, engine = engine, output_filedir_path= base_file_path, prompt_file_path= prompt_file_path,exp_name=exp_name, epoch_str=f"epoch_{epoch}_train", mode=mode,test=test, TrainFile= train_file)
        end_time = time.time()
        execution_time = end_time - start_time
        print(f"The code execution is completed and it takes {execution_time} seconds in total.")
        data_acc = sum([1 if x[5] == True else 0 for x in data]) / len(data)
        
        new_out_path = os.path.join(base_file_path, "valid")
        if not os.path.exists(new_out_path):
            os.makedirs(new_out_path)
        if epoch == 0:
            new_data = translate_from_file(filename=valid_file, valid=True, guidelines_save=guidelines_save, engine=engine, output_filedir_path=new_out_path, prompt_file_path=prompt_file_path, exp_name=exp_name, epoch_str=f"epoch_{epoch}_valid", mode=mode,test=test, TrainFile= train_file)
            # Spot_Equivalents[1][epoch] = sum([1 if x[5] == True else 0 for x in new_data])
            # BLEU_Scores[1][epoch] = np.mean([x[4] for x in new_data])
            Spot_Equivalents.append([sum([1 if x[5] == True else 0 for x in data]), sum([1 if x[5] == True else 0 for x in new_data]), sum([1 if x[5] == True else 0 for x in data])/len(data), sum([1 if x[5] == True else 0 for x in new_data])/len(new_data)])

            wandb.log({
                "train_data_acc": sum([1 if x[5] == True else 0 for x in data]),
                "valid_data_acc": sum([1 if x[5] == True else 0 for x in new_data]),
                "epoch": epoch,
                "train_data_num": len(data),
                "valid_data_num": len(new_data)
            })

            BLEU_Scores.append([np.mean([x[4] for x in data]), np.mean([x[4] for x in new_data])])
        else:
            pass
        
        # Step 2   construct prompt based on the data
        # sample_num = min(5, len(data))
        sample_num = len(data)
        # sample_data = random.sample(sample_data, min(sample_num,len(sample_data))) # random sample data

        sample_data = [(id, x) for id, x in enumerate(data) if x[5] == False]  
        # sample_data = [(id, x) for id, x in enumerate(data)]   # all datas from training dataset
        sample_data = sample_data[:min(sample_num, len(sample_data))]
        sample_data = pick_sample_data(sample_data, llm2_prompt_file)
        print("sample_data is: ", sample_data)
        data_tmp = pick_sample_data([(id, x) for id, x in enumerate(data)], llm2_prompt_file)
        print("data_tmp is: ", data_tmp)
        print("*" * 20)


        # empty_prompt_path = empty_prompt_path
        with open(empty_prompt_path, 'r') as prompt_file:
            prompt_profix = prompt_file.read()
            ori_prompt = prompt_profix

        if better_prompt_pre != "":
            better_prompt = better_prompt_pre
            text = text
        else:
            guidelines_save, text = generate_better_prompt_rule(sample_data, guidelines_save, engine, data_tmp, len(data), data_acc, llm2_prompt_file)
            better_prompt = "\n".join([guideline['text'] for i, guideline in enumerate(guidelines_save)])

            better_prompt = ori_prompt.replace("<Guidelines>", better_prompt)

        text += "\n--------------------------------------------------------------------------------\n"
        text += "The new prompt is as follows:\n"
        text += better_prompt

        # prompt_file_name = prompt_file_path.split("/")[-1].split(".")[0]
        better_prompt_path = os.path.join(base_file_path, f"{prompt_file_name}_better_{epoch}.txt")
        text_path = os.path.join(base_file_path, f"{prompt_file_name}_better_{epoch}_text.txt")
        # Step 3  write the prompt to the file
        with open(better_prompt_path, 'w') as f:
            f.write(better_prompt)
        with open(text_path, 'w') as f:
            f.write(text)
        
        
        # Step 4  NL (with new prompt)-> [NL, LTL, Truth_LTL, Result, BLEU, Equivalence, Diffprob, Buchi_Res, Buchi_Truth, word, aut_C]
        new_data = translate_from_file(filename=valid_file, valid=True, guidelines_save=guidelines_save, engine = engine, output_filedir_path= new_out_path, prompt_file_path=better_prompt_path,exp_name=exp_name, epoch_str=f"epoch_{epoch+1}_valid", mode=mode,test=test, TrainFile= train_file)
        
        # Step 5  compare the new data with the old data
        print(f"Count of True Results(equivalence): {sum([1 if x[5] == True else 0 for x in data])} in the training data, {sum([1 if x[5] == True else 0 for x in new_data])} in the valid data")
        # print(f"Avg of BLEU Scores: {np.mean([x[4] for x in data])} in the train data, {np.mean([x[4] for x in new_data])} in the valid data")
        
        # Spot_Equivalents[0][epoch] = sum([1 if x[5] == True else 0 for x in data])
        # Spot_Equivalents[1][epoch+1] = sum([1 if x[5] == True else 0 for x in new_data])
        right_data_num = sum([1 if x[5] == True else 0 for x in data])
        right_new_data_num = sum([1 if x[5] == True else 0 for x in new_data])
        Spot_Equivalents.append([right_data_num, right_new_data_num, right_data_num/len(data), right_new_data_num/len(new_data)])
        # BLEU_Scores.append([np.mean([x[4] for x in data]), np.mean([x[4] for x in new_data])])
        wandb.log({
            "train_data_acc": right_data_num,
            "valid_data_acc": right_new_data_num,
            "epoch": epoch,
            "train_data_num": len(data),
            "valid_data_num": len(new_data)
        })


        # current_epopch 
        # Spot_Equivalents
        # BLEU_Scores
        current_res = {
            "current_epoch": epoch,
            "Spot_Equivalents": Spot_Equivalents,
            "BLEU_Scores": BLEU_Scores,
            "better_prompt_pre": better_prompt,
            "text": text 
        }
        with open(pickle_file_path, 'wb') as f:
            pickle.dump(current_res, f)

        # save the guidelines
        # guidelines_file_epoch_path = os.path.join(guidelines_save_path, f"{prompt_file_name}_guidelines_{epoch}.pkl")
        # guidelines_file_epoch_path = os.path.join(base_file_path, f"{prompt_file_name}_guidelines_{epoch}.pkl")
        with open(guidelines_file_path, 'wb') as f:
        # with open(guidelines_file_epoch_path, 'wb') as f:
            pickle.dump(guidelines_save, f)

        print("***************************************\n")
        print("Spot_Equivalents",Spot_Equivalents)
        print("***************************************\n")

    print("Spot_Equivalents",Spot_Equivalents)
    print("BLEU_Scores",BLEU_Scores)

    draw_and_save(Spot_Equivalents, base_file_path)
    print("The best acc in valid data is: ", max([x[3] for x in Spot_Equivalents]))
    print("The rising nums in valid data is: ", max([x[1] for x in Spot_Equivalents]) - min([x[1] for x in Spot_Equivalents]))


def pick_sample_data(sample_data, llm2_prompt_file):
    if "diffprob" in llm2_prompt_file:
        # only [NL, LTL, Truth_LTL, Diffprob]
        sample_data = [(id, [x[0], x[1], x[2], x[6]]) for id, x in sample_data]
    elif "eq" in llm2_prompt_file:
        # only [NL, LTL, Truth_LTL, Equivalence]
        sample_data = [(id, [x[0], x[1], x[2], x[5]]) for id, x in sample_data]
        # sample_data = [(id, [x[0], x[2], x[5]]) for id, x in sample_data]
    elif "buchi" in llm2_prompt_file:
        # only [NL, LTL, Truth_LTL, Diffprob, Buchi_Res, Buchi_Truth, word, aut_C]
        sample_data = [(id, [x[0], x[1], x[2], x[6], x[7], x[8], x[9], x[10]]) for id, x in sample_data]
    elif "wordc" in llm2_prompt_file:
        # only [NL, LTL, Truth_LTL, Diffprob, word]
        sample_data = [(id, [x[0], x[1], x[2], x[6], x[9]]) for id, x in sample_data]
        # sample_data = [(id, [x[0], x[1], x[2], x[6]]) for id, x in sample_data]
    else:
        sample_data = sample_data
    # print("***************************************\n")
    # print("sample_datas : ", sample_data)
    # print("***************************************\n")
    return sample_data

    
def draw_and_save(Spot_Equivalents, base_file_path):
    current_date = datetime.today().strftime('%Y%m%d')

    # Plot 1: Train Data Count
    plt.figure(figsize=(10, 5))
    plt.plot([row[0] for row in Spot_Equivalents], label='Train Data Count', marker='o', color='red')
    plt.title('Train Data Count Under Each Epoch')
    plt.xlabel('Epoch')
    plt.ylabel('Count')
    plt.legend()
    plt.grid(True)
    plt.xticks(range(len(Spot_Equivalents)))
    train_count_plot_filename = f"Train_Data_Count_plot_{current_date}.png"
    train_count_plot_path = os.path.join(base_file_path, train_count_plot_filename)
    plt.savefig(train_count_plot_path)
    plt.close() # Close the plot to free memory

    # Plot 2: Valid Data Count
    plt.figure(figsize=(10, 5))
    plt.plot([row[1] for row in Spot_Equivalents], label='Valid Data Count', marker='o', color='blue')
    plt.title('Valid Data Count Under Each Epoch')
    plt.xlabel('Epoch')
    plt.ylabel('Count')
    plt.legend()
    plt.grid(True)
    plt.xticks(range(len(Spot_Equivalents)))
    valid_count_plot_filename = f"Valid_Data_Count_plot_{current_date}.png"
    valid_count_plot_path = os.path.join(base_file_path, valid_count_plot_filename)
    plt.savefig(valid_count_plot_path)
    plt.close() # Close the plot to free memory

    # Plot 3: Accuracy
    plt.figure(figsize=(10, 5))
    plt.plot([row[2] for row in Spot_Equivalents], label='Train Accuracy', marker='o', color='green')
    plt.plot([row[3] for row in Spot_Equivalents], label='Valid Accuracy', marker='o', color='purple')
    plt.title('Accuracy Under Each Epoch')
    plt.xlabel('Epoch')
    plt.ylabel('Accuracy')
    plt.legend()
    plt.grid(True)
    plt.xticks(range(len(Spot_Equivalents)))
    accuracy_plot_filename = f"Accuracy_plot_{current_date}.png"
    accuracy_plot_path = os.path.join(base_file_path, accuracy_plot_filename)
    plt.savefig(accuracy_plot_path)
    plt.close() # Close the plot to free memory

    # Save the data to the csv file (existing functionality)
    df_spot = pd.DataFrame(Spot_Equivalents)
    df_spot.columns = ["train Data", "valid Data", "train Data Acc", "valid Data Acc"]
    spot_file_filename = f"Spot_Equivalents_data_{current_date}.csv" # Changed filename to distinguish from plots
    spot_file_path = os.path.join(base_file_path, spot_file_filename)
    df_spot.to_csv(spot_file_path, index=False)


def to_config(args):
    FEED_NUM_STEP = args.feed_num_step
    USE_GUIDELINE_NUM = args.use_guideline_num
    GEN_GUIDELINE_NUM = args.gen_guideline_num
    # Update the config file with the parameters
    config.my_init(feed_num_step=FEED_NUM_STEP, use_guideline_num=USE_GUIDELINE_NUM, gen_guideline_num=GEN_GUIDELINE_NUM)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    logging.info("Starting the main translation process...")
    args = parameter_parser.parse_args()
    to_config(args)
    call(args)
    logging.info("tokens used: prompt: {}, completion: {}, total: {}".format(config.prompt_tokens, config.completion_tokens, config.total_tokens))
    logging.info("End the main translation process...")
    
