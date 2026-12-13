<?php require __DIR__.'/../lib/bootstrap.php';
$err='';
if ($_SERVER['REQUEST_METHOD']==='POST') {
  $u = row("SELECT u.*, r.nombre AS rol FROM usuario u JOIN rol r ON r.id_rol=u.id_rol WHERE u.username=? AND u.activo=1", [post('username')]);
  if ($u && password_verify($_POST['clave'] ?? '', $u['clave_hash'])) {
    session_regenerate_id(true);
    $_SESSION = ['uid'=>(int)$u['id_usuario'],'rol'=>$u['rol'],'nombre'=>$u['nombre'].' '.$u['apellido'],'last'=>time()];
    audit('LOGIN','usuario',(int)$u['id_usuario'],'Inicio de sesión'); redirect('index.php');
  }
  $err='Usuario o contraseña incorrectos.';
}
?><!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Ingreso | SIGAH</title><link rel="stylesheet" href="assets/style.css"></head>
<body><div class="login"><img src="assets/logo.svg" alt="SIGAH"><h1>SIGAH</h1><p class="muted">Gestión de Procesos de Atención Hospitalaria</p>
<?php if($err) echo '<div class="msg err">'.h($err).'</div>'; if(isset($_GET['exp'])) echo '<div class="msg warn">Sesión expirada.</div>'; ?>
<form method="post" style="text-align:left"><label>Usuario</label><input name="username" required autofocus>
<label>Contraseña</label><input type="password" name="clave" required><button style="width:100%">Ingresar</button></form></div></body></html>
