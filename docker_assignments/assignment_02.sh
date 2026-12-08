#!/bin/bash
# Assignment 02 - Pull and inspect an image

cd "$(dirname "$0")"

echo "--- Search Docker Hub for nginx"
docker search --limit 3 nginx

echo "--- Pull the latest nginx image"
docker pull nginx:latest

echo "--- Images stored locally"
docker images

# the full output is a long JSON, so I keep it in a file and print only the useful parts below
docker image inspect nginx:latest > outputs/nginx_inspect.json
echo "--- Full inspect output saved to outputs/nginx_inspect.json ($(wc -l < outputs/nginx_inspect.json) lines)"

echo "--- Image ID, creation date, size"
docker image inspect nginx:latest --format 'ID: {{.Id}}
Created: {{.Created}}
Size: {{.Size}} bytes'

echo "--- OS and architecture"
docker image inspect nginx:latest --format '{{.Os}}/{{.Architecture}}'

echo "--- Exposed ports"
docker image inspect nginx:latest --format '{{json .Config.ExposedPorts}}'

echo "--- Environment variables"
docker image inspect nginx:latest --format '{{range .Config.Env}}{{println .}}{{end}}'

echo "--- Entrypoint and default command"
docker image inspect nginx:latest --format 'Entrypoint: {{json .Config.Entrypoint}}
Cmd: {{json .Config.Cmd}}
StopSignal: {{.Config.StopSignal}}'

echo "--- Layers"
docker image inspect nginx:latest --format '{{range .RootFS.Layers}}{{println .}}{{end}}'
echo "Number of layers: $(docker image inspect nginx:latest --format '{{len .RootFS.Layers}}')"

echo "--- How each layer was made"
docker history nginx:latest
