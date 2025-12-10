# 🐳 Docker Setup for Medical Appointment System

Professional Docker containerization for the Medical Appointment System with support for both development and production environments.

## 📋 Table of Contents

- [Quick Start](#quick-start)
- [Architecture](#architecture)
- [Development](#development)
- [Production](#production)
- [Environment Variables](#environment-variables)
- [Troubleshooting](#troubleshooting)

## 🚀 Quick Start

### Prerequisites

- Docker (version 20.10 or higher)
- Docker Compose (version 2.0 or higher)

### Production Deployment

```bash
# Clone the repository
cd SDA

# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Access the application
# Frontend: http://localhost
# Backend API: http://localhost:5000
```

### Development Mode

```bash
# Start in development mode with hot-reload
docker-compose -f docker-compose.dev.yml up

# Frontend will be available at: http://localhost:5173
# Backend API: http://localhost:5000
```

## 🏗️ Architecture

The application consists of two main services:

### Backend (Flask API)
- **Image**: Python 3.11 slim
- **Port**: 5000
- **Features**:
  - Multi-stage build for optimized image size
  - Non-root user for security
  - Health checks
  - SQLite database with persistent volume

### Frontend (React SPA)
- **Image**: Node 20 (build) + Nginx Alpine (production)
- **Port**: 80 (production) / 5173 (development)
- **Features**:
  - Multi-stage build
  - Nginx with optimized configuration
  - SPA routing support
  - Gzip compression
  - API proxy to backend

## 💻 Development

### Starting Development Environment

```bash
# Start all services with hot-reload
docker-compose -f docker-compose.dev.yml up

# Start specific service
docker-compose -f docker-compose.dev.yml up backend
docker-compose -f docker-compose.dev.yml up frontend

# Rebuild after dependency changes
docker-compose -f docker-compose.dev.yml up --build
```

### Accessing Services

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:5000/api
- **Health Check**: http://localhost:5000/api/health

### Running Commands Inside Containers

```bash
# Backend shell
docker-compose exec backend sh

# Frontend shell
docker-compose exec frontend sh

# Run backend tests
docker-compose exec backend python -m pytest

# Install new backend dependency
docker-compose exec backend pip install <package-name>
docker-compose exec backend pip freeze > requirements.txt
```

## 🚀 Production

### Building for Production

```bash
# Build images
docker-compose build

# Start services in detached mode
docker-compose up -d

# View running containers
docker-compose ps

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Production Best Practices

1. **Environment Variables**: Copy `.env.example` to `.env` and update values
   ```bash
   cp .env.example .env
   # Edit .env with your production values
   ```

2. **Database Backup**: The database is stored in `./data` directory
   ```bash
   # Backup database
   docker-compose exec backend cp /app/data/medical_system.db /app/data/backup.db
   ```

3. **SSL/TLS**: Use a reverse proxy (nginx, Traefik, Caddy) for HTTPS
   ```bash
   # Example with nginx reverse proxy
   # Add SSL certificates and proxy to port 80
   ```

4. **Monitoring**: Check service health
   ```bash
   # Check health status
   docker-compose ps
   
   # View resource usage
   docker stats
   ```

## 🔧 Environment Variables

Create a `.env` file from the template:

```bash
cp .env.example .env
```

### Available Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `FLASK_ENV` | Flask environment (development/production) | `production` |
| `FLASK_DEBUG` | Enable Flask debug mode | `0` |
| `DATABASE_PATH` | Path to SQLite database | `/app/data/medical_system.db` |
| `BACKEND_PORT` | Backend service port | `5000` |
| `FRONTEND_PORT` | Frontend service port | `80` |
| `VITE_API_URL` | Frontend API base URL | `http://localhost:5000/api` |

## 🐛 Troubleshooting

### Container Won't Start

```bash
# Check logs
docker-compose logs backend
docker-compose logs frontend

# Rebuild from scratch
docker-compose down
docker-compose build --no-cache
docker-compose up
```

### Database Issues

```bash
# Reset database
docker-compose down
rm -rf ./data
docker-compose up

# Access database
docker-compose exec backend sqlite3 /app/data/medical_system.db
```

### Port Conflicts

```bash
# Change ports in docker-compose.yml
# Backend: "5001:5000" instead of "5000:5000"
# Frontend: "8080:80" instead of "80:80"
```

### Network Issues

```bash
# Recreate network
docker-compose down
docker network prune
docker-compose up
```

### Frontend Can't Connect to Backend

1. Check if backend is running: `docker-compose ps`
2. Verify backend health: `curl http://localhost:5000/api/health`
3. Check nginx configuration in `frontflow-studio-main/nginx.conf`
4. Verify API proxy settings

### Permission Issues

```bash
# Fix data directory permissions
sudo chown -R 1000:1000 ./data
```

## 📦 Docker Commands Reference

```bash
# Build images
docker-compose build

# Start services
docker-compose up -d

# Stop services
docker-compose down

# View logs
docker-compose logs -f [service_name]

# Restart service
docker-compose restart [service_name]

# Remove all containers and volumes
docker-compose down -v

# Execute command in container
docker-compose exec [service_name] [command]

# Scale services (if needed)
docker-compose up -d --scale backend=3
```

## 🔒 Security Notes

1. **Change default secrets** in production (`.env` file)
2. **Use HTTPS** with a reverse proxy
3. **Regular updates**: Keep Docker images updated
4. **Database backups**: Implement regular backup strategy
5. **Network isolation**: Services communicate through Docker network
6. **Non-root users**: Containers run as non-root users

## 📊 Monitoring & Logs

```bash
# Real-time logs
docker-compose logs -f

# Specific service logs
docker-compose logs -f backend

# Last 100 lines
docker-compose logs --tail=100

# Container stats
docker stats

# Health check status
docker inspect --format='{{.State.Health.Status}}' medical-backend
docker inspect --format='{{.State.Health.Status}}' medical-frontend
```

## 🔄 Updates & Maintenance

```bash
# Pull latest code
git pull

# Rebuild and restart
docker-compose down
docker-compose build
docker-compose up -d

# Clean up old images
docker image prune -a
```

## 📝 Additional Resources

- [Docker Documentation](https://docs.docker.com/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [Flask Docker Best Practices](https://flask.palletsprojects.com/en/latest/deploying/)
- [Nginx Docker Documentation](https://hub.docker.com/_/nginx)

## 🆘 Support

If you encounter issues:

1. Check the logs: `docker-compose logs -f`
2. Verify all services are running: `docker-compose ps`
3. Check health status: `docker inspect [container_name]`
4. Review environment variables in `.env`
5. Ensure ports are not in use by other applications

---

**Happy Dockerizing! 🐳**
