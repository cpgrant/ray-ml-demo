import ray
from ray import serve

ray.init(address="auto")
try:
    serve.shutdown()
    print("Serve shutdown OK")
except Exception as e:
    print(f"Serve shutdown error: {e}")