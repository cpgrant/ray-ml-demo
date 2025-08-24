# ray_ok.py
import ray
ray.init(address="auto")   # connect to the running cluster

@ray.remote
def f(x): return x * x

print(ray.get([f.remote(i) for i in range(1, 9)]))