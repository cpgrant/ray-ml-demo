# jobsrc/train_torch.py
import os, json, random, numpy as np
import pandas as pd
import ray, ray.data as rd
import torch, torch.nn as nn, torch.optim as optim

SEED = 42
random.seed(SEED); np.random.seed(SEED); torch.manual_seed(SEED)
EPOCHS = 300
LR = 0.1

ray.init(address="auto")

# --- Data ---
df = pd.DataFrame({"x": list(range(1000))})
df["y"] = (df["x"] * 0.3 + 5).astype(float)

# normalize x
x_mean = df["x"].mean()
x_std  = df["x"].std()
df["x_norm"] = (df["x"] - x_mean) / x_std

ds = rd.from_pandas(df)

# --- Model ---
class TinyReg(nn.Module):
    def __init__(self): super().__init__(); self.net = nn.Linear(1, 1)
    def forward(self, x): return self.net(x)

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model = TinyReg().to(device)
optimizer = optim.SGD(model.parameters(), lr=LR)
loss_fn = nn.MSELoss()

# --- Train on normalized x ---
for epoch in range(EPOCHS):
    total_loss = 0.0
    for batch in ds.iter_batches(batch_size=256, batch_format="pandas"):
        x = torch.tensor(batch["x_norm"].values, dtype=torch.float32).reshape(-1,1).to(device)
        y = torch.tensor(batch["y"].values,      dtype=torch.float32).reshape(-1,1).to(device)
        optimizer.zero_grad()
        loss = loss_fn(model(x), y)
        loss.backward(); optimizer.step()
        total_loss += loss.item()
    if epoch % 50 == 0 or epoch == EPOCHS - 1:
        print(f"Epoch {epoch}: total_loss={total_loss:.6f}")

# Inspect learned params
w = model.net.weight.detach().cpu().item()
b = model.net.bias.detach().cpu().item()
print(f"Learned (on x_norm): w={w:.6f}, b={b:.6f}")

# --- Save checkpoint with stats ---
out_dir = os.environ.get("OUT_DIR", os.getcwd())
dest_dir = os.path.join(out_dir, "ray_results")
os.makedirs(dest_dir, exist_ok=True)
ckpt_path = os.path.join(dest_dir, "tinyreg.pt")

torch.save({"state_dict": model.state_dict(),
            "x_mean": float(x_mean), "x_std": float(x_std)}, ckpt_path)
print(f"✅ Saved checkpoint to {ckpt_path}")

ray.shutdown()