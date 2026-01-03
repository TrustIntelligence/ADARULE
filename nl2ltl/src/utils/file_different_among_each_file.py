import os
import pandas as pd

def read_data(path):
    data_files = [os.path.join(path, f) for f in os.listdir(path) if f.endswith('.xlsx')]
    data_files = sorted(data_files, key=os.path.getmtime)

    out_path = os.path.join(path, 'diff_data/')
    if not os.path.exists(out_path):
        os.makedirs(out_path)


    # data : [NL, LTL, Truth_LTL, Result, BLEU, Equivalence, Diffprob, Buchi_Res, Buchi_Truth, word, aut_C]
    # diff_data : [NL, LTL1, LTL2, Truth_LTL]
    for i in range(1, len(data_files)):
        data1 = pd.read_excel(data_files[i-1])
        data2 = pd.read_excel(data_files[i])
        outfile = os.path.join(out_path, f'diff_{i-1}_{i}.xlsx')
        diff_rows = []
        for row1, row2 in zip(data1.iterrows(), data2.iterrows()):
            index1, row1 = row1
            index2, row2 = row2
            # if not row1.equals(row2):
            if row1['Equivalence'] != row2['Equivalence']:
                diff_rows.append([row1['NL'],row1['LTL'],row1['Equivalence'],row2['LTL'],row2['Equivalence'],row1['Truth_LTL']])
        
        # save diff data
        diff_data = pd.DataFrame(diff_rows, columns=['NL', 'LTL1','Equivalence1', 'LTL2', 'Equivalence2', 'Truth_LTL'])
        diff_data.to_excel(outfile, index=False)
        print(f"Diff data saved at {outfile}")

if __name__ == '__main__':
    path = 'MyExp_old/v2-100/test-diffprob-v3-epo0/'
    read_data(path)
    print("Done!")
