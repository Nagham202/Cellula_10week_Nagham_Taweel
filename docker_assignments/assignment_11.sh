#!/bin/bash
# Assignment 11 - Dockerize a small Python application

cd "$(dirname "$0")"

APP_DIR=workspace/a11_app
TAG=mortgage-calculator:1.0

echo "--- Files"
ls -l $APP_DIR
echo "[requirements.txt]"
cat $APP_DIR/requirements.txt
echo "[Dockerfile]"
cat $APP_DIR/Dockerfile

echo "--- On the host: is tabulate installed?"
python3 -c "import tabulate" 2>&1 | tail -1
echo "--- On the host: can the app run?"
python3 $APP_DIR/app.py 2>&1 | tail -1

echo "--- Build the image"
docker build -t $TAG $APP_DIR || exit 1
docker images $TAG

echo "--- Run it in a container"
docker run --rm $TAG

echo "--- Run it with different settings (environment variables)"
docker run --rm -e LOAN=750000 -e RATE=5 $TAG

echo "--- The dependency exists only inside the image"
docker run --rm $TAG python -c "import tabulate; print('tabulate', tabulate.__version__, 'is installed inside the container')"

# docker looks at the file content, not the date, so touch isn't enough.
# the timestamp makes the change different every run, otherwise the cache remembers it
echo "--- Rebuild after changing only app.py: the pip install layer is CACHED, only COPY app.py runs again"
cp $APP_DIR/app.py $APP_DIR/app.py.bak
echo "# small change to test the build cache: $(date +%s)" >> $APP_DIR/app.py
docker build --progress=plain -t $TAG $APP_DIR 2>&1 | grep -E "^#[0-9]+ (\[[0-9]/[0-9]\]|CACHED|DONE)"
mv $APP_DIR/app.py.bak $APP_DIR/app.py
docker build -q -t $TAG $APP_DIR > /dev/null
