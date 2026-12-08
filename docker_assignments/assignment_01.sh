#!/bin/bash
# Assignment 01 - Install Docker and verify it

cd "$(dirname "$0")"

echo "--- Operating system"
sw_vers
echo "Chip: $(uname -m)"

echo "--- Docker CLI version"
docker --version

echo "--- docker version"
docker version

echo "--- docker info"
docker info

# docker info fails when the daemon isn't running, so it works as a simple check
echo "--- Is the daemon running?"
if docker info > /dev/null 2>&1; then
    echo "Yes, the Docker daemon is running"
else
    echo "No, start Docker Desktop first"
    exit 1
fi

echo "--- docker run hello-world"
docker run --rm hello-world
