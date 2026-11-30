# School Management Backend

This repository contains four independent Flask microservices backed by a shared PostgreSQL `students` table.

| Service | Directory | Port | Route |
| --- | --- | ---: | --- |
| Get All Students | `GetAllStudentsSvc` | 5002 | `GET /students` |
| Get One Student | `GetOneStudentSvc` | 5001 | `GET /students/<id>` |
| Create Student | `CreateStudentSvc` | 5003 | `POST /students` |
| Delete Student | `DeleteStudentSvc` | 5004 | `DELETE /students/<id>` |

Every service exposes:

- `GET /health` - service health and detected client address information
- `GET /metrics` - Prometheus request metrics

## Architecture

```text
GetAllStudentsSvc   -> GET /students
GetOneStudentSvc    -> GET /students/{id}
CreateStudentSvc    -> POST /students
DeleteStudentSvc    -> DELETE /students/{id}
                         |
                         v
                    PostgreSQL
                    students table
```

Each service has its own container image and CI/CD workflow, but they share the same PostgreSQL database. Database schema initialization runs when a service starts.

## Database configuration

Set `DATABASE_URL` to connect directly:

```bash
export DATABASE_URL='postgresql://postgres:password@localhost:5432/students'
```

Alternatively, configure PostgreSQL with these environment variables:

- `PGHOST` (default: `database`)
- `PGPORT` (default: `5432`)
- `PGDATABASE` (default: `PGUSER`)
- `PGUSER` (default: `postgres`)
- `PGPASSWORD`

Each service requires PostgreSQL and does not provide an in-memory database fallback.

## Run a service with Docker

Build and run the Create Student service:

```bash
docker build -t create-student-service ./CreateStudentSvc
docker run --rm \
  --name create-student \
  -p 5003:5003 \
  -e PGHOST=database \
  -e PGPORT=5432 \
  -e PGDATABASE=students \
  -e PGUSER=postgres \
  -e PGPASSWORD=password \
  create-student-service
```

The `database` hostname is resolved by Docker networks. Replace it with a reachable PostgreSQL host when running outside a Compose network.

The image for each service uses the same pattern:

```bash
docker build -t get-all-students-service ./GetAllStudentsSvc
docker build -t get-one-student-service ./GetOneStudentSvc
docker build -t delete-student-service ./DeleteStudentSvc
```

You can also run a service directly:

```bash
cd CreateStudentSvc
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -c constraints.txt
python app.py
```

Each compatibility entry point uses its configured `PORT`, or defaults to the port shown in the service table.

## API examples

Create a student:

```bash
curl -i http://localhost:5003/students \
  -H 'Content-Type: application/json' \
  -d '{"name":"Amina Yusuf","email":"amina@example.com","grade":8}'
```

List students:

```bash
curl http://localhost:5002/students
```

Get one student:

```bash
curl http://localhost:5001/students/1
```

Delete a student:

```bash
curl -i -X DELETE http://localhost:5004/students/1
```

Student payload validation requires:

- `name`: non-empty string
- `email`: non-empty string
- `grade`: integer

A duplicate email returns `400`. An unknown student ID returns `404` on get and delete operations.

## Run tests

Tests require a PostgreSQL database. `TEST_DATABASE_URL` should point to a database where each test can create and remove isolated schemas.

```bash
export TEST_DATABASE_URL='postgresql://student_test:student_test@localhost:5432/student_test'

for service in CreateStudentSvc GetAllStudentsSvc GetOneStudentSvc DeleteStudentSvc; do
  (cd "$service" && python -m pytest -q)
done
```

## CI/CD

Each service has a separate GitHub Actions workflow under `.github/workflows/`:

- `create-student.yml`
- `get-all-students.yml`
- `get-one-student.yml`
- `delete-student.yml`

The workflows run pytest with PostgreSQL, perform SonarCloud analysis, build the service Docker image, and push the latest image to Docker Hub for pushes to `main` or `master`.
