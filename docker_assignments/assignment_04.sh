#!/bin/bash
# Assignment 04 - Publish a container port

cd "$(dirname "$0")"

NAME=web-port-demo

# only pauses when I run it myself in a terminal, so I have time to open the page
pause_for_browser() {
    if [ -t 0 ]; then
        read -p "Open $1 in your browser, take a screenshot, then press Enter... "
    fi
}

docker rm -f $NAME > /dev/null 2>&1

# 8090 because my house-price-api container is already using 8080
echo "--- Run nginx with host port 8090 mapped to container port 80"
docker run -d --name $NAME -p 8090:80 nginx:latest || exit 1
sleep 2

echo "--- The mapping Docker created"
docker ps --filter name=$NAME --format 'Name: {{.Names}}  Ports: {{.Ports}}'
docker port $NAME

echo "--- Check the welcome page on http://localhost:8090"
curl -s http://localhost:8090 | grep -o "<title>.*</title>"
pause_for_browser http://localhost:8090

echo "--- Stop and remove the container"
docker stop $NAME
docker rm $NAME

echo "--- Port 8090 no longer answers"
curl -s --max-time 2 http://localhost:8090 > /dev/null || echo "Connection refused, as expected"

echo "--- Run it again with a different host port: 8091 -> 80"
docker run -d --name $NAME -p 8091:80 nginx:latest || exit 1
sleep 2
docker port $NAME

echo "--- Check the welcome page on http://localhost:8091"
curl -s http://localhost:8091 | grep -o "<title>.*</title>"
pause_for_browser http://localhost:8091

echo "--- Clean up"
docker rm -f $NAME
