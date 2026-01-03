# similar use_guideline_num

nohup python src/file_translation.py --model deepseek-chat    --output_dir FinalEXP/final400/ds-similar-1-1-1/  --exp_name exp_0701_s181 --llm1_prompt_file prompts/empty_prompt.txt  --llm2_prompt_file prompts/llm2_prompt_v5_eq.txt --mode similar --valid_file FinalDataset/valid_final_100.xlsx  --train_file FinalDataset/train_final_400.xlsx  --feed_num_step 1 --use_guideline_num 1 --gen_guideline_num 1 > logs/0701_s111.log 2>&1 &       0701-74%

nohup python src/file_translation.py --model deepseek-chat    --output_dir FinalEXP/final400/ds-similar-1-2-1/  --exp_name exp_0701_s181 --llm1_prompt_file prompts/empty_prompt.txt  --llm2_prompt_file prompts/llm2_prompt_v5_eq.txt --mode similar --valid_file FinalDataset/valid_final_100.xlsx  --train_file FinalDataset/train_final_400.xlsx  --feed_num_step 1 --use_guideline_num 2 --gen_guideline_num 1 > logs/0701_s121.log 2>&1 &       0701-79%

nohup python src/file_translation.py --model deepseek-chat    --output_dir FinalEXP/final400/ds-similar-1-4-1-0704/  --exp_name exp_0704_s181 --llm1_prompt_file prompts/empty_prompt.txt  --llm2_prompt_file prompts/llm2_prompt_v5_eq.txt --mode similar --valid_file FinalDataset/valid_final_100.xlsx  --train_file FinalDataset/train_final_400.xlsx  --feed_num_step 1 --use_guideline_num 4 --gen_guideline_num 1 > logs/0704_s141.log 2>&1 &       0704-87%

nohup python src/file_translation.py --model deepseek-chat    --output_dir FinalEXP/final400/ds-similar-1-8-1-0704/  --exp_name exp_0704_s181 --llm1_prompt_file prompts/empty_prompt.txt  --llm2_prompt_file prompts/llm2_prompt_v5_eq.txt --mode similar --valid_file FinalDataset/valid_final_100.xlsx  --train_file FinalDataset/train_final_400.xlsx  --feed_num_step 1 --use_guideline_num 8 --gen_guideline_num 1 > logs/0704_s181.log 2>&1 &       0704-87%


nohup python src/file_translation.py --model deepseek-chat    --output_dir FinalEXP/final400/ds-similar-1-16-1-0704/  --exp_name exp_0704_s1161 --llm1_prompt_file prompts/empty_prompt.txt  --llm2_prompt_file prompts/llm2_prompt_v5_eq.txt --mode similar --valid_file FinalDataset/valid_final_100.xlsx  --train_file FinalDataset/train_final_400.xlsx  --feed_num_step 1 --use_guideline_num 16 --gen_guideline_num 1 > logs/0704_s1161.log 2>&1 &      0701-92%  

### only input the related guideline
nohup python src/file_translation.py --model deepseek-chat    --output_dir FinalEXP/final400/ds-similar-1-16-1-0712/  --exp_name exp_0712_s1161 --llm1_prompt_file prompts/empty_prompt.txt  --llm2_prompt_file prompts/llm2_prompt_v5_eq.txt --mode similar --valid_file FinalDataset/valid_final_100.xlsx  --train_file FinalDataset/train_final_400.xlsx  --feed_num_step 1 --use_guideline_num 16 --gen_guideline_num 1 > logs/0712_s1161.log 2>&1 &    0712-76%

--- random
nohup python src/file_translation.py --model deepseek-chat    --output_dir FinalEXP/final400/ds-similar-1-16-1-0707-random/  --exp_name exp_0707_s1161_random --llm1_prompt_file prompts/empty_prompt.txt  --llm2_prompt_file prompts/llm2_prompt_v5_eq.txt --mode random --valid_file FinalDataset/valid_final_100.xlsx  --train_file FinalDataset/train_final_400.xlsx  --feed_num_step 1 --use_guideline_num 16 --gen_guideline_num 1 > logs/0707-random_s1161.log 2>&1 &     0707-70%

