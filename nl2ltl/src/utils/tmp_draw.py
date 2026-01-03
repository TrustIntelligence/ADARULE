import os
import pandas as pd
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def read_data(path):
    Equivalence_num = []

    data_paths = [os.path.join(path, f) for f in os.listdir(path) if f.endswith('.xlsx')]
    sorted_files = sorted(data_paths, key=os.path.getmtime)
    for file in sorted_files:
        data = pd.read_excel(file)
        Equivalence_num.append(data['Equivalence'].value_counts()[True])
    return Equivalence_num

def draw_image(train_data,valid_data, save_path):
    plt.figure(figsize=(10, 5))
    plt.plot(train_data, label='train Data', marker='o', color='red')
    plt.plot(valid_data, label='valid Data', marker='o', color='blue')
    plt.title('Spot Equivalents Under Each Epoch')
    plt.xlabel('Epoch')
    plt.ylabel('Spot Equivalents')
    plt.legend()
    plt.grid(True)
    plt.xticks(range(len(valid_data)))
    spot_plot_filename = f"Spot_Equivalents_plot.png"
    spot_plot_path = os.path.join(save_path, spot_plot_filename)
    plt.savefig(spot_plot_path)
    print(f"Spot Equivalents plot saved at {spot_plot_path}")

train_data_path = 'MyExp/v2-100/deepseek-word-v3-0504-2'
valid_data_path = 'MyExp/v2-100/deepseek-word-v3-0504-2/valid'
# train_data_path = 'MyExp/v2-100/deepseek-buchi'
# valid_data_path = 'MyExp/v2-100/deepseek-buchi/valid'
train_data = read_data(train_data_path)
valid_data = read_data(valid_data_path)
print("training data : ", train_data)
print("valid data : ", valid_data)
draw_image(train_data,valid_data,train_data_path)
