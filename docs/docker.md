# Docker setup
Copy .env.example to .env and set a strong URL-safe password. Run `docker compose up --build -d`. Check `curl http://localhost:8000/health`. Stop with `docker compose down` (preserves data). Use an SSH tunnel for remote access. Do not enter real student records.
