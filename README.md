# Course Work - Piazza App

An application for discussions between registered users. Users can create posts, react and make comment on created posts. Users can retrieve posts by topics and find out the most-active live post.

## Technology Stack

| Technology | Description                             |
| ---------- | --------------------------------------- |
| Python     | Language                                |
| FastAPI    | REST API Framework                      |
| Pydantic   | Req, res data validation                |
| SQLAlchemy | ORM, database management                |
| SQLite     | Persistent data saving                  |
| PyJWT      | JWT Authentication                      |
| Argon2     | Hash password                           |
| pytest     | Automate test                           |
| Docker     | Containing build images                 |
| GKE        | Container orchestration on Google cloud |

## Prerequisites

|                |                                        |
| -------------- | -------------------------------------- |
| Local          | Python, pip                            |
| Container      | Docker                                 |
| Image Registry | Docker Hub                             |
| Cloud          | Google Cloud Project and Authorization |
| Kubernetes     | Google Cloud CLI, kubectl, GKE plugin  |

## Requirements

```text
fastapi==0.141.1
uvicorn==0.52.4
sqlalchemy==2.0.55
pwdlib[argon2]==0.3.1
PyJWT==2.15.1
email-validator==2.3.0
pytest==9.1.1
httpx==0.28.1
pytest-freezer==0.4.9
python-dotenv==1.2.4
```

## Install

```bash
python -m pip install -r requirements.txt
```

## Environment Variables

| Variable     | Description                                                |
| ------------ | ---------------------------------------------------------- |
| JWT_SECRET   | Secret key for JWT authentication. Min 32 length required. |
| DATABASE_URL | SQLite url. Default: <project_root>/piazza_app.db          |

### Environment Variable files

Include JWT_SECRET, DATABASE_URL

```bash
# Create a secret
python -c "import secrets; print(secrets.token_hex(32))"
```

```bash
# .env
JWT_SECRET=created_secret
DATABASE_URL=database_url
```

| File name    | Description                   | JWT_SECRET | DATABASE_URL                  |
| ------------ | ----------------------------- | ---------- | ----------------------------- |
| .env         | Used in local                 | Secret     | sqlite:///./piazza_app.db     |
| .env.docker  | For docker volume and GKE PVC | Secret     | sqlite:////data/piazza_app.db |
| .env.example | Example of the env file       | Secret     | Datebase_URL                  |

## Database Path

| Environment | Storage               | Database Path                | DATABASE_URL                  |
| ----------- | --------------------- | ---------------------------- | ----------------------------- |
| Local       | Local filesystem      | <project_root>/piazza_app.db | sqlite:///./piazza_app.db     |
| Docker      | Docker Named Volume   | /data/piazza_app.db          | sqlite:////data/piazza_app.db |
| GKE         | PersistentVolumeClaim | /data/piazza_app.db          | sqlite:////data/piazza_app.db |

## Run

```bash
uvicorn main:app --reload
```

## Endpoints

| Method | Path                          | Description                                               |
| ------ | ----------------------------- | --------------------------------------------------------- |
| GET    | `/`                           | Check the API is running                                  |
| GET    | `/health`                     | Check the health                                          |
| POST   | `/auth/register`              | Register a user                                           |
| POST   | `/auth/login`                 | Authenticate a user                                       |
| POST   | `/posts`                      | Create a post                                             |
| GET    | `/posts`                      | Retrieve posts                                            |
| GET    | `/posts/{post_id}`            | Retrieve a post                                           |
| PUT    | `/posts/{post_id}/reaction`   | Set user's reaction                                       |
| POST   | `/posts/{post_id}/comments`   | Add a comment on the post                                 |
| GET    | `/topics/{topic}/most-active` | Retrieve the most-active live post matches with the topic |

API documentation: `/docs`

## Authentication

User token is required for authentication except '/', '/health', '/auth'.
Token is exired in 30mins.

```http
Authorization: Bearer <access_token>
```

## API Testing

### Check the API

```http
GET /
```

#### Responses

| Status  | Data                           | Description       |
| ------- | ------------------------------ | ----------------- |
| **200** | `{"message":"app is running"}` | Server is running |

### Health Check

```http
GET /health
```

#### Responses

| Status  | Data              | Description      |
| ------- | ----------------- | ---------------- |
| **200** | `{"status":"ok"}` | Server is active |

### Register user

