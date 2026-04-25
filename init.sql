-- создаем пользователя, если его нет
DO
$do$
BEGIN
   IF NOT EXISTS (
      SELECT FROM pg_catalog.pg_roles
      WHERE rolname = 'manicure_user'
   ) THEN
      CREATE ROLE manicure_user WITH LOGIN PASSWORD 'postgres';
   END IF;
END
$do$;

-- создаем базу, если ее нет
DO
$do$
BEGIN
   IF NOT EXISTS (
      SELECT FROM pg_database
      WHERE datname = 'manicure_bot'
   ) THEN
      CREATE DATABASE manicure_bot OWNER manicure_user;
   END IF;
END
$do$;

-- выдаем все привилегии пользователю
GRANT ALL PRIVILEGES ON DATABASE manicure_bot TO manicure_user;
