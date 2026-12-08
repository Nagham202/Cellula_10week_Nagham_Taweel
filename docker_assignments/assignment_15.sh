#!/bin/bash
# Assignment 15 - Set resource limits and inspect usage

cd "$(dirname "$0")"

NAME=limited-worker
IMAGE=python:3.12.9-slim
# Docker has 14 CPUs and 7.7 GB on my Mac, so these are small and safe
MEMORY=256m
CPUS=0.5

docker rm -f $NAME limited-oom > /dev/null 2>&1

# holds about 100 MB and keeps one core busy, so there's something to see in docker stats
WORKLOAD='
data = bytearray(100 * 1024 * 1024)
print("Holding 100 MB and running a busy loop", flush=True)
while True:
    sum(i * i for i in range(10000))
'

echo "--- Run a container with a memory limit ($MEMORY) and a CPU limit ($CPUS of one CPU)"
docker run -d --name $NAME --memory $MEMORY --cpus $CPUS $IMAGE python -c "$WORKLOAD" || exit 1
sleep 5
docker logs $NAME

echo "--- Confirm the configured limits"
docker inspect $NAME --format 'Memory limit: {{.HostConfig.Memory}} bytes
NanoCpus: {{.HostConfig.NanoCpus}} (1,000,000,000 = 1 CPU)'

# --no-stream prints one snapshot instead of the live view, which can't be saved to a file
echo "--- Resource usage with docker stats"
for i in 1 2 3; do
    docker stats --no-stream --format 'table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.MemPerc}}' $NAME
    sleep 2
done

echo "--- Stop the container"
docker stop $NAME
docker rm $NAME

# --memory-swap equal to --memory means no extra swap, so going over the limit really kills it
echo "--- Extra: try to use 400 MB with a 256 MB limit"
docker run --name limited-oom --memory $MEMORY --memory-swap $MEMORY $IMAGE \
    python -c "data = bytearray(400 * 1024 * 1024); print('this line is never printed')"
docker inspect limited-oom --format 'Exit code: {{.State.ExitCode}}, OOMKilled: {{.State.OOMKilled}}'
docker rm limited-oom > /dev/null
