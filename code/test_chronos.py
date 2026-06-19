import pandas as pd
import numpy as np
import torch
import sys

def mape(y_true, y_pred):
    return np.mean(np.abs((y_true - y_pred) / y_true)) * 100

try:
    from chronos import ChronosPipeline
except ImportError:
    print("Chronos not installed.")
    sys.exit(1)

# Load data
df = pd.read_csv("D:/Research/tsf/MonthlyLoad.csv")
df['Date'] = pd.to_datetime(df['Date'])
df.set_index('Date', inplace=True)

train = df.loc["2012":"2021", "consumption"]
test = df.loc["2022":"2023", "consumption"]

pipe = ChronosPipeline.from_pretrained(
    "amazon/chronos-t5-small",
    device_map="cuda" if torch.cuda.is_available() else "cpu",
    torch_dtype=torch.bfloat16,
)

context = torch.tensor(train.values, dtype=torch.float32)
# predict
forecast = pipe.predict(context, prediction_length=24, num_samples=20)
median = np.median(forecast[0].numpy(), axis=0)

error = mape(test.values, median)
print(f"Chronos MAPE: {error:.2f}%")
