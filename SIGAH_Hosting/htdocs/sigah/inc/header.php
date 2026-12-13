<?php
// Encabezado común. Requiere $modKey (clave del módulo) o $titulo.
global $CFG;
$titulo = $titulo ?? (modulos()[$modKey][0].' · '.modulos()[$modKey][1]);
?><!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="csrf" content="<?=csrf()?>"><title><?=h($titulo)?> | SIGAH</title><link rel="stylesheet" href="assets/style.css"></head><body>
<aside>
  <div class="brand"><img src="assets/logo.svg" alt="SIGAH">SIGAH</div>
  <a href="index.php">Inicio</a>
  <?php $g=false; foreach (modulos() as $k=>$m) if (puede($m[3])) { if(!$g){echo '<div class="grp">Módulos</div>';$g=true;} 
    echo '<a href="'.$m[2].'"'.(($modKey??'')===$k?' class="on"':'').'>'.h($m[0].' '.$m[1]).'</a>'; } ?>
  <div class="grp">Información</div>
  <a href="reportes.php">Reportes</a>
  <?php if (rol_actual()==='ADMIN'): ?><a href="usuarios.php">Usuarios</a><a href="bitacora.php">Bitácora</a><?php endif; ?>
  <a href="logout.php">Cerrar sesión</a>
</aside><main>
<div class="top"><h1><?=h($titulo)?></h1><span class="muted"><?=h($_SESSION['nombre']??'')?> · <span class="tag"><?=h(rol_actual())?></span></span></div>
<?php foreach ($_SESSION['flash'] ?? [] as [$t,$m]) echo '<div class="msg '.h($t).'">'.h($m).'</div>'; $_SESSION['flash']=[]; ?>
