# Week 10 – Docker Assignments

Each assignment has a script that runs every command (`assignment_NN.sh`) and the real output from running it on my machine (`outputs/assignment_NN.txt`). The written answers are below.

Run any script from this folder, for example:

```bash
./assignment_01.sh
```

Each script removes the containers it creates when it finishes, so it can be run again.

---

## Assignment 01 – Install Docker and verify it

**Script:** [assignment_01.sh](assignment_01.sh) · **Output:** [outputs/assignment_01.txt](outputs/assignment_01.txt)

**My setup**

| | |
|---|---|
| Computer | MacBook Pro, Apple M4 Pro (arm64), 24 GB RAM |
| Operating system | macOS 27.2.1 |
| Docker | Docker Desktop 4.99.0, Docker Engine 29.9.3 (client and server) |
| Docker VM | Linux (aarch64), 14 CPUs, 7.7 GB memory |

**Commands used**

- `docker --version`: confirms the Docker CLI is installed.
- `docker version`: shows the client and the server (daemon) versions. The Server part only appears when the daemon is running.
- `docker info`: system-wide information, such as the number of containers and images, the storage driver, and the CPUs and memory available.
- `docker run --rm hello-world`: an end-to-end check. Docker pulls an image, creates a container, runs it, and prints "Hello from Docker!".

**An error I hit and how I fixed it**

The first time I ran `docker version`, the Server part failed:

```
failed to connect to the docker API at unix:///Users/nagham/.docker/run/docker.sock;
check if the path is correct and if the daemon is running:
dial unix /Users/nagham/.docker/run/docker.sock: connect: no such file or directory
```

**Cause:** the `docker` command (the client) was installed, but the daemon (the background service that actually runs containers) wasn't running. On a Mac, the daemon runs inside Docker Desktop's Linux virtual machine, so Docker Desktop has to be open.

**Fix:** I started Docker Desktop (`open -a Docker`), waited for it to finish starting, and ran the commands again. They all worked.

---

## Assignment 02 – Pull and inspect an image

**Script:** [assignment_02.sh](assignment_02.sh) · **Output:** [outputs/assignment_02.txt](outputs/assignment_02.txt) · **Full inspect JSON:** [outputs/nginx_inspect.json](outputs/nginx_inspect.json)

**Commands used**

```bash
docker search --limit 3 nginx          # find it: "nginx" is marked OFFICIAL [OK]
docker pull nginx:latest               # download the latest version
docker images                          # list images stored locally
docker image inspect nginx:latest      # full configuration as JSON
docker image inspect nginx:latest --format '{{json .Config.ExposedPorts}}'   # one field only
docker history nginx:latest            # how each layer was built
```

**Three useful pieces of information from `inspect`**

1. **Exposed port: `80/tcp`.** Nginx listens on port 80 inside the container. To reach it from my Mac, I need to map a host port to it, for example `-p 8080:80` (Assignment 04).
2. **Environment variables, for example `NGINX_VERSION=1.31.10`.** These show exactly which Nginx version is inside. `latest` is only a label that moves over time, but this value doesn't change for this image.
3. **Entrypoint and command:** `["/docker-entrypoint.sh"]` and `["nginx", "-g", "daemon off;"]`. This is what runs when a container starts. `daemon off;` keeps Nginx in the foreground, which a container needs: if the main process exits, the container stops.

**Other details:** the platform is `linux/arm64` (Docker picked the right build for my M4 chip automatically), and the image has **7 layers** (`RootFS.Layers`).

---

## Assignment 03 – Run your first container

**Script:** [assignment_03.sh](assignment_03.sh) · **Output:** [outputs/assignment_03.txt](outputs/assignment_03.txt)

**Commands used**

