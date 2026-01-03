import pandas as pd
from sklearn.model_selection import train_test_split

# input_file = 'processed_NL_to_LTL_Synthetic_Dataset.xlsx'
# input_file = 'nl2spec_dataset.xlsx'
# input_file = 'preprocess_calibration.xlsx'
input_file = 'lang2ltl/final_lang2ltl_batch1.xlsx'


train_sizes = [400]

val_size = 100

STRATIFY_COLUMN = 'en'

# RANDOM_STATE = 42
RANDOM_STATE = 88
# RANDOM_STATE = 22

df = pd.read_excel(input_file)

initial_rows = len(df)

df.drop_duplicates(inplace=True)
df_remaining, df_validation = train_test_split(
    df, test_size=val_size, random_state=RANDOM_STATE, shuffle=True
)


validation_output_file = f"final_data/valid_lang2ltl1_{val_size}.xlsx"
try:
    df_validation.to_excel(validation_output_file, index=False)
except Exception as e:
    print("Error")

for size in train_sizes:
    if size > len(df_remaining):
        continue
    if size == len(df_remaining):
        df_train_current = df_remaining
    if size < len(df_remaining):
        df_train_current, _ = train_test_split(
            df_remaining, test_size=len(df_remaining) - size, random_state=RANDOM_STATE, shuffle=True
        )
        df_train_current = df_train_current.head(size)


    train_output_file = f"final_data/train_lang2ltl1_{size}.xlsx"
    try:
        df_train_current.to_excel(train_output_file, index=False)
    except Exception as e:
        print("Error")

print("\n done!")