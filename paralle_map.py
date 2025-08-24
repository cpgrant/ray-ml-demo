# ray_tasks_demo.py
import ray, time
ray.init(address="auto")
@ray.remote
def burn(t): time.sleep(t); return t
print(ray.get([burn.remote(1) for _ in range(16)]))  # should finish ~1s