```bash
docker run -d --name my-first-nginx nginx:latest   # -d = run in the background, --name = a clear name
docker ps                                          # running containers
docker logs my-first-nginx                         # what Nginx printed while starting
docker inspect my-first-nginx --format '{{.State.Status}}'   # still running?
docker stop my-first-nginx
docker ps -a                                       # all containers: it shows as "Exited (0)"
docker start my-first-nginx                        # same container, running again
docker rm -f my-first-nginx                        # clean up
```

**What the output showed:** after `docker stop`, the container disappeared from `docker ps`, but `docker ps -a` still listed it as `Exited (0)`. Stopping doesn't delete a container. `docker start` brought back the **same** container (same ID, `749ffd2bb959`) instead of creating a new one.

**Image vs container**

- An **image** is a read-only template: the files, settings and startup command (like `nginx:latest`). It never changes while it runs.
- A **container** is a running (or stopped) instance created from an image. It adds a thin writable layer on top, and has its own state, name, ID and logs.
- **Analogy:** an image is like a class in Python, and a container is like an object created from it. One image can be used to start many containers, and deleting a container doesn't delete the image.

---

## Assignment 04 – Publish a container port

**Script:** [assignment_04.sh](assignment_04.sh) · **Output:** [outputs/assignment_04.txt](outputs/assignment_04.txt) · **Screenshots:** `screenshots/a04_port_8090.png`, `screenshots/a04_port_8091.png`

**Commands used**

```bash
docker run -d --name web-port-demo -p 8090:80 nginx:latest   # host 8090 -> container 80
docker port web-port-demo                                    # shows: 80/tcp -> 0.0.0.0:8090
curl http://localhost:8090                                   # <title>Welcome to nginx!</title>
docker stop web-port-demo && docker rm web-port-demo
docker run -d --name web-port-demo -p 8091:80 nginx:latest   # same container port, different host port
curl http://localhost:8091                                   # same welcome page
```

When run in a terminal, the script pauses at each port so the page can be opened in a browser at `http://localhost:8090` and `http://localhost:8091`.

**Host port vs container port**

- The **container port** (80) is where Nginx listens *inside* the container. It's fixed by the image (`ExposedPorts: 80/tcp` in Assignment 02).
- The **host port** (8090 or 8091) is the port on my Mac that I choose. `-p HOST:CONTAINER` tells Docker to forward traffic from `localhost:HOST` to the container's port.
- Without `-p`, the container is running but unreachable from the browser. `docker ps` shows only `80/tcp`, with no arrow.
- Because the host side is my choice, the same image can be served on any free port, and many Nginx containers can all use port 80 inside while each uses a different host port.

**An error I hit:** my first try used host port 8080 and failed with `Bind for 0.0.0.0:8080 failed: port is already allocated`. My house price API container was already using host port 8080, and **a host port can only be used by one container at a time**. Using 8090 and 8091 fixed it.

---

## Assignment 05 – Explore container lifecycle commands

**Script:** [assignment_05.sh](assignment_05.sh) · **Output:** [outputs/assignment_05.txt](outputs/assignment_05.txt)

**Commands used**

| Command | What it did | Status after |
|---|---|---|
| `docker create -i --name ubuntu-lifecycle ubuntu:24.04 bash` | Made the container but didn't start it | `Created` |
| `docker start -ai ubuntu-lifecycle` | Started it and attached to its bash shell; ran `whoami`, `hostname`, `pwd`, `ls /`, read `/etc/os-release`, wrote `/lab/note.txt`, then `exit` | `Exited (0)` |
| `docker restart ubuntu-lifecycle` | Started the same container again | `Up` |
| `docker exec ubuntu-lifecycle cat /lab/note.txt` | Ran an extra command inside the running container | `Up` |
| `docker logs ubuntu-lifecycle` | Showed everything the shell printed | `Up` |
| `docker stop ubuntu-lifecycle` | Stopped it | `Exited (137)` |
| `docker rm ubuntu-lifecycle` | Deleted it | (gone) |

**What I learned from the output**

