# Development Log

## 1st. 27.11 21:30

- Created the project structure.
- Distributed structures into models, routers, schemas, services, tests.
- Created expected endpoints in each routers.
- Created a Github repository for the course work and initialized with the project.
- Created README.md with dependencies, expcted endpoints.

### AI Assistance

- Summarized the instruction of course work in Korean.
- Made schedule for conducting the course work milestones.
- Check weather what I understood about the course work is correct.
- Understanding permitted AI declaration.
- Check the definitions of terms I don't understand in the document.

## 2nd. 13.12 18:40

- Implemented all required endpoints
- Removed unimplemented services, schemas, models files
- Created expected endpoints in each routers.
- Created a Github repository for the course work and initialized with the project.
- Created README.md with dependencies, expcted endpoints.

### AI Assistance

- Transporting ideas and expressions from Node.js, Express Framework to Python, FastAPI.
- Analyse errors.

## 3rd. 16.12 19:00

- Implemented all automate test code.
- Add pytest-freezer in requirements for automate testing.
- Include reactions, comments in retrieving posts response.
- Debug db queries.

### AI Assistance

- Summarise test requirements from instruction.

## 4th. 18.12 22:30

- Add python-dotenv library and set environment files.
- Correct codes for adjusting database url and jwt secret key.
- Add Dockerfile and .dockerignore.
- Build the piazza-app as a Docker image.
- Push the image onto Docker hub.
- Pull the image into GCE VM, create a data volume for persistent datas and set environment file.
- Run the docker container and test the data persistency.

### AI Assistance

- Figure out the solution for building a Docker image in different architecture between arm64 and amd64.

## 5th. 20.12 20:50

- Include k8s config files.(deployment.yaml, service.yaml, pvc.yaml)
- Deploy docker image build into a GKE cluster.
- Test deployment result and data persistency.
- Update README.md

### AI Assistance

- Verifying gcloud, kubectl commands.
- Learning Kubernetes securityContext settings for non-root container execution and SQLite volume permissions.
- Inspect README.md by requirment.
