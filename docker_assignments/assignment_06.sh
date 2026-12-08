#!/bin/bash
# Assignment 06 - Use environment variables

cd "$(dirname "$0")"

NAME=env-demo
IMAGE=python:3.12.9-slim

docker rm -f $NAME > /dev/null 2>&1

echo "--- Run Python with environment variables from the command line"
docker run --name $NAME \
    -e APP_ENV=development \
    -e GREETING="Hello from inside Docker" \
    -e MAX_ITEMS=5 \
    $IMAGE \
    python -c "
import os
print('APP_ENV   =', os.environ['APP_ENV'])
print('GREETING  =', os.environ['GREETING'])
print('MAX_ITEMS =', int(os.environ['MAX_ITEMS']) * 2, '(read as text, turned into a number and doubled)')
print('NOT_SET   =', os.environ.get('NOT_SET', 'default value used'))
"

echo "--- Inspect: environment stored in the container configuration"
docker inspect $NAME --format '{{range .Config.Env}}{{println .}}{{end}}'

echo "--- Same image, different value"
docker run --rm -e APP_ENV=production $IMAGE python -c "import os; print('APP_ENV =', os.environ['APP_ENV'])"

echo "--- Variables from a file with --env-file"
printf 'APP_ENV=testing\nGREETING=Loaded from a file\n' > a06.env
docker run --rm --env-file a06.env $IMAGE python -c "import os; print(os.environ['APP_ENV'], '|', os.environ['GREETING'])"
rm a06.env

echo "--- Clean up"
docker rm $NAME