---epoch20 ds  use 15epoch as result
nohup python src/file_translation.py --model deepseek-chat    --output_dir FinalEXP/final400/ds-similar-1-16-1-0706/  --exp_name exp_0704_s1161 --llm1_prompt_file prompts/empty_prompt.txt  --llm2_prompt_file prompts/llm2_prompt_v5_eq.txt --mode similar --valid_file FinalDataset/valid_final_100.xlsx  --train_file FinalDataset/train_final_400.xlsx  --feed_num_step 1 --use_guideline_num 16 --gen_guideline_num 1 > logs/0706_s1161-20epo.log 2>&1 &   

---
#### 5epo qwen

nohup python src/file_translation.py --model Qwen2.5-72B-Instruct    --output_dir FinalEXP/final400-qwen/qwen-similar-1-16-1-0706-1/  --exp_name exp_0706_s1161-3 --llm1_prompt_file prompts/empty_prompt.txt  --llm2_prompt_file prompts/llm2_prompt_v5_eq.txt --mode similar --valid_file FinalDataset/valid_final_100.xlsx  --train_file FinalDataset/train_final_400.xlsx  --feed_num_step 1 --use_guideline_num 16 --gen_guideline_num 1 > logs/0706_s1161-qwen-1.log 2>&1 &   

1-85%


#### 5epo gemini

nohup python src/file_translation.py --model gemini-2.5-flash    --output_dir FinalEXP/final400/gemini-similar-1-16-1-0707-1/  --exp_name exp_0707_s1161-3  --llm1_prompt_file prompts/empty_prompt.txt  --llm2_prompt_file prompts/llm2_prompt_v5_eq.txt --mode similar --valid_file FinalDataset/valid_final_100.xlsx  --train_file FinalDataset/train_final_400.xlsx  --feed_num_step 1 --use_guideline_num 16 --gen_guideline_num 1 > logs/0707_s1161-gemini.log 2>&1 & 

1-95%  

---

nohup python src/file_translation.py --model deepseek-chat    --output_dir FinalEXP/final400/ds-similar-1-32-1/  --exp_name exp_0701_s181 --llm1_prompt_file prompts/empty_prompt.txt  --llm2_prompt_file prompts/llm2_prompt_v5_eq.txt --mode similar --valid_file FinalDataset/valid_final_100.xlsx  --train_file FinalDataset/train_final_400.xlsx  --feed_num_step 1 --use_guideline_num 32 --gen_guideline_num 1 > logs/0701_s1321.log 2>&1 &      0701-93%

nohup python src/file_translation.py --model deepseek-chat    --output_dir FinalEXP/final400/ds-similar-1-all-1-0702/  --exp_name exp_0704_s1all1 --llm1_prompt_file prompts/empty_prompt.txt  --llm2_prompt_file prompts/llm2_prompt_v5_eq.txt --mode similar --valid_file FinalDataset/valid_final_100.xlsx  --train_file FinalDataset/train_final_400.xlsx  --feed_num_step 1 --use_guideline_num 500 --gen_guideline_num 1 > logs/0702_s1all1.log 2>&1 &     0702-95%  

nohup python src/file_translation.py --model deepseek-chat    --output_dir FinalEXP/final400/ds-similar-1-64-1-0704/  --exp_name exp_0704_s1641 --llm1_prompt_file prompts/empty_prompt.txt  --llm2_prompt_file prompts/llm2_prompt_v5_eq.txt --mode similar --valid_file FinalDataset/valid_final_100.xlsx  --train_file FinalDataset/train_final_400.xlsx  --feed_num_step 1 --use_guideline_num 64 --gen_guideline_num 1 > logs/0704_s1641.log 2>&1 &     0704-92%

---
### 4 mode Exp
nohup python src/file_translation.py --model deepseek-chat    --output_dir FinalEXP/final400/ds-UA-1-all-1-0704/  --exp_name exp_0704_UA1x1 --llm1_prompt_file prompts/empty_prompt.txt  --llm2_prompt_file prompts/llm2_prompt_v5_eq.txt --mode use_all --valid_file FinalDataset/valid_final_100.xlsx  --train_file FinalDataset/train_final_400.xlsx  --feed_num_step 1 --use_guideline_num 16 --gen_guideline_num 1 > logs/0704_UA1all1.log 2>&1 &     0702-91% 

**put the similarity json file in the correspoding path**
nohup python src/file_translation.py --model Qwen2.5-72B-Instruct    --output_dir FinalEXP/final400/ds-LPS-1-16-1-0702/  --exp_name exp_0705_LPS1161 --llm1_prompt_file prompts/empty_prompt.txt  --llm2_prompt_file prompts/llm2_prompt_v5_eq.txt --mode llm_pick_similar --valid_file FinalDataset/valid_final_100.xlsx  --train_file FinalDataset/train_final_400.xlsx  --feed_num_step 1 --use_guideline_num 16 --gen_guideline_num 1 > logs/qwen/0705_LPS1161.log 2>&1 &     0702-92%   

