
# Ray ETL + Training + Serving Demo

This repository demonstrates an **end-to-end machine learning workflow** using [Ray](https://www.ray.io/):

- **ETL (Extract–Transform–Load):** process tabular data and export as CSV/Parquet.  
- **Training:** stream data batches into PyTorch for model training.  
- **Serving:** deploy the trained model as a web endpoint via Ray Serve.  

It’s a compact portfolio example showing how Ray can unify **data pipelines, ML training, and inference serving**.

---

## Features

- **Ray Data** for distributed ETL (read/write CSV & Parquet).  
- **PyTorch model training** (linear regression demo).  
- **Ray Serve** for scalable REST API inference.  
- **Makefile automation** for common workflows.  
- **Clean project layout** (`jobsrc/` for job scripts).  

---

## Quickstart

### 1. Setup

Clone the repo and create a virtual environment:

```bash
git clone https://github.com/<your-username>/ray-ml-demo.git
cd ray-ml-demo
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

2. Start Ray locally

make start

This starts a Ray head node with dashboard at http://127.0.0.1:8265.

3. Run ETL

make etl

Processes a toy dataset and writes outputs to:
	•	out_csv/
	•	out_parquet/

Preview results:

make inspect

4. Train the model

make train

Trains a simple regression model (TinyReg) on Ray Data batches and saves artifact:

ray_results/tinyreg.pt

5. Serve the model

make serve

Deploys the trained model with Ray Serve at:

http://127.0.0.1:8000/predict

6. Query the API

curl -s -X POST -H "Content-Type: application/json" \
  -d '{"x": 7}' http://127.0.0.1:8000/predict

Response:

{"y": 7.1}


⸻

Project Layout

.
├── jobsrc/           # Python job scripts
│   ├── ping_cluster.py   # simple Ray connectivity test
│   ├── mini_etl.py       # ETL pipeline with Ray Data
│   ├── train_torch.py    # PyTorch training loop on Ray
│   └── serve_app.py      # Ray Serve deployment
├── Makefile          # automation (start, etl, train, serve, etc.)
├── requirements.txt  # pinned dependencies
└── README.md


⸻

Requirements

See requirements.txt:
	•	ray[data]==2.48.0
	•	ray[serve]==2.48.0
	•	torch
	•	pandas, pyarrow, tqdm

⸻

Why Ray?

Ray makes it simple to scale from a laptop to a cluster:
	•	One framework for ETL, ML training, and serving.
	•	Distributed by default — no need to rewrite pipelines when data grows.
	•	Serve integration turns models into production endpoints with minimal code.

⸻

License

MIT — feel free to use this demo as a template.

---