- **`exit` stops the container.** bash was the container's main process, so when bash exited, the container stopped (`Exited (0)`, where 0 means a normal exit).
- **Data survives stop and restart, but not `rm`.** `/lab/note.txt` was still there after the restart, because the container's writable layer is kept until the container is removed.
- **`exec` vs the main process:** `exec` runs a *second* command next to the main process. It needs the container to be running.
- **Why `stop` gave exit code 137:** `docker stop` first sends SIGTERM. bash running as the container's main process (PID 1) ignores it, so after 10 seconds Docker sends SIGKILL. 137 = 128 + 9, and 9 is SIGKILL.

**To try it interactively by hand:**

```bash
docker run -it --name my-ubuntu ubuntu:24.04 bash
```

Here `-i` keeps input open and `-t` gives a real terminal. Type commands, then `exit`. Then try:

```bash
docker start -ai my-ubuntu
```

---

## Assignment 06 – Use environment variables

**Script:** [assignment_06.sh](assignment_06.sh) · **Output:** [outputs/assignment_06.txt](outputs/assignment_06.txt)

**Commands used**

```bash
docker run --name env-demo \
    -e APP_ENV=development -e GREETING="Hello from inside Docker" -e MAX_ITEMS=5 \
    python:3.12.9-slim python -c "import os; print(os.environ['APP_ENV'])  ..."

docker inspect env-demo --format '{{range .Config.Env}}{{println .}}{{end}}'

docker run --rm -e APP_ENV=production python:3.12.9-slim python -c "..."   # same image, new value
docker run --rm --env-file a06.env python:3.12.9-slim python -c "..."      # many values from a file
```

**Output**

```
APP_ENV   = development
GREETING  = Hello from inside Docker
MAX_ITEMS = 10 (read as text, turned into a number and doubled)
NOT_SET   = default value used
```

`docker inspect` showed my three variables stored in the container configuration (`Config.Env`), next to the ones that come from the image itself (`PATH`, `LANG`, `PYTHON_VERSION`, and others).

**Why environment variables are useful**

- **One image, many environments.** The same image behaves differently in development, testing and production by changing a value, with no rebuild. In the output, the same image printed `development`, then `production`, then `testing`.
- **Secrets stay out of the image.** Passwords and API keys are given when the container starts, not written into the Dockerfile or the code. That's how my Week 8 project passed its API keys.
- **Settings without code changes.** Ports, log levels and limits can be changed when the container starts.
- **Two notes from the output:** values always arrive as text, so `MAX_ITEMS` had to be turned into a number with `int()`. Using `os.environ.get(name, default)` gives a safe fallback when a variable isn't set.
- ⚠️ `docker inspect` shows the values in plain text, so anyone with access to Docker on the machine can read them. Real production secrets need a proper secrets manager.

---

## Assignment 07 – Work with Docker volumes

**Script:** [assignment_07.sh](assignment_07.sh) · **Output:** [outputs/assignment_07.txt](outputs/assignment_07.txt)

**Commands used**

```bash
docker volume create lab-data                    # create a named volume
docker volume ls                                 # list volumes
docker volume inspect lab-data                   # details: driver "local", Mountpoint inside Docker's VM

docker run --name volume-writer -v lab-data:/data ubuntu:24.04 \
    bash -c 'echo "Saved by container 1 ..." > /data/note.txt'
docker inspect volume-writer --format '{{range .Mounts}}...{{end}}'   # Type: volume, Mounted at: /data
docker rm volume-writer                          # container 1 deleted

docker run --name volume-reader -v lab-data:/data ubuntu:24.04 cat /data/note.txt
# -> "Saved by container 1 at Mon Dec  7 20:23:18 UTC 2026"   the file survived

docker rm volume-reader && docker volume rm lab-data   # clean up
```

**What the output showed:** container 2 (a different container, ID `f648127681a6`) read the exact file that container 1 wrote, even though container 1 had been deleted. A container started *without* the volume had no `/data` at all.

**Data persistence**

