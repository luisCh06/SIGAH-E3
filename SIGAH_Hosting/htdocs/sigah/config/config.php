<?php
// SIGAH - Archivo de configuración (Capa de datos / entorno)
// ===== EN UN HOSTING: cambie SOLO estos 4 valores por los que le da el panel del hosting =====
// (en XAMPP déjelos como están: sigah / sigah_app / Sigah_App_2026!)
return [
  'db_host' => getenv('SIGAH_DB_HOST') ?: '127.0.0.1',
  'db_port' => getenv('SIGAH_DB_PORT') ?: '3306',
  'db_name' => getenv('SIGAH_DB_NAME') ?: 'sigah',
  'db_user' => getenv('SIGAH_DB_USER') ?: 'sigah_app',
  'db_pass' => getenv('SIGAH_DB_PASS') ?: 'Sigah_App_2026!',
  'app_name'=> 'SIGAH',
  'app_version' => '1.0.0',
  'timezone'=> 'America/Panama',
  'session_minutes' => 30,
];
