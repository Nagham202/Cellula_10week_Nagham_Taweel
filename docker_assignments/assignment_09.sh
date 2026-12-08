#!/bin/bash
# Assignment 09 - Build an image with a Dockerfile

cd "$(dirname "$0")"

APP_DIR=workspace/a09_hello
TAG=hello-python:1.0

echo "--- The Dockerfile"
cat $APP_DIR/Dockerfile

echo "--- The Python script"
cat $APP_DIR/hello.py

echo "--- Build the image"
docker build -t $TAG $APP_DIR || exit 1

echo "--- The new image"
docker images $TAG

echo "--- Settings that came from WORKDIR and CMD"
docker image inspect $TAG --format 'WorkingDir: {{.Config.WorkingDir}}
Cmd: {{json .Config.Cmd}}'

echo "--- Run it (output)"
docker run --rm $TAG

# anything after the image name replaces CMD, just for this run
echo "--- CMD is only a default: replace it for one run"
docker run --rm $TAG python -c "print('CMD replaced from the command line')"