```http
POST /auth/register
DATA
{
  "username": "kyeongtae",
  "email": "kimtae2129@dooobob.com",
  "password": "qlalfqjsgh123!"
}
```

#### Responses

| Status  | Data                                                                  | Description                                            |
| ------- | --------------------------------------------------------------------- | ------------------------------------------------------ |
| **201** | `{"id": 1,"username": "kyeongtae","email": "kimtae2129@dooobob.com"}` | User is registered and return the registered user data |
| **409** | `{"detail":"Email already registered"}`                               | User with same email exists                            |
| **422** | `{"detail":[...]}`                                                    | Request body fails validation                          |

### Login

```http
POST /auth/login
DATA
{
  "email": "kimtae2129@dooobob.com",
  "password": "qlalfqjsgh123!"
}
```

#### Responses

| Status  | Data                                                           | Description                       |
| ------- | -------------------------------------------------------------- | --------------------------------- |
| **200** | `{"access_token": "user access token","token_type": "bearer"}` | Return an user access token       |
| **401** | `{"detail":"Invalid email or password"}`                       | Email or password validation fail |
| **422** | `{"detail":[...]}`                                             | Request body fails validation     |

### Create a post

```http
POST /posts
DATA
{
  "title": "dooobob first post",
  "body": "dooobob first post descriptions",
  "topics": [
    "Politics"
  ]
}
```

#### Responses

| Status  | Data                                                                                                                                                                                                                                                                 | Description                                |
| ------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------ |
| **201** | `{"id": 1,"title": "dooobob first post","body": "dooobob first post descriptions","topics": ["Politics"],"create_user_id": 1,"create_username": "kyeongtae","created_at": "2026-12-20T20:31:37.673346","expires_at": "2026-12-20T21:01:37.673346","status": "Live"}` | Create a post and return created post data |
| **401** | `{"detail":"Not authenticated"}` or `{"detail":"Invalid token"}`                                                                                                                                                                                                     | Authorization fail                         |
| **422** | `{"detail":[...]}`                                                                                                                                                                                                                                                   | Request body fails validation              |

### Retrieve all posts

```http
GET /posts?topic=Politics&status=Live
```

#### Responses

| Status  | Data                                                                                                                                                                                                                                                                                                                                                                                                                                     | Description                            |
| ------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------- |
| **200** | `[]`                                                                                                                                                                                                                                                                                                                                                                                                                                     | Request success. But there is no post. |
| **200** | `[{"id": 1,"title": "post number 01","body": "post number 01 descriptions","topics": ["Politics"],"create_user_id": 1,"create_username": "dooobob","created_at": "2026-12-13T02:29:48.078055","expires_at": "2026-12-13T02:59:48.078055","status": "Live","comments": [{"id": 1,"post_id": 1,"create_user_id": 1,"create_username": "dooobob","body": "A comment","created_at": "2026-12-13T15:44:05.350054"}],"like": 1,"dislike": 0}]` | Retrieve all posts                     |
| **401** | `{"detail":"Not authenticated"}` or `{"detail":"Invalid token"}`                                                                                                                                                                                                                                                                                                                                                                         | Authorization fail                     |

### Retrieve a post

```http
GET /posts/:post_id
```

#### Responses

| Status  | Data                                                                                                                                                                                                                                                                                                                                                                                                                                      | Description                          |
| ------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------ |
| **200** | `{"id": 1,"title": "post number 01","body": "post number 01 descriptions","topics": ["Politics"],"create_user_id": 1,"create_username": "dooobob","created_at": "2026-12-13T02:29:48.078055","expires_at": "2026-12-13T02:59:48.078055","status": "Expired","comments": [{"id": 1,"post_id": 1,"create_user_id": 1,"create_username": "dooobob","body": "A comment","created_at": "2026-12-13T15:44:05.350054"}],"like": 1,"dislike": 0}` | Return post data matches the post_id |
| **401** | `{"detail":"Not authenticated"}` or `{"detail":"Invalid token"}`                                                                                                                                                                                                                                                                                                                                                                          | Authorization fail                   |
| **404** | `{"detail":"Post not found"}`                                                                                                                                                                                                                                                                                                                                                                                                             | No post matches the requested ID     |

### React a post

```http
PUT /posts/:post_id/reaction
DATA
{
    "value": "like"
}
```

#### Responses

