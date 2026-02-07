#!/bin/bash
# Create read-only and service accounts for all databases

echo "Creating PostgreSQL service accounts..."

# PostgreSQL read-only user
docker exec bpo-postgres psql -U bpo_user -d bpo_enrichment -c "
  CREATE USER readonly_user WITH PASSWORD 'readonly_pass_2026';
  GRANT CONNECT ON DATABASE bpo_enrichment TO readonly_user;
  GRANT USAGE ON SCHEMA public TO readonly_user;
  GRANT SELECT ON ALL TABLES IN SCHEMA public TO readonly_user;
  ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO readonly_user;
" && echo "✅ readonly_user created"

# PostgreSQL read-write service account for external apps
docker exec bpo-postgres psql -U bpo_user -d bpo_enrichment -c "
  CREATE USER service_app WITH PASSWORD 'service_app_pass_2026';
  GRANT CONNECT ON DATABASE bpo_enrichment TO service_app;
  GRANT USAGE ON SCHEMA public TO service_app;
  GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO service_app;
  GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO service_app;
  ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO service_app;
  ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT USAGE, SELECT ON SEQUENCES TO service_app;
" && echo "✅ service_app created"

echo ""
echo "Service accounts created successfully!"
echo ""
echo "Credentials Summary:"
echo "===================="
echo "readonly_user:"
echo "  Password: readonly_pass_2026"
echo "  Access: Read-only on all tables"
echo "  Connection: postgresql://readonly_user:readonly_pass_2026@localhost:5432/bpo_enrichment"
echo ""
echo "service_app:"
echo "  Password: service_app_pass_2026"
echo "  Access: Read-write on all tables"
echo "  Connection: postgresql://service_app:service_app_pass_2026@localhost:5432/bpo_enrichment"
echo ""
echo "Test connection:"
echo "  psql -h localhost -p 5432 -U readonly_user -d bpo_enrichment"
