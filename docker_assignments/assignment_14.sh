#!/bin/bash
# Assignment 14 - Write a Docker Compose file

# docker compose looks for compose.yaml in the folder it's run from
cd "$(dirname "$0")/workspace/a14_compose"

echo "--- compose.yaml"
cat compose.yaml

# in case an earlier run is still up
docker compose down -v > /dev/null 2>&1

echo "--- Build and start in detached mode"
docker compose up -d --build 2>&1 | grep -vE "^#|^ *$" || exit 1
sleep 3

echo "--- Status"
docker compose ps

echo "--- Use the app on http://localhost:8093 (3 requests)"
for i in 1 2 3; do curl -s http://localhost:8093/; echo; done
curl -s http://localhost:8093/health; echo

echo "--- What Compose created for me"
docker network ls --filter name=compose-demo --format 'Network: {{.Name}}'
docker volume ls --filter name=compose-demo --format 'Volume: {{.Name}}'

echo "--- Logs (all services)"
docker compose logs --no-color

echo "--- Stop the services (containers are kept)"
docker compose stop
docker compose ps -a

echo "--- Start again: the visit counter continues (data is in the volume)"
docker compose start
sleep 3
curl -s http://localhost:8093/; echo

# -v deletes the volume too, so the next run starts counting from 1 again
echo "--- Remove everything"
docker compose down -v
docker compose ps -a
