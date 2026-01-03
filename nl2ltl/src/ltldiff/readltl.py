import pandas as pd

import ltldiff
import ltldiffprob

LTL = "LTL"
TRUTH_LTL = "Truth_LTL"

def read_ltl(file_path):
    df = pd.read_excel(file_path)
    ltl_pairs = list(zip(df[LTL], df[TRUTH_LTL]))
    col_diff = []
    for phi, psi in ltl_pairs:
        prob = ltldiff.compute_diff_prob(phi, psi)
        print(phi, psi, prob)
        col_diff.append(prob)
    df["ProbDiff"] = col_diff
    col_inter = []
    for phi, psi in ltl_pairs:
        prob = ltldiff.compute_diff_prob(phi, psi, ltldiff.Operation.INTER)
        print(phi, psi, prob)
        col_inter.append(prob)
    df["ProbSimilar"] = col_inter
    
    col_cond = []
    for diff, inter in zip(col_diff, col_inter):
        print(diff, inter)
        v_diff = float(diff)
        v_inter = float(inter)
        v_sum = v_diff + v_inter
        if v_sum <= 0:
           col_cond.append(0)
        else:  
            col_cond.append(v_inter/v_sum)
    df["ProbSimilar_2"] = col_cond


    col_union = []
    for phi, psi in ltl_pairs:
        prob = ltldiff.compute_diff_prob(phi, psi, ltldiff.Operation.UNION)
        print(phi, psi, prob)
        col_union.append(prob)
    df["ProbUnion"] = col_union
    
    col_cond2 = []
    for inter, union in zip(col_inter, col_union):
        print(inter, union)
        v_inter = float(inter)
        v_sum = float(union)
        if v_sum <= 0:
           col_cond2.append(0)
        else:  
            col_cond2.append(v_inter/v_sum)
    df["ProbSimilar_3"] = col_cond2
    
    col_comp = []
    for phi, psi in ltl_pairs:
        prob = ltldiff.compute_diff_prob(phi, psi, ltldiff.Operation.COMP)
        print(phi, psi, prob)
        col_comp.append(prob)
    df["ProbCOMP"] = col_comp
    

    col_new = []
    for phi, psi in ltl_pairs:
        prob = ltldiffprob.compute_diff_prob(phi, psi, "ex.prism", "ex.prop")
        print(phi, psi, prob)
        col_new.append(prob)
    df["ProbNew"] = col_new
    
    df = df.astype(str)
    # df.to_excel("/home/xuyilongfei/project/logicExpert/Exp/process/Gemini/processed_syn_gemini_roleplay_intj_1.xlsx")
    df.to_excel("processed_syn_gemini_roleplay_intj_1.xlsx")

if __name__ == "__main__":
    print(read_ltl("/home/xuyilongfei/project/logicExpert/Exp/Gemini/syn_gemini_roleplay_intj_1.xlsx"))