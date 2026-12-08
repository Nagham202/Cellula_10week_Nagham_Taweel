#!/bin/bash
# Assignment 03 - Run your first container

cd "$(dirname "$0")"

NAME=my-first-nginx

# in case it's still there from a previous run
docker rm -f $NAME > /dev/null 2>&1

echo "--- Start nginx in detached mode"
docker run -d --name $NAME nginx:latest
sleep 2

echo "--- Running containers"
docker ps

echo "--- Logs"
docker logs $NAME

echo "--- Is it still running?"
docker inspect $NAME --format 'Status: {{.State.Status}}, Running: {{.State.Running}}, Started at: {{.State.StartedAt}}'

echo "--- Stop it"
docker stop $NAME

echo "--- Running containers (it is gone from this list)"
docker ps --filter name=$NAME
echo "--- All containers, including stopped (it is still here, Exited)"
docker ps -a --filter name=$NAME

echo "--- Start it again"
docker start $NAME
sleep 1
docker ps --filter name=$NAME
docker inspect $NAME --format 'Status: {{.State.Status}}, Running: {{.State.Running}}'

echo "--- Clean up"
docker rm -f $NAME
