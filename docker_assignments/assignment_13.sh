#!/bin/bash
# Assignment 13 - Connect containers with a user-defined network

cd "$(dirname "$0")"

NETWORK=lab-net
SERVER=web-server
# alpine is tiny and already has wget and nslookup
CLIENT_IMAGE=alpine:3.21

docker rm -f $SERVER > /dev/null 2>&1
docker network rm $NETWORK > /dev/null 2>&1

echo "--- Create a user-defined bridge network"
docker network create --driver bridge $NETWORK
docker network ls --filter name=$NETWORK

echo "--- Run the web server on the network (no host port)"
docker run -d --name $SERVER --network $NETWORK nginx:latest || exit 1
sleep 2
docker ps --filter name=$SERVER --format 'Name: {{.Names}}  Ports: {{.Ports}}  Networks: {{.Networks}}'

echo "--- From the client container: look up the server's name"
docker run --rm --network $NETWORK $CLIENT_IMAGE nslookup $SERVER

echo "--- From the client container: request http://$SERVER (by name, port 80)"
docker run --rm --network $NETWORK $CLIENT_IMAGE sh -c "wget -qO- http://$SERVER | grep -o '<title>.*</title>'"

# the client needs to stay up for a few seconds so it shows in the inspect output
echo "--- Both containers on the network (inspect, while a client is running)"
docker run -d --rm --name web-client --network $NETWORK $CLIENT_IMAGE sleep 10 > /dev/null
docker network inspect $NETWORK --format '{{range .Containers}}{{.Name}}: {{.IPv4Address}}{{println}}{{end}}'
docker rm -f web-client > /dev/null

echo "--- From my Mac: the server is not reachable, because no port was published"
curl -s --max-time 2 http://localhost:80 > /dev/null && echo "reachable" || echo "Not reachable from the host, as expected"

echo "--- For comparison: a client on the DEFAULT bridge network cannot find it"
docker run --rm $CLIENT_IMAGE sh -c "wget -qO- -T 3 http://$SERVER 2>&1 | head -1" || true

echo "--- Clean up"
docker rm -f $SERVER
docker network rm $NETWORK
