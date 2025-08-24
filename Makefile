# ---- Ray local dev Makefile ----
# Usage examples:
#   make start     # start local Ray head + dashboard
#   make status    # show cluster status
#   make ping      # submit ping_cluster.py via Ray Jobs
#   make etl       # run mini_etl.py as a Job (writes out_csv/, out_parquet/)
#   make train     # train TinyReg and save ray_results/tinyreg.pt
#   make serve     # start Ray Serve and load the trained model
#   make serve-clean # shutdown Serve deployments
#   make inspect   # preview CSV & Parquet outputs
#   make stop      # stop Ray
#   make clean     # remove out_* folders

.DEFAULT_GOAL := help

RAY ?= http://127.0.0.1:8265
OUT_DIR ?= $(CURDIR)

.PHONY: help start status stop ping etl train serve serve-clean inspect clean

help:
	@echo "Targets:"
	@echo "  start        – start local Ray head + dashboard ($(RAY))"
	@echo "  status       – show cluster status"
	@echo "  ping         – submit ping_cluster.py"
	@echo "  etl          – run mini_etl.py (writes out_csv/, out_parquet/)"
	@echo "  train        – train TinyReg and save ray_results/tinyreg.pt"
	@echo "  serve        – start Ray Serve and load the trained model"
	@echo "  serve-clean  – shutdown Serve deployments"
	@echo "  inspect      – preview CSV & Parquet outputs"
	@echo "  stop         – stop Ray"
	@echo "  clean        – remove out_*"

start:
	@echo "Starting Ray head with dashboard..."
	-@ray stop >/dev/null 2>&1 || true
	ray start --head --port=0 --include-dashboard=true
	@echo "Dashboard: $(RAY)"

status:
	ray status

stop:
	ray stop

ping:
	RAY_ADDRESS='$(RAY)' ray job submit \
	  --runtime-env-json '{"working_dir":"jobsrc","pip":["ray[data]"]}' \
	  -- python ping_cluster.py

etl:
	@echo "Submitting mini_etl.py; outputs -> $(OUT_DIR)"
	RAY_ADDRESS='$(RAY)' ray job submit \
	  --runtime-env-json '{"working_dir":"jobsrc","pip":["ray[data]","pandas","pyarrow","tqdm"],"env_vars":{"OUT_DIR":"$(OUT_DIR)"}}' \
	  -- python mini_etl.py

train:
	RAY_ADDRESS='$(RAY)' ray job submit \
	  --runtime-env-json '{"working_dir":"jobsrc","pip":["ray[data]","torch","pandas","pyarrow","tqdm"],"env_vars":{"OUT_DIR":"$(OUT_DIR)"}}' \
	  -- python train_torch.py

serve:
	@test -f "$(OUT_DIR)/ray_results/tinyreg.pt" || (echo "Model not found: $(OUT_DIR)/ray_results/tinyreg.pt. Run 'make train' first."; exit 1)
	RAY_ADDRESS='$(RAY)' ray job submit \
	  --runtime-env-json '{"working_dir":"jobsrc","pip":["ray[serve]","torch"],"env_vars":{"MODEL_PATH":"$(OUT_DIR)/ray_results/tinyreg.pt"}}' \
	  -- python serve_app.py

serve-clean:
	RAY_ADDRESS='$(RAY)' ray job submit \
	  --runtime-env-json '{"working_dir":"jobsrc","pip":["ray[serve]"]}' \
	  -- python serve_clean.py

inspect:
	@python -c "import glob,pandas as pd, pyarrow.parquet as pq; \
fs=glob.glob('out_csv/*.csv'); \
print('CSV:'); print(pd.concat((pd.read_csv(f) for f in fs), ignore_index=True).head() if fs else 'no csv'); \
print('\\nParquet:'); \
print(pq.read_table('out_parquet').to_pandas().head() if glob.glob('out_parquet/*') else 'no parquet')"

clean:
	rm -rf out_parquet out_csv ray_results