- Normally, files a container writes live in its own writable layer, which is **deleted with the container** (Assignment 05).
- A **volume** is storage that Docker manages separately from any container. Its lifecycle is independent: deleting a container doesn't delete the volume. It's only removed by `docker volume rm`.
- So a container can be replaced (for example, by a newer image version) without losing data. This is how databases run in Docker: the database container can be recreated, and the data stays in the volume.
- One volume can be shared by several containers, as container 1 and container 2 did here.

---

## Assignment 08 – Share files with bind mounts

**Script:** [assignment_08.sh](assignment_08.sh) · **Output:** [outputs/assignment_08.txt](outputs/assignment_08.txt)

**The mount command**

```bash
docker run -d --name bind-mount-demo -p 8092:80 \
    -v "$(pwd)/workspace/a08_site":/usr/share/nginx/html:ro \
    nginx:latest
```

- `-v HOST_PATH:CONTAINER_PATH` with a full path on the left makes a **bind mount**.
- `/usr/share/nginx/html` is the folder Nginx serves files from, so `message.txt` became available at `http://localhost:8092/message.txt`.
- `:ro` makes it **read-only** inside the container.

**What the output showed**

1. Before the change, both `docker exec ... cat` and `curl` returned `Version 1: written on the host`.
2. I edited the file **on my Mac**, with no restart and no copy.
3. Both immediately returned `Version 2: edited on the host at 22:23:21`.
4. Writing from inside the container failed with `Read-only file system`, because `:ro` protects the host folder.

**Bind mount vs named volume**

