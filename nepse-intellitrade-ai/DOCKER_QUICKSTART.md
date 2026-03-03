# 🐳 NEPSE IntelliTrade AI - Docker Quick Start

## Prerequisites

- Docker Desktop installed
- Docker Compose installed (included with Docker Desktop)

## 🚀 One-Command Setup

```bash
# Navigate to project directory
cd d:/NEW_PRO/nepse-intellitrade-ai

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f
```

## 📦 What Gets Started

| Service        | Container Name   | Port | Description                             |
| -------------- | ---------------- | ---- | --------------------------------------- |
| **MySQL**      | nepse-mysql      | 3306 | Database with root password: `password` |
| **Redis**      | nepse-redis      | 6379 | Cache and live data                     |
| **ML Service** | nepse-ml-service | 8001 | Python FastAPI ML models                |
| **Backend**    | nepse-backend    | 3000 | NestJS API Gateway                      |
| **Frontend**   | nepse-frontend   | 3001 | Next.js Web App                         |

## 🔑 Access URLs

- **Frontend**: http://localhost:3001
- **Backend API**: http://localhost:3000/api
- **ML Service API**: http://localhost:8001/docs (Swagger UI)
- **MySQL**: localhost:3306 (user: root, password: password)
- **Redis**: localhost:6379

## 🧪 Testing the System

### 1. Check All Services Running

```bash
docker-compose ps
```

All services should show "Up" status.

### 2. Test ML Service

```bash
curl http://localhost:8001/health
```

### 3. Test Backend

```bash
curl http://localhost:3000/api/
```

### 4. Register a User

```bash
curl -X POST http://localhost:3000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123"}'
```

### 5. Get Stock Analysis

```bash
curl http://localhost:3000/api/signals/analyze/NABIL
```

## 🗄️ Database Access

### Using Docker

```bash
docker exec -it nepse-mysql mysql -uroot -ppassword nepse_intellitrade
```

### Check Tables

```sql
SHOW TABLES;
DESCRIBE market_data;
SELECT COUNT(*) FROM trading_signals;
```

## 🔄 Common Commands

### Stop All Services

```bash
docker-compose down
```

### Stop and Remove Volumes (⚠️ Deletes all data)

```bash
docker-compose down -v
```

### Restart a Single Service

```bash
docker-compose restart backend
```

### View Logs for Specific Service

```bash
docker-compose logs -f ml-service
docker-compose logs -f backend
docker-compose logs -f frontend
```

### Rebuild After Code Changes

```bash
# Rebuild specific service
docker-compose up -d --build backend

# Rebuild all services
docker-compose up -d --build
```

### Execute Commands in Container

```bash
# Backend
docker exec -it nepse-backend npm run test

# ML Service
docker exec -it nepse-ml-service python -c "from models.trend_classifier import TrendClassifier; print('OK')"
```

## 🐛 Troubleshooting

### Services Won't Start

```bash
# Check logs
docker-compose logs

# Check specific service
docker-compose logs mysql
```

### Database Connection Errors

```bash
# Wait for MySQL to be healthy
docker-compose ps

# If mysql is not healthy, restart it
docker-compose restart mysql
```

### Port Already in Use

```bash
# Find what's using the port
netstat -ano | findstr :3306
netstat -ano | findstr :3000

# Stop the process or change port in docker-compose.yml
```

### Reset Everything

```bash
# Stop and remove everything
docker-compose down -v

# Remove all containers
docker-compose rm -f

# Start fresh
docker-compose up -d
```

## 📊 Health Checks

The system includes automatic health checks:

- **MySQL**: Checks ping every 10s
- **Redis**: Checks ping every 10s
- **Services wait** for dependencies to be healthy before starting

## 🔐 Default Credentials

- **MySQL Root Password**: `password`
- **Database Name**: `nepse_intellitrade`
- **JWT Secret**: Change in production!

## 🎯 Production Deployment

For production:

1. Change all passwords in `.env` files
2. Set `NODE_ENV=production`
3. Use proper secrets management
4. Set up SSL/TLS certificates
5. Configure proper CORS origins
6. Set up monitoring and logging

## 💾 Data Persistence

MySQL data is persisted in a named volume `mysql_data`. Even if you stop containers, your data remains. To remove data, use `docker-compose down -v`.

## 🚦 Next Steps

1. Access frontend at http://localhost:3001
2. Register an account
3. Try analyzing a stock
4. Check the ML service Swagger docs at http://localhost:8001/docs

---

**That's it! Your entire NEPSE IntelliTrade AI system is running locally in Docker! 🎉**
