import argparse

def parse_args():
    parser = argparse.ArgumentParser(
                        prog = 'LTL_Learner',
                        description = 'Translates natural language to LTL formulas')

    parser.add_argument('--model', required=False, default="gpt-3.5-turbo", help='chose the LLM (gpt-3.5-turbo, gpt-4, gemini)')
    # parser.add_argument('--file', required=True, default="", help='input file to batch translate') 
    # parser.add_argument('--prompt_type', required=False, default="similar",  help='choose from (zero, few, similar)')
    # parser.add_argument('--neigh_num', required=False, default="", help='number of similar neighbour')
    # parser.add_argument('--prompt_path', required=False, default="", help='secifies the dir of the promptfile')
    parser.add_argument('--keyfile', required=False, default="", help='provide your LLM api key (openai)')
    parser.add_argument('--output_dir', required=False, default=64, help='where the result file will be stored')
    parser.add_argument('--exp_name', required=False, default="exp", help='experiment name')
    parser.add_argument('--llm1_prompt_file', required=False, default="role/llm1_prompt.txt", help='prompt file for LLM1')
    parser.add_argument('--llm2_prompt_file', required=False, default="role/llm2_prompt.txt", help='prompt file for LLM2')
    parser.add_argument('--mode', required=False, default="pick_rules", help='when translate nl,for all the guidelines use_all or pick_rules')
    parser.add_argument('--train_file', required=False, default="Dataset/preprocess2_train-v5-100.xlsx", help="train data file path")
    parser.add_argument('--valid_file', required=False, default="Dataset/preprocess2_valid-v5-100.xlsx", help="validation data file path")

    # test
    parser.add_argument('--test', action='store_true', help='run test')

    # config feed_num_step, use_guideline_num, gen_guideline_num
    parser.add_argument('--feed_num_step', required=False, default=5, type=int, help='number of example in single learning step')
    parser.add_argument('--use_guideline_num', required=False, default=3, type=int, help='number of guidelines to use')
    parser.add_argument('--gen_guideline_num', required=False, default=5, type=int, help='number of guidelines to generate')


    
    args = parser.parse_args()
    return args