nohup python src/file_translation.py --model deepseek-chat    --output_dir FinalEXP/final400/ds-LPG-1-16-1-0704/  --exp_name exp_0704_LPG1x1 --llm1_prompt_file prompts/empty_prompt.txt  --llm2_prompt_file prompts/llm2_prompt_v5_eq.txt --mode pick_rules --valid_file FinalDataset/valid_final_100.xlsx  --train_file FinalDataset/train_final_400.xlsx  --feed_num_step 1 --use_guideline_num 16 --gen_guideline_num 1 > logs/0704_LPG1161.log 2>&1 &     0702-89%

---
### samples used per learning step feed_num_step [1,2,3,4,5]
similar ， x , 16 , 1
nohup python src/file_translation.py --model deepseek-chat    --output_dir FinalEXP/final400/ds-similar-2-16-1-0703-FN/  --exp_name exp_0703_s2161_fn --llm1_prompt_file prompts/empty_prompt.txt  --llm2_prompt_file prompts/llm2_prompt_v5_eq.txt --mode similar --valid_file FinalDataset/valid_final_100.xlsx  --train_file FinalDataset/train_final_400.xlsx  --feed_num_step 2 --use_guideline_num 16 --gen_guideline_num 1 > logs/0703_S2161_fn.log 2>&1 &   0703-83%

nohup python src/file_translation.py --model deepseek-chat    --output_dir FinalEXP/final400/ds-similar-3-16-1-0703-FN/  --exp_name exp_0703_s3161_fn --llm1_prompt_file prompts/empty_prompt.txt  --llm2_prompt_file prompts/llm2_prompt_v5_eq.txt --mode similar --valid_file FinalDataset/valid_final_100.xlsx  --train_file FinalDataset/train_final_400.xlsx  --feed_num_step 3 --use_guideline_num 16 --gen_guideline_num 1 > logs/0703_S3161_fn.log 2>&1 &   0703-78%

nohup python src/file_translation.py --model deepseek-chat    --output_dir FinalEXP/final400/ds-similar-4-16-1-0703-FN/  --exp_name exp_0703_s4161_fn --llm1_prompt_file prompts/empty_prompt.txt  --llm2_prompt_file prompts/llm2_prompt_v5_eq.txt --mode similar --valid_file FinalDataset/valid_final_100.xlsx  --train_file FinalDataset/train_final_400.xlsx  --feed_num_step 4 --use_guideline_num 16 --gen_guideline_num 1 > logs/0703_S4161_fn.log 2>&1 &   0703-77%

nohup python src/file_translation.py --model deepseek-chat    --output_dir FinalEXP/final400/ds-similar-5-16-1-0703-FN/  --exp_name exp_0703_s5161_fn --llm1_prompt_file prompts/empty_prompt.txt  --llm2_prompt_file prompts/llm2_prompt_v5_eq.txt --mode similar --valid_file FinalDataset/valid_final_100.xlsx  --train_file FinalDataset/train_final_400.xlsx  --feed_num_step 5 --use_guideline_num 16 --gen_guideline_num 1 > logs/0703_S5161_fn.log 2>&1 &   0703-59%


---
### gen guidelines gen_guideline_num per learning step [1,2,3]
similar ， 1 , 16 , x
nohup python src/file_translation.py --model deepseek-chat    --output_dir FinalEXP/final400/ds-similar-1-16-2-0703-GN/  --exp_name exp_0703_s1162_gn --llm1_prompt_file prompts/empty_prompt.txt  --llm2_prompt_file prompts/llm2_prompt_v5_eq_2.txt --mode similar --valid_file FinalDataset/valid_final_100.xlsx  --train_file FinalDataset/train_final_400.xlsx  --feed_num_step 1 --use_guideline_num 16 --gen_guideline_num 2 > logs/0703_S1162_gn.log 2>&1 &   0703-86%

