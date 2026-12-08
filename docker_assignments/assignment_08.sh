#!/bin/bash
# Assignment 08 - Share files with bind mounts

cd "$(dirname "$0")"

NAME=bind-mount-demo
# bind mounts need the full path, a relative one doesn't work with -v
HOST_DIR="$(pwd)/workspace/a08_site"
# the folder nginx serves files from
CONTAINER_DIR=/usr/share/nginx/html

docker rm -f $NAME > /dev/null 2>&1

echo "--- Create a folder with a text file on my Mac"
mkdir -p "$HOST_DIR"
echo "Version 1: written on the host" > "$HOST_DIR/message.txt"
ls -l "$HOST_DIR"

echo "--- Run nginx with the folder bind-mounted"
docker run -d --name $NAME -p 8092:80 -v "$HOST_DIR":$CONTAINER_DIR:ro nginx:latest || exit 1
sleep 2

echo "--- The mount Docker created"
docker inspect $NAME --format '{{range .Mounts}}Type: {{.Type}}{{println}}Source (host): {{.Source}}{{println}}Destination (container): {{.Destination}}{{println}}Read-write: {{.RW}}{{end}}'

echo "--- Read the file from the container"
docker exec $NAME cat $CONTAINER_DIR/message.txt
echo "--- Read the file through nginx: http://localhost:8092/message.txt"
curl -s http://localhost:8092/message.txt

echo "--- Change the file on the host (no restart, no copy)"
echo "Version 2: edited on the host at $(date '+%H:%M:%S')" > "$HOST_DIR/message.txt"

echo "--- Read it again from the container: the change is already there"
docker exec $NAME cat $CONTAINER_DIR/message.txt
curl -s http://localhost:8092/message.txt

echo "--- Try to write from the container (blocked by :ro)"
docker exec $NAME sh -c "echo hacked > $CONTAINER_DIR/message.txt" 2>&1 || true

echo "--- Clean up the container (the folder on the host stays)"
docker rm -f $NAME
ls -l "$HOST_DIR"
