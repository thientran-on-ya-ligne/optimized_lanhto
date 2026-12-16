"""
Toi uu tinh toan lanh to

Co so: TCVN 2737 (tai trong), TCVN 5574 (ket cau BTCT)
"""

"""Nhap library va module"""
import os
import pandas as pd
import numpy as np
import xlwings as xw
import optuna
# import random 
from pathlib import Path
# from scipy.optimize import minimize

"""Chuyen ve folder dang duoc mo"""
os.chdir(Path(__file__).resolve().parent)

#%%
"""Khai bao gia tri vong lap"""
timelm = 600 #thoi gian toi da de xu li
irr = 500 #so vong lap
# njob = 4 #so luong xu li
rng = np.random.default_rng(42)
input_table = {
    "h_lt":      [100, 150, 200, 250, 300, 350],
    "h_goi":     [200, 250, 300],
    "mac_bt":    ["B15", "B20", "B22.5", "B25", "B30", "B35"],
    "mac_thep":  ["240T", "300V", "400V"],
    "d_thepdoc": [6, 8, 10, 12],
    "n_thepdoc": [2, 3, 4],
}

initial = {
    "h_lt":      200,
    "h_goi":     200,
    "mac_bt":    "B20",
    "mac_thep":  "240V",
    "d_thepdoc": 6,
    "n_thepdoc": 2,
}

#%%
"""Load file"""
csv_file   = "loop_ml.csv"
excel_path  = "D:\AI_Test_lanhto_CDC\Calcul_lanhto.xlsx"
input_sheet, input_anchor = "LoopAI", "A1"
output_sheet, output_anchor = "Results", "A1"

#%%
"""Coordinate descent method - to hop qua lon - mat thoi gian tim cuc tieu"""
# irr_loop = 6
# num_multist = 10
# max_scan = 3
# cache = {}

# def loss_fn(idx):
#     if idx not in cache:
#         params = np.array([input_table[i][k] for i, k in enumerate(idx)])
#         cache[idx] = compute_loss(params)
#     return cache[idx]

# def coordinate_descent(start):
#     cur = list(start)
#     cur_loss = loss_fn(tuple(cur))

#     for _ in range(max_scan):
#         improved = False
#         for i in random.sample(range(irr_loop), irr_loop):  # thứ tự biến ngẫu nhiên
#             for k in range(len(input_table[i])):
#                 if k == cur[i]:
#                     continue
#                 trial = cur[:i] + [k] + cur[i + 1:]
#                 trial_loss = loss_fn(tuple(trial))
#                 if trial_loss < cur_loss:
#                     cur, cur_loss, improved = trial, trial_loss, True
#         if not improved:
#             break
#     return cur_loss, tuple(cur)


# random.seed(42)
# starts = [[random.randrange(len(input_table[i])) for i in range(irr_loop)]
#           for _ in range(num_multist)]
# best_loss, best_combo = min(coordinate_descent(s) for s in starts)

# best_values = [input_table[i][k] for i, k in enumerate(best_combo)]

# print(f'Tổ hợp tối ưu: {best_values}')


"""Random search method - to hop qua lon - mat thoi gian tim cuc tieu"""
# def next_guess(df, history, n_change=2, irr_loop=5):
#     row = df.iloc[0]
#     for _ in range(irr_loop):
#         new = df.copy()
#         for c in rng.choice(list(input_table), size=n_change, replace=False):
#             vals = input_table[c]
#             i = vals.index(row[c])
#             j = int(np.clip(i + rng.choice([-1, 1]), 0, len(vals) - 1))
#             new.at[0, c] = vals[j]
#         key = tuple(new.iloc[0].tolist())
#         if key not in history:
#             history.add(key)
#             return new
#     raise RuntimeError

#%%
"""Khai bao cho vong lap"""
app = xw.App(visible=True)
app.display_alerts = False
app.screen_updating = False
df = pd.read_csv(csv_file)
history = {tuple(df.iloc[0].tolist())}
pre_loss = float("inf")
wb = None

#%%
"""Mo excel cho toan bo cac lan chay optimize"""
try:
    wb = app.books.open(excel_path)
    ws_in = wb.sheets[input_sheet]
    ws_out = wb.sheets[output_sheet]
    d = df.copy()
#%%
    """Optuna_lua_chon_tham_so"""
    # sampler = optuna.samplers.TPESampler(
    #     seed=42,               # kết quả lặp lại được
    #     n_startup_trials=30,   # số trial đầu chọn ngẫu nhiên để "khám phá"
    #     multivariate=True,     # xét tương quan giữa các biến
    #     )
    def optimize (trial):

        params = {k: trial.suggest_categorical(k, v) for k, v in input_table.items()}
        d_op = pd.DataFrame([params])

        """Goi excel va thay doi du lieu dau vao"""
        ws_in.range(input_anchor).expand().clear_contents()
        ws_in.range(input_anchor).options(index=True).value = d_op
        app.calculate()
        d_op.to_csv(csv_file, index=False)
        df_1 = ws_out.range(output_anchor).expand().options(pd.DataFrame, index=True).value
        am, ar, As, Att = df_1["am"], df_1["ar"], df_1["As"], df_1["Att"]
            
        """Chuan hoa truoc khi tinh loss"""
        am_log = np.log1p(am)
        ar_log = np.log1p(ar)
        As_log = np.log1p(As)
        Att_log = np.log1p(Att)
        
        """Tinh loss"""
        loss = ((0.7*(ar_log.iloc[0] - am_log.iloc[0]) + 0.3*(As_log.iloc[0] - Att_log.iloc[0]))/2) ** 2
        
        print ("Loss:", loss)
        wb.save("model_final.xlsx")
        return loss
    
    study = optuna.create_study(direction="minimize", sampler=optuna.samplers.QMCSampler(seed=42, scramble=True))
    study.optimize(optimize, n_trials=2**8)
    study.sampler = optuna.samplers.TPESampler(
        seed=42,
        multivariate=False,
        group=False,
        n_startup_trials=200,
        n_ei_candidates=48,
        constant_liar=False,
        )
    study.optimize(optimize, n_trials=irr, timeout=600)
finally:
    if wb is not None:
        wb.close()
    app.quit()

