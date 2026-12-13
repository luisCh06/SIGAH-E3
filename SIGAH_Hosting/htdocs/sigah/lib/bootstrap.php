<?php
// SIGAH - Arranque común: configuración, conexión PDO, sesión, helpers
$CFG = require __DIR__ . '/../config/config.php';
date_default_timezone_set($CFG['timezone']);
ini_set('session.cookie_httponly', '1');
session_name('SIGAHSESS');
session_start();

function db(): PDO {
  static $pdo = null; global $CFG;
  if (!$pdo) {
    $dsn = "mysql:host={$CFG['db_host']};port={$CFG['db_port']};dbname={$CFG['db_name']};charset=utf8mb4";
    $pdo = new PDO($dsn, $CFG['db_user'], $CFG['db_pass'], [
      PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
      PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
      PDO::ATTR_EMULATE_PREPARES => false,
    ]);
  }
  return $pdo;
}
/** Ejecuta una sentencia preparada (DML: SELECT/INSERT/UPDATE/DELETE) */
function q(string $sql, array $p = []): PDOStatement { $st = db()->prepare($sql); $st->execute($p); return $st; }
function rows(string $sql, array $p = []): array { return q($sql,$p)->fetchAll(); }
function row(string $sql, array $p = []) { return q($sql,$p)->fetch(); }
function val(string $sql, array $p = []) { return q($sql,$p)->fetchColumn(); }
function h($s): string { return htmlspecialchars((string)$s, ENT_QUOTES, 'UTF-8'); }
function post(string $k, $d = '') { return isset($_POST[$k]) ? trim((string)$_POST[$k]) : $d; }
function flash(string $msg, string $type='ok'): void { $_SESSION['flash'][] = [$type,$msg]; }
function redirect(string $u): never { header("Location: $u"); exit; }

// ---- Auditoría (DRT-06 / RNF-04) ----
function audit(string $accion, string $tabla, ?int $id = null, string $detalle = ''): void {
  q("INSERT INTO bitacora (id_usuario,accion,tabla,registro_id,detalle,ip) VALUES (?,?,?,?,?,?)",
    [$_SESSION['uid'] ?? null, $accion, $tabla, $id, mb_substr($detalle,0,250), $_SERVER['REMOTE_ADDR'] ?? '']);
}
// ---- Notificaciones entre módulos (RF-10 / DRT-04) ----
function notificar(string $rol, string $msg, ?int $turno = null): void {
  $idr = val("SELECT id_rol FROM rol WHERE nombre=?", [$rol]);
  q("INSERT INTO notificacion (id_rol_dest,id_turno,mensaje) VALUES (?,?,?)", [$idr,$turno,$msg]);
}
// ---- CSRF ----
function csrf(): string { if (empty($_SESSION['csrf'])) $_SESSION['csrf']=bin2hex(random_bytes(16)); return $_SESSION['csrf']; }
function csrf_field(): string { return '<input type="hidden" name="_t" value="'.csrf().'">'; }
function csrf_check(): void {
  if ($_SERVER['REQUEST_METHOD']==='POST' && (empty($_SESSION['csrf']) || !hash_equals($_SESSION['csrf'], $_POST['_t'] ?? ''))) { http_response_code(400); exit('Token de seguridad inválido.'); }
}

// ---- Registro de módulos y permisos por rol (RBAC, DRT-05) ----
function modulos(): array {
  return [
    'rf01'=>['RF-01','Registrar paciente','rf01_paciente.php',['RECEPCIONISTA']],
    'rf02'=>['RF-02','Verificar expediente','rf02_verificar.php',['RECEPCIONISTA']],
    'rf03'=>['RF-03','Crear expediente','rf03_expediente.php',['RECEPCIONISTA']],
    'rf04'=>['RF-04','Turno y brazalete','rf04_turno.php',['RECEPCIONISTA']],
    'rf05'=>['RF-05','Signos vitales','rf05_signos.php',['ENFERMERO']],
    'rf06'=>['RF-06','Orden de exámenes','rf06_orden.php',['ENFERMERO','MEDICO']],
    'rf07'=>['RF-07','Enviar a laboratorio','rf07_enviar.php',['ENFERMERO','MEDICO']],
    'rf08'=>['RF-08','Procesar muestra','rf08_muestra.php',['LABORATORIO']],
    'rf09'=>['RF-09','Cargar resultados','rf09_resultados.php',['LABORATORIO']],
    'rf10'=>['RF-10','Notificaciones','rf10_notificaciones.php',['*']],
    'rf11'=>['RF-11','Diagnóstico','rf11_diagnostico.php',['MEDICO']],
    'rf12'=>['RF-12','Destino del paciente','rf12_destino.php',['MEDICO']],
    'rf13'=>['RF-13','Farmacia','rf13_farmacia.php',['FARMACEUTICO']],
    'rf14'=>['RF-14','Hospitalización','rf14_hospitalizacion.php',['HOSPITALIZACION']],
    'rf15'=>['RF-15','Citas de control','rf15_citas.php',['CITAS']],
    'rf16'=>['RF-16','Emergencia','rf16_emergencia.php',['MEDICO','AMBULANCIA']],
    'rf17'=>['RF-17','Estabilización','rf17_estabilizacion.php',['MEDICO']],
    'rf18'=>['RF-18','Morgue','rf18_morgue.php',['MORGUE']],
  ];
}
function rol_actual(): string { return $_SESSION['rol'] ?? ''; }
function puede(array $roles): bool { $r = rol_actual(); return $r==='ADMIN' || in_array('*',$roles) || in_array($r,$roles); }
function requiere_login(): void {
  global $CFG;
  if (empty($_SESSION['uid'])) redirect('login.php');
  if (time() - ($_SESSION['last'] ?? 0) > $CFG['session_minutes']*60) { session_destroy(); redirect('login.php?exp=1'); }
  $_SESSION['last'] = time();
}
function requiere_modulo(string $k): void {
  requiere_login(); csrf_check();
  $m = modulos()[$k];
  if (!puede($m[3])) { http_response_code(403); exit('Acceso denegado para su rol.'); }
}
function ahora(): string { return date('Y-m-d H:i:s'); }
