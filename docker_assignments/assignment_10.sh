#!/bin/bash
# Assignment 10 - Use Docker image tags

cd "$(dirname "$0")"

TAG_A=python:3.12.9-slim
TAG_B=python:3.12.9-alpine
APP_DIR=workspace/a10_pinned
MY_IMAGE=python-tags-demo

echo "--- Pull two tags of the official Python image"
docker pull $TAG_A
docker pull $TAG_B

echo "--- Both images locally"
docker images python

echo "--- Compare image details"
for tag in $TAG_A $TAG_B; do
    echo "[$tag]"
    docker image inspect $tag --format '  ID: {{.Id}}
  Created: {{.Created}}
  Platform: {{.Os}}/{{.Architecture}}
  Size: {{.Size}} bytes
  Layers: {{len .RootFS.Layers}}
  Default command: {{json .Config.Cmd}}'
    docker image inspect $tag --format '{{range .Config.Env}}{{println .}}{{end}}' | grep PYTHON_VERSION | sed 's/^/  /'
    docker run --rm $tag sh -c 'echo "  OS: $(grep PRETTY_NAME /etc/os-release | cut -d= -f2)"'
done

echo "--- My Dockerfile uses a specific tag, not latest"
cat $APP_DIR/Dockerfile

echo "--- Build my image with a version tag"
docker build -t $MY_IMAGE:1.0.0 $APP_DIR || exit 1

echo "--- Run it"
docker run --rm $MY_IMAGE:1.0.0

echo "--- Record its tag"
docker images $MY_IMAGE
docker image inspect $MY_IMAGE:1.0.0 --format 'RepoTags: {{json .RepoTags}}'

# a tag is just a name pointing at an image, so two tags can point at the same one
echo "--- Add a second tag to the same image"
docker tag $MY_IMAGE:1.0.0 $MY_IMAGE:latest
docker images $MY_IMAGE
echo "Same image ID for both tags:"
docker image inspect $MY_IMAGE:1.0.0 --format '  1.0.0  -> {{.Id}}'
docker image inspect $MY_IMAGE:latest --format '  latest -> {{.Id}}'

echo "--- Clean up the extra tag (the image stays, it still has 1.0.0)"
docker rmi $MY_IMAGE:latest
docker images $MY_IMAGE
