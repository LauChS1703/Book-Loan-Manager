# 01 — Docker build and full test suite inside the container

- **Date:** 2026-12-12
- **Performed by:** Person 4 (Yousef)
- **Branch / code:** `feature/docker-verification`, created from `develop` after the merge of `feature/core-app` (v1.0)
- **Environment:** Windows, PowerShell, Docker Desktop (`docker:desktop-linux`), image `book-loan-manager` built from the repository `Dockerfile` (`python:3.12-slim`)

## Result

| Check | Result |
|---|---|
| `docker build -t book-loan-manager .` | PASS (5/5 build steps, 7.2 s) |
| `docker run --rm book-loan-manager python -m unittest discover -s tests` (exact README command) | PASS — 27 tests, OK |

## 1. Build

```text
PS C:\Users\YKassem\Book-Loan-Manager> docker build -t book-loan-manager .
[+] Building 7.2s (11/11) FINISHED                        docker:desktop-linux
 => [internal] load build definition from Dockerfile                      0.0s
 => => transferring dockerfile: 290B                                      0.0s
 => [internal] load metadata for docker.io/library/python:3.12-slim       3.6s
 => [auth] library/python:pull token for registry-1.docker.io             0.0s
 => [internal] load .dockerignore                                         0.0s
 => => transferring context: 2B                                           0.0s
 => [1/5] FROM docker.io/library/python:3.12-slim@sha256:5b5fe805d367f8f  2.9s
 => => resolve docker.io/library/python:3.12-slim@sha256:5b5fe805d367f8f  0.0s
 => => sha256:286d8c291daa64125703b22c3d009462bcae0b630eaa16 248B / 248B  0.2s
 => => sha256:e3e428093f5e80791498526d73a46eabf0e69575 12.12MB / 12.12MB  1.1s
 => => sha256:30cf67d7101c07c55eef20970bc403fbde5f8600c2 1.29MB / 1.29MB  1.6s
 => => sha256:40748add9f4f6f944f334cbfc286590d6e93f60f 29.84MB / 29.84MB  1.9s
 => => extracting sha256:40748add9f4f6f944f334cbfc286590d6e93f60fb06f6ee  0.5s
 => => extracting sha256:30cf67d7101c07c55eef20970bc403fbde5f8600c2c4c38  0.0s
 => => extracting sha256:e3e428093f5e80791498526d73a46eabf0e69575dc10897  0.3s
 => => extracting sha256:286d8c291daa64125703b22c3d009462bcae0b630eaa16a  0.0s
 => [internal] load build context                                         0.1s
 => => transferring context: 62.37kB                                      0.1s
 => [2/5] WORKDIR /app                                                    0.1s
 => [3/5] COPY src/ ./src/                                                0.0s
 => [4/5] COPY tests/ ./tests/                                            0.0s
 => [5/5] RUN mkdir -p /app/data /app/reports                             0.2s
 => exporting to image                                                    0.2s
 => => exporting layers                                                   0.1s
 => => exporting manifest sha256:fe60bf01ba621810f4d74ffd12711e3bf208f55  0.0s
 => => exporting config sha256:2ddc11af7496115639aae84ab71e65a9e825463af  0.0s
 => => exporting attestation manifest sha256:9e00443159a65890a9e32408ddc  0.0s
 => => exporting manifest list sha256:26b75506a02fb0f982bf707f0912aa6eb9  0.0s
 => => naming to docker.io/library/book-loan-manager:latest               0.0s
 => => unpacking to docker.io/library/book-loan-manager:latest            0.0s

View build details: docker-desktop://dashboard/build/desktop-linux/desktop-linux/qu2giswv77eawk2p6dvy0yjvx
```

## 2. Tests inside Docker (exact command from README §9)

```text
PS C:\Users\YKassem\Book-Loan-Manager> docker run --rm book-loan-manager python -m unittest discover -s tests
...........................
----------------------------------------------------------------------
Ran 27 tests in 0.143s

OK
```

## Note

The first attempt was pasted with a line break, so PowerShell ran `python -m unittest` (27 tests, OK) and then tried `discover -s tests` as a separate PowerShell command, which failed with `CommandNotFoundException`. This was a copy/paste error by the tester, not a problem of the application. The command was repeated on one line (output above).
