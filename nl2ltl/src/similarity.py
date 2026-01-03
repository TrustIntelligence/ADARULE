from sentence_transformers import SentenceTransformer, util
import pandas as pd
import numpy as np

def calc_single_similarity(sent1, sent2):
    model = SentenceTransformer("../all-MiniLM-L6-v2")
    embedding1 = model.encode(sent1, convert_to_tensor=True)
    embedding2 = model.encode(sent2, convert_to_tensor=True)

    similarity = util.cos_sim(embedding1, embedding2)
    return similarity.item()

def calc_onenlist_similarity(sent1, sentlist):
    model = SentenceTransformer("../all-MiniLM-L6-v2")
    embedding1 = model.encode(sent1, convert_to_tensor=True)
    embedding2 = model.encode(sentlist, convert_to_tensor=True)

    similarity = util.cos_sim(embedding1, embedding2)
    return similarity.tolist()

def calc_list_similarity(sentlist1, sentlist2):
    model = SentenceTransformer("../all-MiniLM-L6-v2")
    embedding1 = model.encode(sentlist1, convert_to_tensor=True)
    embedding2 = model.encode(sentlist2, convert_to_tensor=True)

    similarity = util.cos_sim(embedding1, embedding2)
    return similarity

def preprocess(file1, file2):
    df1 = pd.read_excel(file1)
    df2 = pd.read_excel(file2)
    # df2 = df2.head(10)

    lines1 = df1['en'].tolist()
    lines2 = df2['en'].tolist()

    similarity = calc_list_similarity(lines1, lines2)
    print("similarity shape: ", similarity.shape)
    return similarity

if __name__ == "__main__":
    model = SentenceTransformer("../all-MiniLM-L6-v2")

    file1 = "Dataset/preprocess2_valid-v2-100.xlsx"
    file2 = "Dataset/preprocess2_train-v2-100.xlsx"
    similarity = preprocess(file1, file2)
    print("similarity shape: ", similarity.shape)
    print("similarity is : \n", similarity)
    print("similarity[0] is : \n", similarity[0])
