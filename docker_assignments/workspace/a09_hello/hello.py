import os
import platform
from datetime import datetime

print("Hello from my first Docker image!")
print(f"Python version: {platform.python_version()}")
print(f"Running on: {platform.system()} {platform.machine()}")
print(f"Working directory: {os.getcwd()}")
print(f"Files here: {sorted(os.listdir('.'))}")
print(f"Time inside the container: {datetime.now():%Y-%m-%d %H:%M:%S}")
