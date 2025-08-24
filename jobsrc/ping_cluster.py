# file: ping_cluster.py
import ray
ray.init(address="auto")   # connects to the running head
@ray.remote
def f(x): return x * x
print(ray.get([f.remote(i) for i in range(1, 9)]))

