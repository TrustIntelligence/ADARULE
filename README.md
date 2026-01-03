### ADARULE: LLM-Driven Natural Language to LTL Conversion via Pattern-Adaptive Rule Induction

## Preparation

1. Install dependencies:
   `pip install -r requirements.txt`
2. Set up your API keys:
   + The logic for calling LLMs is defined in `src/prompt_speedup.py`:
   + You can set up your model, base_url, api_key in the `openai_answer` function or the `infrence` function.
   + API keys should be stored in the `Keys/` directory.
   + For example, to use DeepSeek, create a file: `Keys/deepseek_key.txt` and put your DeepSeek API key inside.
3. You can make your own training and testing sets (optional):
   + By default, datasets are stored in the `FinalDataset/` directory.
   + You can also build your own dataset by following these steps:
     1. Use the script `src/utils/preprocessAp.py` to convert atomic propositions into their **lifted version**.
     2. Run `src/utils/extract-data.py` to **deduplicate** samples and **split** them into training and testing sets.

---

## Prompts

Provide prompt files in the `src/prompts` directory:

+ `empty_prompt.txt` - prompt used for LLM Translator.
+ `llm2_prompt_v5_eq.txt` - prompt used for LLM Learner.

- Your prompt for LLM Translator can be added as needed (if you need to change the basic rules).

---

## Running the Code

### Quick Start Demo:

```
nohup python src/file_translation.py --model deepseek-chat    --output_dir YOUR_DIR  --exp_name YOUR_EXP_NAME --llm1_prompt_file prompts/empty_prompt.txt  --llm2_prompt_file prompts/llm2_prompt_v5_eq.txt --mode similar --valid_file FinalDataset/valid_final_100.xlsx  --train_file FinalDataset/train_final_400.xlsx  --feed_num_step 1 --use_guideline_num 16 --gen_guideline_num 1
```

This will run the translation and adaptive guideline learning process using a predefined training set (`train_final_400.xlsx`) and validation set (`valid_final_100.xlsx`), and store results in `FinalEXP/final400/ds-similar-111-0719/`.

---

### Train Your Own Guidelines Pool with Your Datasets:

Once you have your own training and test sets, run the following command to perform guideline learning and evaluation:

```
python src/file_translation.py --model deepseek-chat    --output_dir YOUR_DIR  --exp_name YOUR_EXP_NAME --llm1_prompt_file prompts/empty_prompt.txt  --llm2_prompt_file prompts/llm2_prompt_v5_eq.txt --mode similar --valid_file YOUR_TEST_DATASET  --train_file YOUR_TRAIN_DATASET  --feed_num_step 1 --use_guideline_num 16 --gen_guideline_num 1
```

Replace `YOUR_DIR`, `YOUR_EXP_NAME`, `YOUR_TEST_DATASET`, and `YOUR_TRAIN_DATASET` with your actual file paths.
And the learned guidelines file will be saved at `YOUR_DIR/guidelines_pkl/GUIDELINES_FILE_NAME.pkl`.

---

### Use The Existing Guidelines Pool:

Change the file path in `src/translate_single_file.py`.
And run:  `python src/translate_single_file.py`