nohup python src/file_translation.py --model deepseek-chat    --output_dir FinalEXP/final400/ds-similar-1-16-3-0703-GN/  --exp_name exp_0703_s1163_gn --llm1_prompt_file prompts/empty_prompt.txt  --llm2_prompt_file prompts/llm2_prompt_v5_eq_3.txt --mode similar --valid_file FinalDataset/valid_final_100.xlsx  --train_file FinalDataset/train_final_400.xlsx  --feed_num_step 1 --use_guideline_num 16 --gen_guideline_num 3 > logs/0703_S1163_gn.log 2>&1 &   0703-71%

---
### ALL or Failure case to learn guidelines 
nohup python src/file_translation.py --model deepseek-chat    --output_dir FinalEXP/final400/ds-similar-1-16-1-0703-learnfromall/  --exp_name exp_0703_s1161_lfa --llm1_prompt_file prompts/empty_prompt.txt  --llm2_prompt_file prompts/llm2_prompt_v5_eq.txt --mode similar --valid_file FinalDataset/valid_final_100.xlsx  --train_file FinalDataset/train_final_400.xlsx  --feed_num_step 1 --use_guideline_num 16 --gen_guideline_num 1 > logs/0703_s1161_lfa.log 2>&1 &   0703-82%


---
### calibration
nohup python src/file_translation.py --model deepseek-chat    --output_dir FinalEXP/calibration/ds-similar-1-16-1-0707-AP200/  --exp_name exp_0707_s1161_cali --llm1_prompt_file prompts/empty_prompt_calibration.txt  --llm2_prompt_file prompts/llm2_prompt_v5_eq.txt --mode similar --valid_file FinalDataset/valid_calibration_AP_100.xlsx  --train_file FinalDataset/train_calibration_AP_200.xlsx  --feed_num_step 1 --use_guideline_num 16 --gen_guideline_num 1 > logs/calibration/0707_s1161_AP200.log 2>&1 &     0707cali-83%

#### 5epo gemini  AP200

nohup python src/file_translation.py --model gemini-2.5-flash    --output_dir FinalEXP/calibration/gemini-similar-1-16-1-0708-AP200/  --exp_name exp_0708_s1161-gemini  --llm1_prompt_file prompts/empty_prompt_calibration.txt  --llm2_prompt_file prompts/llm2_prompt_v5_eq.txt --mode similar --valid_file FinalDataset/valid_calibration_AP_100.xlsx  --train_file FinalDataset/train_calibration_AP_200.xlsx  --feed_num_step 1 --use_guideline_num 16 --gen_guideline_num 1 > logs/calibration/0708_s1161-gemini.log 2>&1 &    0708-78%

#### 5epo qwen

nohup python src/file_translation.py --model Qwen2.5-72B-Instruct    --output_dir FinalEXP/calibration/qwen-similar-1-16-1-0708-AP200/  --exp_name exp_0708_s1161-qwen --llm1_prompt_file prompts/empty_prompt_calibration.txt  --llm2_prompt_file prompts/llm2_prompt_v5_eq.txt --mode similar --valid_file FinalDataset/valid_calibration_AP_100.xlsx  --train_file FinalDataset/train_calibration_AP_200.xlsx  --feed_num_step 1 --use_guideline_num 16 --gen_guideline_num 1 > logs/calibration/0708_s1161-qwen.log 2>&1 &   0708-69%

---
### nl2spec
nohup python src/file_translation.py --model deepseek-chat    --output_dir FinalEXP/nl2spec/ds-similar-1-16-1-0705/  --exp_name exp_0705_s1161_spec --llm1_prompt_file prompts/empty_prompt.txt  --llm2_prompt_file prompts/llm2_prompt_v5_eq.txt --mode similar --valid_file FinalDataset/valid_nl2spec_18.xlsx  --train_file FinalDataset/train_nl2spec_18.xlsx  --feed_num_step 1 --use_guideline_num 16 --gen_guideline_num 1 > logs/nl2spec/0705_s1161-2.log 2>&1 &    0705-83.33%

#### 5epo gemini 

nohup python src/file_translation.py --model gemini-2.5-flash    --output_dir FinalEXP/nl2spec/gemini-similar-1-16-1-0708/  --exp_name exp_0708_s1161-gemini  --llm1_prompt_file prompts/empty_prompt.txt  --llm2_prompt_file prompts/llm2_prompt_v5_eq.txt --mode similar --valid_file FinalDataset/valid_nl2spec_18.xlsx  --train_file FinalDataset/train_nl2spec_18.xlsx  --feed_num_step 1 --use_guideline_num 16 --gen_guideline_num 1 > logs/nl2spec/0707_s1161-gemini.log 2>&1 &     0708-72.22%

