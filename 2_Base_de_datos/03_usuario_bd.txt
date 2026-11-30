-- Usuario de la aplicación con privilegios mínimos (sin DROP/ALTER)
CREATE USER IF NOT EXISTS 'sigah_app'@'localhost' IDENTIFIED BY 'Sigah_App_2026!';
CREATE USER IF NOT EXISTS 'sigah_app'@'127.0.0.1' IDENTIFIED BY 'Sigah_App_2026!';
GRANT SELECT, INSERT, UPDATE, DELETE ON sigah.* TO 'sigah_app'@'localhost';
GRANT SELECT, INSERT, UPDATE, DELETE ON sigah.* TO 'sigah_app'@'127.0.0.1';
FLUSH PRIVILEGES;