| Status  | Data                                                             | Description                                           |
| ------- | ---------------------------------------------------------------- | ----------------------------------------------------- |
| **200** | `{"post_id": 1,"like": 1,"dislike": 0}`                          | React request success and return reaction result data |
| **401** | `{"detail":"Not authenticated"}` or `{"detail":"Invalid token"}` | Authorization fail                                    |
| **403** | `{"detail":"Not authorized"}`                                    | Not available to react on user's own post             |
| **404** | `{"detail":"Post not found"}`                                    | No post matches the requested ID                      |
| **409** | `{"detail":"Post is expired"}`                                   | Not available to react on expired post                |
| **422** | `{"detail":[...]}`                                               | Request body fails validation                         |

### Comment a post

```http
POST /posts/:post_id/comments
DATA
{
    "body": "A comment"
}
```

#### Responses

| Status  | Data                                                                                                                                       | Description                                            |
| ------- | ------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------ |
| **201** | `{"id": 6,"post_id": 6,"create_user_id": 2,"create_username": "kyeongtae","body": "A comment","created_at": "2026-12-13T18:34:38.233281"}` | Comment request success and return comment result data |
| **401** | `{"detail":"Not authenticated"}` or `{"detail":"Invalid token"}`                                                                           | Authorization fail                                     |
| **404** | `{"detail":"Post not found"}`                                                                                                              | No post matches the requested ID                       |
| **409** | `{"detail":"Post is expired"}`                                                                                                             | Not available to comment on expired post               |
| **422** | `{"detail":[...]}`                                                                                                                         | Request body fails validation                          |

### Get a most-active post in a topic

```http
GET /topics/:topic/most-active
```

#### Responses

| Status  | Data                                                                                                                                                                                                                                                                                                                                                                                                                                       | Description                                                  |
| ------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------ |
| **200** | `[]`                                                                                                                                                                                                                                                                                                                                                                                                                                       | Request success. But there is no post matches the condition. |
| **200** | `{"id": 5,"title": "post number 02","body": "post number 02 descriptions","topics": ["Politics"],"create_user_id": 2,"create_username": "kyeongtae","created_at": "2026-12-13T17:28:06.010729","expires_at": "2026-12-13T17:58:06.010729","status": "Live","comments": [{"id": 5,"post_id": 5,"create_user_id": 2,"create_username": "kyeongtae","body": "A comment","created_at": "2026-12-13T17:31:34.178077"}],"like": 0,"dislike": 0}` | Return most-active post with the topic                       |
| **401** | `{"detail":"Not authenticated"}` or `{"detail":"Invalid token"}`                                                                                                                                                                                                                                                                                                                                                                           | Authorization fail                                           |
| **404** | `{"detail":"Topic not found"}`                                                                                                                                                                                                                                                                                                                                                                                                             | No topic matches the requested topic                         |

## Validation and Error Handling

| Field      | Validation                                             |
| ---------- | ------------------------------------------------------ |
| `username` | Required string with at least 3, maximum 50 characters |
| `email`    | Required string with email form                        |
| `password` | Required string with at least 6 characters             |
| `title`    | Not empty and blank                                    |
| `body`     | Not empty and blank                                    |
| `value`    | "like" or "dislike"                                    |
| `topic`    | "Politics" or "Health" or "Sport" or "Tech"            |

## Testing with TestClient

### Run all test files

Temporal database is used in each test functions. Pytest-freezer library is used for expiry test without time comsuming. All tests include TC01-TC20 and other requirements described in the instruction are implemented.

```bash
python -m pytest -q
```

## Docker Containerisation

Repository url: https://hub.docker.com/repository/docker/dooobob/piazza-app/general
Image name: piazza-app

```bash
# From Local
# docker mage build
docker build --platform linux/amd64 -t piazza-app:1 .
# set variables
DOCKERHUB_USERNAME=dooobob
PUBLISHED_IMAGE="${DOCKERHUB_USERNAME}/piazza-app:1"
# authenticate docker hub user
docker login --username "$DOCKERHUB_USERNAME"
# tag the docker image
docker tag piazza-app:1 "$PUBLISHED_IMAGE"
# inspect the docker image
docker image inspect "$PUBLISHED_IMAGE" --format '{{.Id}}'
# push the image to docker hub
docker push "$PUBLISHED_IMAGE"
```