#### 5epo qwen

nohup python src/file_translation.py --model Qwen2.5-72B-Instruct    --output_dir FinalEXP/nl2spec/qwen-similar-1-16-1-0708/  --exp_name exp_0708_s1161-qwen --llm1_prompt_file prompts/empty_prompt.txt  --llm2_prompt_file prompts/llm2_prompt_v5_eq.txt --mode similar --valid_file FinalDataset/valid_nl2spec_18.xlsx  --train_file FinalDataset/train_nl2spec_18.xlsx  --feed_num_step 1 --use_guideline_num 16 --gen_guideline_num 1 > logs/nl2spec/0708_s1161-qwen.log 2>&1 &   0708-66.67%

---
### lang2ltl-batch1

nohup python src/file_translation.py --model deepseek-chat    --output_dir FinalEXP/lang2ltl/ds-similar-1-16-1-AP0709/  --exp_name exp_0709_s1161_lang --llm1_prompt_file prompts/empty_prompt.txt  --llm2_prompt_file prompts/llm2_prompt_v5_eq.txt --mode similar --valid_file FinalDataset/valid_lang2ltl1_100.xlsx  --train_file FinalDataset/train_lang2ltl1_400.xlsx  --feed_num_step 1 --use_guideline_num 16 --gen_guideline_num 1 > logs/lang2ltl/0709_ds_AP_s1161.log 2>&1 &   0709-68% 

#### 5epo gemini AP

nohup python src/file_translation.py --model gemini-2.5-flash    --output_dir FinalEXP/lang2ltl/gemini-similar-1-16-1-0708/  --exp_name exp_0708_s1161-gemini  --llm1_prompt_file prompts/empty_prompt.txt  --llm2_prompt_file prompts/llm2_prompt_v5_eq.txt --mode similar --valid_file FinalDataset/valid_lang2ltl1_100.xlsx  --train_file FinalDataset/train_lang2ltl1_400.xlsx  --feed_num_step 1 --use_guideline_num 16 --gen_guideline_num 1 > logs/lang2ltl/0707_s1161-gemini.log 2>&1 &     0708-91%

#### 5epo qwen AP

nohup python src/file_translation.py --model Qwen2.5-72B-Instruct    --output_dir FinalEXP/lang2ltl/qwen-similar-1-16-1-0708/  --exp_name exp_0708_s1161-qwen --llm1_prompt_file prompts/empty_prompt.txt  --llm2_prompt_file prompts/llm2_prompt_v5_eq.txt --mode similar --valid_file FinalDataset/valid_lang2ltl1_100.xlsx  --train_file FinalDataset/train_lang2ltl1_400.xlsx  --feed_num_step 1 --use_guideline_num 16 --gen_guideline_num 1 > logs/lang2ltl/0708_s1161-qwen.log 2>&1 &    0708-48%


---
### direct learning . result in nl2ltl/FinalEXP/direct-learning    direct-learning.py

---
### expert learning . prompts and result in nl2ltl/FinalEXP/expert-learning     translate_single_file.py

---
#### online procedure use random selection to translate
### random selection . prompts and result in nl2ltl/FinalEXP/random-selection     translate_single_file.py


---
### guidelines Generality  in nl2ltl/FinalEXP/mobility   translate_single_file.py

ds-qwen    nohup python src/translate_single_file.py > logs/mobility/ds-qwen.log 2>&1 &    acc- 84

ds-gemini   nohup python src/translate_single_file.py > logs/mobility/ds-gemini-1.log 2>&1 &    acc- 84

qwen-ds   nohup python src/translate_single_file.py > logs/mobility/qwen-ds.log 2>&1 &     acc- 92

qwen-gemini    nohup python src/translate_single_file.py > logs/mobility/qwen-gemini.log 2>&1 &    acc- 95

gemini-ds   nohup python src/translate_single_file.py > logs/mobility/gemini-ds.log 2>&1 &    acc-  95

gemini-qwen   nohup python src/translate_single_file.py > logs/mobility/gemini-qwen.log 2>&1 &    acc- 73

final-spec   nohup python src/translate_single_file.py > logs/mobility/final-spec.log 2>&1 &   acc-50

final-lang   nohup python src/translate_single_file.py > logs/mobility/final-lang.log 2>&1 &    acc- 50

final-cali   nohup python src/translate_single_file.py > logs/mobility/final-cali.log 2>&1 &   acc-60


