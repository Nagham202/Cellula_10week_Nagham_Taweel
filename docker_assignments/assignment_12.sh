#!/bin/bash
# Assignment 12 - Use .dockerignore effectively

cd "$(dirname "$0")"

SOURCE=workspace/a11_app
APP_DIR=workspace/a12_app
TAG=mortgage-calculator

rm -rf $APP_DIR
mkdir -p $APP_DIR
cp $SOURCE/app.py $SOURCE/requirements.txt $APP_DIR/

# COPY . . sends in the whole folder, which is exactly where .dockerignore matters
cat > $APP_DIR/Dockerfile << 'DOCKERFILE'
FROM python:3.12.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["python", "app.py"]
DOCKERFILE

echo "--- Add the files a real project folder usually has"
cd $APP_DIR
python3 -m venv .venv
python3 -m py_compile app.py
git init -q && git add . && git -c user.name=demo -c user.email=demo@example.com commit -qm "first commit"
echo "debug output" > debug.log
echo "scratch notes" > notes.tmp
# not a real key, just something to look for later
echo "API_KEY=FAKE-secret-for-this-demo-12345" > .env
cd - > /dev/null
echo "Size of each item in the folder:"
du -sh $APP_DIR/.venv $APP_DIR/.git $APP_DIR/__pycache__ $APP_DIR/.env $APP_DIR/*.log $APP_DIR/*.tmp $APP_DIR/app.py

list_image_files() {
    docker run --rm $1 sh -c 'cd /app && ls -A && echo "Total size of /app: $(du -sh . | cut -f1)"'
}

# the "transferring context" number in the build log only counts files that changed
# since the last build, so I export what Docker receives and count it myself
show_build_context() {
    local out
    out=$(mktemp -d)
    printf 'FROM scratch\nCOPY . /\n' | docker build -q -f - --output type=local,dest="$out" $APP_DIR > /dev/null
    echo "Build context sent to Docker: $(find "$out" -type f | wc -l | tr -d ' ') files, $(du -sh "$out" | cut -f1)"
    rm -rf "$out"
}

build_image() {
    docker build -q -t $1 $APP_DIR > /dev/null && echo "Built $1"
}

echo
echo "=== BUILD 1: without .dockerignore ==="
show_build_context
build_image $TAG:no-ignore
echo "--- Files inside the image"
list_image_files $TAG:no-ignore
echo "--- The secret got into the image:"
docker run --rm $TAG:no-ignore cat /app/.env

echo "--- Add .dockerignore"
cat > $APP_DIR/.dockerignore << 'IGNORE'
.venv/
venv/
env/
__pycache__/
*.pyc
.git/
.gitignore
*.tmp
*.log
.env
*.pem
*.key
Dockerfile
.dockerignore
IGNORE
cat $APP_DIR/.dockerignore

echo
echo "=== BUILD 2: with .dockerignore ==="
show_build_context
build_image $TAG:with-ignore
echo "--- Files inside the image"
list_image_files $TAG:with-ignore
echo "--- The secret is NOT in the image:"
docker run --rm $TAG:with-ignore cat /app/.env 2>&1 || true

echo "--- The app still works"
docker run --rm $TAG:with-ignore

echo "--- Image sizes"
docker images $TAG --format 'table {{.Repository}}:{{.Tag}}\t{{.Size}}'

echo "--- Clean up the demo images"
docker rmi $TAG:no-ignore $TAG:with-ignore > /dev/null && echo "Removed"

# don't leave the venv, git repo and fake secret behind in the submission
rm -rf $APP_DIR/.venv $APP_DIR/.git $APP_DIR/__pycache__ $APP_DIR/.env $APP_DIR/*.log $APP_DIR/*.tmp
echo "--- Folder after cleaning up the demo files"
ls -A $APP_DIR
