#!/bin/bash
# Assignment 05 - Explore container lifecycle commands

cd "$(dirname "$0")"

NAME=ubuntu-lifecycle

docker rm -f $NAME > /dev/null 2>&1

# -i keeps the input open, otherwise bash has nothing to read and exits right away
echo "--- create"
docker create -i --name $NAME ubuntu:24.04 bash
docker ps -a --filter name=$NAME --format 'Status: {{.Status}}'

# these lines go into the container's shell, the same as typing them after docker start -ai
echo "--- start, run basic Linux commands inside, then exit"
docker start -ai $NAME << 'EOF'
echo "whoami: $(whoami)"
echo "hostname: $(hostname)"
echo "pwd: $(pwd)"
grep PRETTY_NAME /etc/os-release
echo "Kernel: $(uname -r)"
ls /
mkdir -p /lab && echo "created inside the container" > /lab/note.txt
cat /lab/note.txt
exit
EOF

# bash was the main process, so when it exited the container stopped too
echo "--- Status after exit"
docker ps -a --filter name=$NAME --format 'Status: {{.Status}}'

echo "--- restart"
docker restart $NAME
sleep 1
docker ps --filter name=$NAME --format 'Status: {{.Status}}'

echo "--- exec: the file made before exit is still there"
docker exec $NAME cat /lab/note.txt
docker exec $NAME ls -l /lab

echo "--- logs"
docker logs $NAME

echo "--- stop"
docker stop $NAME
docker ps -a --filter name=$NAME --format 'Status: {{.Status}}'

echo "--- rm"
docker rm $NAME
docker ps -a --filter name=$NAME --format '{{.Names}}'
echo "Container removed"