| | Bind mount | Named volume |
|---|---|---|
| Where the data lives | A folder **I choose** on my computer | Storage **Docker manages** (`/var/lib/docker/volumes/...` inside Docker's VM) |
| How it's referenced | By full path: `-v /Users/.../a08_site:/path` | By name: `-v lab-data:/path` |
| Who usually edits the files | Me, on the host, with my normal editor | The containers |
| Typical use | Development: edit code or config on the host and see it in the container right away | Data that must persist: databases, uploads, models |

**The main difference:** a bind mount links a specific host folder into the container, so changes on either side are visible right away. A named volume is created and managed by Docker, and isn't tied to a path on my computer, which makes it portable between machines.

---

## Assignment 09 – Build an image with a Dockerfile

**Script:** [assignment_09.sh](assignment_09.sh) · **Output:** [outputs/assignment_09.txt](outputs/assignment_09.txt) · **Files:** [workspace/a09_hello/](workspace/a09_hello/)

**Dockerfile** ([workspace/a09_hello/Dockerfile](workspace/a09_hello/Dockerfile))

```dockerfile
FROM python:3.12.9-slim
WORKDIR /app
COPY hello.py .
CMD ["python", "hello.py"]
```

**Commands used**

```bash
docker build -t hello-python:1.0 workspace/a09_hello   # build with a meaningful name:tag
docker images hello-python:1.0
docker run --rm hello-python:1.0                        # runs the default CMD
```

**Output**

```
Hello from my first Docker image!
Python version: 3.12.9
Running on: Linux aarch64
Working directory: /app
Files here: ['hello.py']
Time inside the container: 2026-12-08 04:53:26
```

The output confirms each instruction worked: Python 3.12.9 came from `FROM`, the folder is `/app` from `WORKDIR`, `hello.py` is there from `COPY`, and the script ran with no command given, from `CMD`.

**What each instruction does**

| Instruction | What it does |
|---|---|
| `FROM python:3.12.9-slim` | The **base image** to build on top of. Here it's an official image that already has Python installed. It must be the first instruction. |
| `WORKDIR /app` | Sets the **working directory** for the instructions that follow and for the running container. It creates the folder if it doesn't exist (like `mkdir -p` + `cd`). |
| `COPY hello.py .` | **Copies files from the build context** (the folder given to `docker build`) into the image. `.` means the current `WORKDIR`, which is `/app`. |
| `CMD ["python", "hello.py"]` | The **default command** a container runs when it starts. It's only a default: `docker run hello-python:1.0 python -c "..."` replaced it for one run (see the last line of the output). |

---

## Assignment 10 – Use Docker image tags

**Script:** [assignment_10.sh](assignment_10.sh) · **Output:** [outputs/assignment_10.txt](outputs/assignment_10.txt) · **Files:** [workspace/a10_pinned/](workspace/a10_pinned/)

**Commands used**

```bash
docker pull python:3.12.9-slim
docker pull python:3.12.9-alpine
docker images python
docker image inspect python:3.12.9-slim --format '{{.Size}} {{len .RootFS.Layers}} ...'

docker build -t python-tags-demo:1.0.0 workspace/a10_pinned   # FROM python:3.12.9-alpine
docker run --rm python-tags-demo:1.0.0
docker images python-tags-demo                                 # record the tag
docker tag python-tags-demo:1.0.0 python-tags-demo:latest      # a second tag, same image
```

**Comparing the two tags**

| | `python:3.12.9-slim` | `python:3.12.9-alpine` |
|---|---|---|
| Python version | 3.12.9 | 3.12.9 |
| Base OS | Debian GNU/Linux 12 (bookworm) | Alpine Linux v3.21 |
| Size on disk | 214 MB | 78.6 MB |
| Layers | 4 | 4 |
| Platform | linux/arm64 | linux/arm64 |
| Image ID | `48a11b7ba705…` | `28b8a72c4e07…` |

Same Python version, but a different operating system underneath, so the size and the system libraries differ. A tag names **one specific build**: the version *and* the variant.

**My image:** the Dockerfile uses `FROM python:3.12.9-alpine` (pinned, not `latest`). It was built as **`python-tags-demo:1.0.0`** and printed:

```
Image built from a pinned base: python:3.12.9-alpine
Python version: 3.12.9
Base OS: Alpine Linux v3.21
```

**A tag is just a label:** after `docker tag python-tags-demo:1.0.0 python-tags-demo:latest`, both tags showed the **same image ID** (`a3de0ef574c3…`). Removing the `latest` tag only removed the label, and the image stayed.

**How tags control versions**

- A specific tag like `3.12.9-slim` always means the same Python version on the same OS. Builds today and in six months start from the same base.
- My own image tags (`1.0.0`, then `1.0.1`, `1.1.0`, and so on) tell me exactly which version is running, and let me go back to an older one if a new version breaks.

**Why relying on `latest` is risky**

- `latest` is **not** "the newest version" in any guaranteed sense. It's just the default tag name, and it **moves** whenever the publisher pushes a new image.
- The same Dockerfile with `FROM python:latest` can therefore produce different images on different days or machines. For example, my laptop might cache Python 3.12 while a teammate pulls 3.14, and code or packages that worked yesterday can break.
- It's hard to debug, because `latest` doesn't say which version actually ran.
- That's why my project's Dockerfile uses `python:3.12.9-slim`: the same Python version the model was trained with.

---

## Assignment 11 – Dockerize a small Python application

**Script:** [assignment_11.sh](assignment_11.sh) · **Output:** [outputs/assignment_11.txt](outputs/assignment_11.txt) · **Files:** [workspace/a11_app/](workspace/a11_app/)

**The app:** a mortgage calculator. It uses the `tabulate` package to print a table of monthly payments for 10, 15, 20 and 30-year loans. The loan amount and interest rate can be changed with environment variables (`LOAN`, `RATE`).

**Files**

- [app.py](workspace/a11_app/app.py): the application
- [requirements.txt](workspace/a11_app/requirements.txt): `tabulate==0.10.0` (pinned)
- [Dockerfile](workspace/a11_app/Dockerfile):

```dockerfile
FROM python:3.12.9-slim

WORKDIR /app

# requirements first, so pip install stays cached when only app.py changes
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

CMD ["python", "app.py"]
```

**Commands used**

```bash
docker build -t mortgage-calculator:1.0 workspace/a11_app
docker run --rm mortgage-calculator:1.0
docker run --rm -e LOAN=750000 -e RATE=5 mortgage-calculator:1.0
```

**Output**

```
Mortgage on $500,000 at 6.5% per year

|   Years | Monthly payment   | Total paid   | Total interest   |
|---------|-------------------|--------------|------------------|
|      10 | $5,677.40         | $681,288     | $181,288         |
|      15 | $4,355.54         | $783,997     | $283,997         |
|      20 | $3,727.87         | $894,688     | $394,688         |
|      30 | $3,160.34         | $1,137,722   | $637,722         |
```

**Proof it works without installing Python packages on the host**

- On my Mac: `python3 -c "import tabulate"` → `ModuleNotFoundError: No module named 'tabulate'`, and `python3 app.py` fails the same way.
- In the container: the app runs, and `tabulate 0.10.0 is installed inside the container`.
- So the dependency exists **only inside the image**. Anyone with Docker can run the app without setting up Python or installing packages.

**Why `requirements.txt` is copied before `app.py`:** Docker caches each step. After changing only `app.py`, the rebuild showed `WORKDIR`, `COPY requirements.txt` and `RUN pip install` as **CACHED**, and only `COPY app.py` ran again. Packages are reinstalled only when `requirements.txt` changes.

**Something I learned while testing this:** `touch app.py` (changing only the file's date) did **not** trigger a rebuild. Docker compares file **content**, not timestamps. Also, after one rebuild with a small edit, making the exact same edit again was CACHED, because Docker remembered that version of the layer.

---

## Assignment 12 – Use .dockerignore effectively

**Script:** [assignment_12.sh](assignment_12.sh) · **Output:** [outputs/assignment_12.txt](outputs/assignment_12.txt) · **Files:** [workspace/a12_app/](workspace/a12_app/)

**Setup:** the script copies the Assignment 11 app and changes the Dockerfile to `COPY . .`, which copies the whole folder (a very common pattern, and where `.dockerignore` matters most). It then adds the files a real project folder usually contains:

| Item | Size | Why it shouldn't go into the image |
|---|---|---|
| `.venv/` (real virtual environment) | 12 MB | Built for macOS. The container installs its own packages. |
| `.git/` (real repository) | 6.8 MB | Code history, not needed to run the app |
| `__pycache__/` | 4 KB | Python cache, recreated automatically |
| `debug.log`, `notes.tmp` | 4 KB each | Temporary files |
| `.env` with `API_KEY=FAKE-secret…` | 4 KB | **A secret** (a fake one for this demo) |

**The [.dockerignore](workspace/a12_app/.dockerignore) file**

```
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
```

It covers virtual environments, Python cache, Git metadata, temporary files and logs, secrets (`.env`, `*.pem`, `*.key`), and the Docker files themselves, which aren't needed inside the image.

**Results**

| | Without `.dockerignore` | With `.dockerignore` |
|---|---|---|
| Build context sent to Docker | **1,840 files, 24 MB** | **2 files, 8 KB** |
| Files in `/app` inside the image | `.env .git .venv Dockerfile __pycache__ app.py debug.log notes.tmp requirements.txt` | `app.py requirements.txt` |
| Size of `/app` | 17 MB | 12 KB |
| `cat /app/.env` | `API_KEY=FAKE-secret-for-this-demo-12345` 😱 | `No such file or directory` ✅ |
| App still works | yes | yes |

**How I measured the build context:** BuildKit only re-sends files that changed since the last build, so the "transferring context" number in the build log depends on build history. Instead, the script exports exactly what Docker receives, using a tiny `FROM scratch` + `COPY . /` build with `--output type=local`, and counts the files.

**How `.dockerignore` reduces build time**

- Before every build, Docker sends the whole folder (the **build context**) to the Docker engine. Here that was 1,840 files without `.dockerignore`, versus 2 with it.
- Fewer files means less to send, less to copy into the image, and a smaller final image.
- It also helps caching: with `COPY . .`, any change in an ignored file (a new log line, a Git commit) would otherwise change the copied content and force that layer to rebuild.

**How it avoids copying sensitive files**

- Without `.dockerignore`, `COPY . .` copied the `.env` file, and **anyone who gets the image can read the secret** with one command. If the image is pushed to Docker Hub, the secret is public.
- Deleting the file in a later Dockerfile step doesn't help, because it stays in the earlier layer.
- Listing `.env`, `*.pem` and `*.key` in `.dockerignore` means these files are **never sent to Docker at all**. Secrets should be given at runtime instead (`-e` or `--env-file`, as in Assignment 06).

---

## Assignment 13 – Connect containers with a user-defined network

**Script:** [assignment_13.sh](assignment_13.sh) · **Output:** [outputs/assignment_13.txt](outputs/assignment_13.txt)

**Commands used**

```bash
docker network create --driver bridge lab-net
docker run -d --name web-server --network lab-net nginx:latest          # no -p: no host port
docker run --rm --network lab-net alpine:3.21 nslookup web-server       # client looks up the name
docker run --rm --network lab-net alpine:3.21 wget -qO- http://web-server
docker network inspect lab-net
```

**Successful response**

```
Name:    web-server
Address: 172.18.0.2                 <- the name resolved to the server's IP on lab-net

<title>Welcome to nginx!</title>    <- the client reached the server by name
```

**What else the output showed**

- `docker ps` listed the server's port as just `80/tcp`, with no `0.0.0.0:...->` mapping. From my Mac, `localhost:80` was **not reachable**, but the client container reached it fine. Container-to-container traffic doesn't need a published port.
- `docker network inspect` listed both containers on the network: `web-server: 172.18.0.2` and `web-client: 172.18.0.3`.
- **For comparison:** a client on the **default** bridge network got `wget: bad address 'web-server'`. The default network doesn't resolve container names.

**How user-defined networks work**

- **Container-to-container communication:** containers on the same user-defined network share a private virtual network with their own IP addresses, so they can talk on any port directly. Containers outside the network can't reach them, and the host can only reach ports that are published with `-p`.
- **Service-name resolution:** Docker runs a small DNS server for each user-defined network (the `Server: 127.0.0.11` in the `nslookup` output). It turns a container's **name** into its current IP address.
- **Why names matter:** container IPs can change every time a container is recreated, but the name stays the same. So an app is configured with `http://web-server` (or `redis`, or `db`) instead of an IP address. Docker Compose (Assignment 14) creates such a network automatically.

---

## Assignment 14 – Write a Docker Compose file

**Script:** [assignment_14.sh](assignment_14.sh) · **Output:** [outputs/assignment_14.txt](outputs/assignment_14.txt) · **Files:** [workspace/a14_compose/](workspace/a14_compose/)

**The app:** a small FastAPI web app ([app.py](workspace/a14_compose/app.py)) that counts visits. To show what Compose is good at, it uses **two containers**: the Python web app, and a Redis database that stores the counter.

**[compose.yaml](workspace/a14_compose/compose.yaml)**

```yaml
name: compose-demo

services:
  web:
    build: .
    image: compose-demo-web:1.0
    ports:
      - "8093:8000"
    environment:
      REDIS_HOST: redis
    depends_on:
      - redis
    restart: unless-stopped

  redis:
    image: redis:7.4-alpine
    volumes:
      # keeps the visit counter even if the redis container is recreated
      - redis-data:/data

volumes:
  redis-data:
```

**Commands used** (run from `workspace/a14_compose/`)

```bash
docker compose up -d --build     # build the web image, then create and start everything, detached
docker compose ps                # status of the services
curl http://localhost:8093/      # use the app
docker compose logs              # logs of all services together
docker compose stop              # stop (containers are kept)
docker compose start             # start again
docker compose down -v           # remove containers, network and volume
```

**What the output showed**

- One `up` command built the image and created a **network** (`compose-demo_default`), a **volume** (`compose-demo_redis-data`) and **two containers**, with Redis started first.
- `docker compose ps`: both services `Up`, and `web` mapped as `0.0.0.0:8093->8000/tcp`.
- Three requests returned `"visits": 1`, `2`, `3`, and `/health` returned `"redis_connected": true`. The web container found Redis just by the name `redis`.
- After `stop` and `start`, the next request returned `"visits": 4`. The counter survived, because Redis stores it in the volume.
- `docker compose logs` showed both services' logs together, each line labelled `web-1 |` or `redis-1 |`.

**How Compose simplifies multi-container environments**

- **One file describes the whole application:** images, build instructions, ports, environment variables, volumes, startup order. It's saved with the code, so anyone gets the same setup.
- **One command instead of many.** Without Compose, I'd need `docker network create`, `docker volume create`, `docker build`, two `docker run` commands with the right flags in the right order, and the same again in reverse to clean up. With Compose, that's `docker compose up -d` and `docker compose down`.
- **Networking is automatic.** Compose creates a user-defined network (as in Assignment 13), so services reach each other by **service name** (`redis`) without any extra setup.
- **Managed as one unit.** `ps`, `logs`, `stop`, `start` and `down` act on all services together.

---

## Assignment 15 – Set resource limits and inspect usage

**Script:** [assignment_15.sh](assignment_15.sh) · **Output:** [outputs/assignment_15.txt](outputs/assignment_15.txt)

**Choosing the values:** Docker Desktop on my Mac has 14 CPUs and 7.7 GB of memory, so a limit of **256 MB of memory** and **0.5 CPU** is small and safe, while still leaving room for the test workload (about 100 MB).

**Commands used**

```bash
docker run -d --name limited-worker --memory 256m --cpus 0.5 python:3.12.9-slim \
    python -c "...hold 100 MB and run a busy loop forever..."

docker inspect limited-worker --format '{{.HostConfig.Memory}} {{.HostConfig.NanoCpus}}'
docker stats --no-stream limited-worker
docker stop limited-worker
```

**Confirming the limits**

```
Memory limit: 268435456 bytes          <- 256 x 1024 x 1024 = 256 MB
NanoCpus: 500000000                    <- 0.5 x 1,000,000,000 = half of one CPU
```

**`docker stats` (three snapshots, 2 seconds apart)**

```
NAME             CPU %     MEM USAGE / LIMIT   MEM %
limited-worker   50.15%    105.7MiB / 256MiB   41.28%
limited-worker   49.68%    105.7MiB / 256MiB   41.28%
limited-worker   49.63%    105.6MiB / 256MiB   41.26%
```

- **CPU:** the busy loop would use 100% of a core if allowed. With `--cpus 0.5`, it stayed at about **50%**, so the limit was enforced.
- **Memory:** about 106 MB used out of the **256 MiB limit** shown in the `LIMIT` column.

**Extra: exceeding the memory limit.** A second container tried to allocate 400 MB with a 256 MB limit. Docker stopped it: `Exit code: 137, OOMKilled: true`. OOM means "out of memory", and 137 = 128 + 9 (SIGKILL, as in Assignment 05).

**Why resource limits matter when several containers share one host**

- **By default, a container has no limits.** It can use all the CPU and memory of the host.
- **One bad container can hurt all the others.** A memory leak or an endless loop in one container could slow down or crash every other container on the same machine, and even the machine itself. This is sometimes called the "noisy neighbour" problem.
- **Limits contain the damage:** the container that went over its memory limit was killed on its own (`OOMKilled: true`), and nothing else was affected.
- **Predictable capacity planning:** if each container has known limits, I can work out how many fit on one server, and each service gets the resources it needs, for example an ML model API that needs a guaranteed amount of memory.
