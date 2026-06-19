"""
08_rnn_lstm.py — RNN, LSTM (PyTorch).
저장: results/model_rnn.json, model_lstm.json
"""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
import torch
import torch.nn as nn

from common import load_data, split, metrics, save_result, FIG

torch.manual_seed(42); np.random.seed(42)

df = load_data()
full, train, valid = split(df, "consumption")

df["y_lag12"] = df["consumption"].shift(12)
df["month_int"] = df.index.month
features = ["y_lag12", "month_int", "avg_temp", "days_in_month",
            "holidays_weekday", "n_factories", "log_covid"]

X_tr = df.loc["2012-01-01":"2021-12-01", features].values.astype(np.float32)
y_tr = df.loc["2012-01-01":"2021-12-01", "consumption"].values.astype(np.float32)
X_te = df.loc["2022-01-01":"2023-12-01", features].values.astype(np.float32)
y_te = df.loc["2022-01-01":"2023-12-01", "consumption"].values.astype(np.float32)

# 표준화 (학습 데이터 기준)
xm, xs = X_tr.mean(0), X_tr.std(0); xs[xs==0]=1
ym, ys = y_tr.mean(), y_tr.std()
X_tr_n = (X_tr - xm) / xs
X_te_n = (X_te - xm) / xs
y_tr_n = (y_tr - ym) / ys

# (samples, timesteps=1, features) 형태
Xt_tr = torch.tensor(X_tr_n).unsqueeze(1)
Xt_te = torch.tensor(X_te_n).unsqueeze(1)
Yt_tr = torch.tensor(y_tr_n).unsqueeze(1)

class RNNModel(nn.Module):
    def __init__(self, in_dim, hidden=50, cell="rnn"):
        super().__init__()
        if cell == "rnn":
            self.rnn = nn.RNN(in_dim, hidden, batch_first=True, nonlinearity="tanh")
        else:
            self.rnn = nn.LSTM(in_dim, hidden, batch_first=True)
        self.fc = nn.Linear(hidden, 1)
    def forward(self, x):
        out, _ = self.rnn(x)
        return self.fc(out[:, -1, :])

def train_model(cell, epochs=200, lr=0.005):
    torch.manual_seed(42)
    model = RNNModel(X_tr.shape[1], hidden=50, cell=cell)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    loss_fn = nn.MSELoss()
    for ep in range(epochs):
        opt.zero_grad()
        pred = model(Xt_tr)
        loss = loss_fn(pred, Yt_tr)
        loss.backward()
        opt.step()
    model.eval()
    with torch.no_grad():
        pred_n = model(Xt_te).numpy().flatten()
    pred = pred_n * ys + ym
    return pred

print("Training RNN...")
fc_rnn = train_model("rnn")
fc_rnn = pd.Series(fc_rnn, index=df.loc["2022-01-01":"2023-12-01"].index)
info_rnn = {"forecast": fc_rnn.tolist(),
            "dates": [str(d.date()) for d in fc_rnn.index],
            **metrics(y_te, fc_rnn)}
save_result("model_rnn", info_rnn)
print(f"  RNN: MAPE={info_rnn['MAPE']:.2f}%")

print("Training LSTM...")
fc_lstm = train_model("lstm")
fc_lstm = pd.Series(fc_lstm, index=df.loc["2022-01-01":"2023-12-01"].index)
info_lstm = {"forecast": fc_lstm.tolist(),
             "dates": [str(d.date()) for d in fc_lstm.index],
             **metrics(y_te, fc_lstm)}
save_result("model_lstm", info_lstm)
print(f"  LSTM: MAPE={info_lstm['MAPE']:.2f}%")

# 차트
fig, ax = plt.subplots(figsize=(11, 4.5))
ax.plot(train.iloc[-12:].index, train.iloc[-12:].values, color="#2c3e50", lw=1.0, alpha=0.4)
ax.plot(fc_rnn.index, y_te, color="black", lw=2.5, label="실제")
ax.plot(fc_rnn.index, fc_rnn.values, color="#27ae60", lw=1.8, label=f"RNN ({info_rnn['MAPE']:.2f}%)")
ax.plot(fc_lstm.index, fc_lstm.values, color="#9b59b6", lw=1.8, label=f"LSTM ({info_lstm['MAPE']:.2f}%)")
ax.set_title("RNN과 LSTM의 24개월 예측")
ax.set_ylabel("소비량 (GWh)"); ax.legend(loc="upper left"); ax.grid(alpha=0.3)
plt.savefig(FIG/"fig_10_01_rnn_lstm.png"); plt.close()
print("Figure saved.")