```bash
# From Remote VM
# set variables
DOCKERHUB_USERNAME=dooobob
PUBLISHED_IMAGE="${DOCKERHUB_USERNAME}/piazza-app:1"
# pull docker image from docker hub
docker pull "$PUBLISHED_IMAGE"
# create data volume
docker volume create piazza-app-data
# create env file in remote vm machine
pico .env.docker
# run the container with env variables and a persistent volume
docker run -d --name piazza-app -p 80:8000 \
  --env-file .env.docker \
  --mount type=volume,source=piazza-app-data,target=/data \
  "$PUBLISHED_IMAGE"
# check running containers
docker ps
# check container logs
docker logs piazza-app
# check the volume mount
docker inspect piazza-app --format '{{json .Mounts}}'
```

### Data Persistency test

Create user data then sotp and remove the running container. After recreating a container, try to register a user with same data.

```bash
# stop and remove running container
docker stop piazza-app
docker rm piazza-app
# check the data volume still exists
docker volume ls
# recreate the container with mounting the same volume
docker run -d --name piazza-app -p 80:8000 \
  --env-file .env.docker \
  --mount type=volume,source=piazza-app-data,target=/data \
  "$PUBLISHED_IMAGE"
# check the new container is running
docker ps
```

## Kubernetes Deployment

### Configuration

| File                | Description                                                   |
| ------------------- | ------------------------------------------------------------- |
| k8s/deployment.yaml | Run application, Connect Replica, Recreate, Secret and Volume |
| k8s/service.yaml    | Set for External access via LoadBalancer                      |
| k8s/pvc.yaml        | Set Persistent Volume Claim for database                      |

### Deployment

```bash
# Google Cloud Authentication
gcloud auth login
gcloud config set project cc-2026-kyeongtae
# Set variables
PROJECT_ID=cc-2026-kyeongtae
ZONE=europe-west1-b
CLUSTER_NAME=piazza-app-gke-dooobob
# Access to the cluster
gcloud container clusters get-credentials "$CLUSTER_NAME" \
  --zone="$ZONE" \
  --project="$PROJECT_ID"
```

```bash
# Create sevret from env file
kubectl create secret generic piazza-app-secret \
  --from-env-file=.env.docker
# Apply configuration
kubectl apply -f k8s/
# Check deployment, pods, service, pvc status
kubectl rollout status deployment/piazza-app --timeout=10m
kubectl get nodes
kubectl get deployments
kubectl get pods
kubectl get pvc
kubectl get pv
kubectl get services
```

### Data Persistency Test

Register an user and login then create a post. The id of created post is 1.

```bash
# Get pods
kubectl get pods
# Delete the running pod
kubectl delete pod "pod name"
# Check auth recreation of a pod
kubectl get pods
# Try to retrieve the post data created before the deletion of the old pod
curl -i http://<EXTERNAL_IP>/posts/<POST_ID> \
  -H "Authorization: Bearer $ACCESS_TOKEN"
```

```bash
# Build a new docker image with different tag
docker build --platform linux/amd64 -t dooobob/piazza-app:2 .
# Push the new docker image
docker push dooobob/piazza-app:2
# Deploy the new image on k8s
kubectl set image deployment/piazza-app \
  piazza-app=dooobob/piazza-app:2
# Check the image update and resources status
kubectl get deployment piazza-app \
  -o jsonpath='{.spec.template.spec.containers[0].image}'
kubectl rollout status deployment/piazza-app --timeout=10m
kubectl get nodes
kubectl get deployments
kubectl get pods
kubectl get pvc
kubectl get pv
kubectl get services
# Try to retrieve the post created before the application updated
curl -i http://<EXTERNAL_IP>/posts/<POST_ID> \
  -H "Authorization: Bearer $ACCESS_TOKEN"
```

### Clean up Kubernetes Deployment

```bash
# Delete LoadBalancer
kubectl delete service piazza-app \
  --wait=true --timeout=10m
kubectl get services
# Delete Deployment
kubectl delete deployment piazza-app
kubectl get deployments
kubectl get pods
# Delete PVC
kubectl delete pvc piazza-app-pvc \
  --wait=true --timeout=10m
kubectl get pvc
kubectl get pv
# Delete Secret
kubectl delete secret piazza-app-secret
kubectl get secrets
# Delete Cluster
gcloud container clusters list
gcloud container clusters delete piazza-app-gke-dooobob \
  --zone=europe-west1-b \
  --project=cc-2026-kyeongtae
```
