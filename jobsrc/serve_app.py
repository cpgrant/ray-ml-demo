# jobsrc/serve_app.py
import os
import torch, torch.nn as nn
import ray
from ray import serve
from starlette.requests import Request

ray.init(address="auto")
serve.start(detached=False)

class TinyReg(nn.Module):
    def __init__(self): super().__init__(); self.net = nn.Linear(1,1)
    def forward(self, x): return self.net(x)

@serve.deployment
class Regressor:
    def __init__(self):
        path = os.environ.get("MODEL_PATH", "ray_results/tinyreg.pt")
        print(f"Loading checkpoint from {path}")
        ckpt = torch.load(path, map_location="cpu")
        self.model = TinyReg()
        self.model.load_state_dict(ckpt["state_dict"])
        self.model.eval()
        self.x_mean = ckpt["x_mean"]
        self.x_std  = ckpt["x_std"]

    async def __call__(self, request: Request):
        payload = await request.json()
        x_val = float(payload["x"])
        x_norm = (x_val - self.x_mean) / self.x_std
        with torch.no_grad():
            y = self.model(torch.tensor([[x_norm]], dtype=torch.float32)).item()
        return {"y": y}

app = Regressor.bind()
serve.run(app, route_prefix="/predict")
print("Serving on http://127.0.0.1:8000/predict")