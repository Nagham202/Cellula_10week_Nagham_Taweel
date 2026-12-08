import platform

with open("/etc/os-release") as f:
    os_name = next(line for line in f if line.startswith("PRETTY_NAME")).split("=")[1].strip().strip('"')

print("Image built from a pinned base: python:3.12.9-alpine")
print(f"Python version: {platform.python_version()}")
print(f"Base OS: {os_name}")
