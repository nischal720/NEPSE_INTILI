# Port Configuration Summary

## Service Ports (No port 3000 used)

| Service                         | Port                         | URL                                            |
| ------------------------------- | ---------------------------- | ---------------------------------------------- |
| **MySQL**                       | 3306                         | localhost:3306                                 |
| **Redis**                       | 6379                         | localhost:6379                                 |
| **ML Service** (Python/FastAPI) | 8001                         | http://localhost:8001                          |
| **Backend** (NestJS API)        | 5000                         | http://localhost:5000/api                      |
| **Frontend** (Next.js)          | 4000 (local) / 4001 (Docker) | http://localhost:4000 or http://localhost:4001 |

## Updated Configuration Files

- `backend/.env` → PORT=5000
- `frontend/.env.local` → API at port 5000
- `docker-compose.yml` → Backend at 5000, Frontend at 4001
- `frontend/package.json` → Dev server on port 4000

## Testing URLs

```bash
# Backend API
curl http://localhost:5000/api

# ML Service Swagger
http://localhost:8001/docs

# Frontend (local dev)
http://localhost:4000

# Frontend (Docker)
http://localhost:4001
```

Port 3000 is now completely avoided in the entire project.
