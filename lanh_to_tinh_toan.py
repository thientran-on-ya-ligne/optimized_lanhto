"""
Tinh toan lanh to BTCT (dam don gian) - doc CSV dau vao, ghi CSV dau ra.

Co so: TCVN 2737 (tai trong), TCVN 5574 (ket cau BTCT)
"""
import os
import pandas as pd
import numpy as np
import xlwings as xw
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
#%%
"""Gia tri đau vao - thay doi duoc"""
irr = 300
pre_loss = float("inf")
w1 = 0.3
w2 = 0.7
b_int = 200
h_int = 200
h_goi_int = 200
mac_bt = "B30"
mac_thep = "300V"
d_thepdoc = 6
n_thepdoc = 2

#%%
"""Gia tri thay doi theo vong lap - thay doi duoc"""
input_table = {
    "h_lt":      [150, 200, 250, 300, 350, 400],
    "h_goi":     [150, 200, 250, 300],
    "mac_bt":    ["B15", "B20", "B22.5", "B25", "B30", "B35"],
    "mac_thep":  ["240T", "300V", "400V"],
    "d_thepdoc": [6, 8, 10, 12, 14, 16, 18, 20],
    "n_thepdoc": [2, 3, 4, 5, 6],
}
rng = np.random.default_rng(42)

#%%
"""Function tai lap gia tri thay doi theo vong lap"""
def next_guess(df, history, n_change=2, max_try=irr):
    row = df.iloc[0]
    for _ in range(max_try):
        new = df.copy()
        for c in rng.choice(list(input_table), size=n_change, replace=False):
            vals = input_table[c]
            i = vals.index(row[c])
            j = int(np.clip(i + rng.choice([-1, 1]), 0, len(vals) - 1))
            new.at[0, c] = vals[j]
        key = tuple(new.iloc[0].tolist())
        if key not in history:
            history.add(key)
            return new
    raise RuntimeError

#%%
"""Goi file"""
csv_file   = "loop_ml.csv"
excel_path  = "D:\AI_Test_lanhto_CDC\Calcul_lanhto.xlsx"
input_sheet, input_anchor = "LoopAI", "A1"
output_sheet, output_anchor = "Results", "A1"


#%%
"""Khai bao cho vong lap"""
app = xw.App(visible=True)
app.display_alerts = False
app.screen_updating = False
df = pd.read_csv(csv_file)
history = {tuple(df.iloc[0].tolist())}
pre_loss = float("inf")
wb = None
best_loss = float("inf")
best_params = None

#%%
"""Vong lap"""
try:
    wb = app.books.open(excel_path)
    ws_in = wb.sheets[input_sheet]
    ws_out = wb.sheets[output_sheet]
    cur_samples = []
    d = df.copy()
    for _ in range(irr):
        d = next_guess(d, history)
        ws_in.range(input_anchor).expand().clear_contents()
        ws_in.range(input_anchor).options(index=True).value = d
        app.calculate()
        out = ws_out.range(output_anchor).expand().options(pd.DataFrame, index=True).value
        cur_samples.append(out["cur"])

    cur_all = pd.concat(cur_samples, axis=1)
    x_min = cur_all.min(axis=1)
    x_max = cur_all.max(axis=1)
    rng_ = (x_max - x_min).replace(0, 1)
    for epoch in range(irr):
        df = next_guess(df, history)
        df.to_csv(csv_file, index=False)
        df = pd.read_csv(csv_file)
        
        ws_in.range(input_anchor).expand().clear_contents()
        ws_in.range(input_anchor).options(index=True).value = df
        app.calculate()
#ws = wb.sheets["Calcul_blackbox"]
#for c in ws.range("A2:AB2"):
#print(ws.cells(1, c.column).value, "|", c.api.Text, "|", c.formula)
        
        df_1 = ws_out.range(output_anchor).expand().options(pd.DataFrame, index=True).value
        des, cur = df_1["des"], df_1["cur"]
        s_des = (des - x_min) / rng_
        s_cur = (cur - x_min) / rng_
        loss = np.mean((s_des - s_cur) ** 2)
        
        if loss < best_loss:
            best_loss = loss
            best_params = df.iloc[0].to_dict()
        if abs (pre_loss - loss) < 1e-5:
            print ("Converged, irr_no:", epoch)
            break
        pre_loss = loss
    wb.save("model_final.xlsx")
finally:
    if wb is not None:
        wb.close()
    app.quit()
#%%
"""Kiem tra ket qua"""
print("Best loss:", best_loss)
print("Best params:", best_params)
pd.DataFrame([{"loss": best_loss, **best_params}]).to_csv("best_result.csv", index=False)
