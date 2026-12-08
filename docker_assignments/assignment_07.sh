#!/bin/bash
# Assignment 07 - Work with Docker volumes

cd "$(dirname "$0")"

VOLUME=lab-data
IMAGE=ubuntu:24.04

docker rm -f volume-writer volume-reader > /dev/null 2>&1
docker volume rm $VOLUME > /dev/null 2>&1

echo "--- Create a named volume"
docker volume create $VOLUME
docker volume ls --filter name=$VOLUME

echo "--- Inspect the volume"
docker volume inspect $VOLUME

echo "--- Container 1: mount the volume at /data and write a file"
docker run --name volume-writer -v $VOLUME:/data $IMAGE bash -c '
echo "Saved by container 1 at $(date)" > /data/note.txt
ls -l /data
cat /data/note.txt
'

echo "--- Which volume is mounted where in container 1"
docker inspect volume-writer --format '{{range .Mounts}}Type: {{.Type}}, Volume: {{.Name}}, Mounted at: {{.Destination}}{{println}}{{end}}'

echo "--- Remove container 1"
docker rm volume-writer
docker ps -a --filter name=volume-writer --format '{{.Names}}'
echo "Container 1 is gone"

echo "--- The volume still exists"
docker volume ls --filter name=$VOLUME

echo "--- Container 2: a new container using the same volume"
docker run --name volume-reader -v $VOLUME:/data $IMAGE bash -c '
echo "I am container $(hostname)"
ls -l /data
cat /data/note.txt
'

echo "--- For comparison: a container WITHOUT the volume does not have the file"
docker run --rm $IMAGE bash -c 'ls /data 2>&1 || true'

# the volume can only be removed once no container is using it
echo "--- Clean up (containers first, then the volume)"
docker rm volume-reader
docker volume rm $VOLUME
