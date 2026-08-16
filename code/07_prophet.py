"""
07_prophet.py — Prophet 단독.
저장: results/model_prophet.json
"""
import warnings; warnings.filterwarnings("ignore")
import logging; logging.getLogger("prophet").setLevel(logging.ERROR)
import os; os.environ["PYTHONWARNINGS"]="ignore"
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from prophet import Prophet

from common import load_data, split, metrics, save_result, FIG

df = load_data()
full, train, valid = split(df, "consumption")

prop_train = pd.DataFrame({"ds": train.index, "y": train.values})
prop_test  = pd.DataFrame({"ds": valid.index})

m = Prophet(yearly_seasonality=True, weekly_seasonality=False, daily_seasonality=False)
try:
    m.add_country_holidays(country_name="KR")
except Exception as e:
    print("holiday add failed:", e)
m.fit(prop_train)
fc_df = m.predict(prop_test)
fc = pd.Series(fc_df["yhat"].values, index=valid.index)
info = {"forecast": fc.tolist(),
        "dates": [str(d.date()) for d in fc.index],
        **metrics(valid, fc)}
save_result("model_prophet", info)
print(f"  Prophet: MAPE={info['MAPE']:.2f}%")

# 외생변수를 추가한 Prophet
regressors = ["avg_temp", "n_factories", "log_covid"]
prop_train_exog = prop_train.copy()
prop_valid_exog = pd.DataFrame({"ds": valid.index})
for col in regressors:
    prop_train_exog[col] = df.loc[train.index, col].values
    prop_valid_exog[col] = df.loc[valid.index, col].values

m_exog = Prophet(
    yearly_seasonality=True,
    weekly_seasonality=False,
    daily_seasonality=False,
)
try:
    m_exog.add_country_holidays(country_name="KR")
except Exception as e:
    print("holiday add failed:", e)
for col in regressors:
    m_exog.add_regressor(col)

m_exog.fit(prop_train_exog)
fc_exog_df = m_exog.predict(prop_valid_exog)
fc_exog = pd.Series(fc_exog_df["yhat"].values, index=valid.index)
info_exog = {
    "regressors": regressors,
    "forecast": fc_exog.tolist(),
    "dates": [str(d.date()) for d in fc_exog.index],
    **metrics(valid, fc_exog),
}
save_result("model_prophet_exog", info_exog)
print(f"  Prophet+exog: MAPE={info_exog['MAPE']:.2f}%")

# 차트
fig, ax = plt.subplots(figsize=(11, 4.5))
ax.plot(train.iloc[-12:].index, train.iloc[-12:].values, color="#2c3e50", lw=1.0, alpha=0.4)
ax.plot(valid.index, valid.values, color="black", lw=2.5, label="실제")
ax.plot(fc.index, fc.values, color="#9b59b6", lw=2.0, label="Prophet")
ax.fill_between(fc.index, fc_df["yhat_lower"], fc_df["yhat_upper"],
                color="#9b59b6", alpha=0.15, label="80% 구간")
ax.set_title(f"Prophet 24개월 예측 (MAPE={info['MAPE']:.2f}%)")
ax.set_ylabel("소비량 (GWh)")
ax.legend(loc="upper left"); ax.grid(alpha=0.3)
plt.savefig(FIG/"fig_11_01_prophet.png"); plt.close()
print("Figure saved.")
