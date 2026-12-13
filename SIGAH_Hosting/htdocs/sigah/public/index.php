<?php require __DIR__.'/../lib/bootstrap.php'; requiere_login(); $titulo='Panel principal'; $modKey='';
$k = [
 'Pacientes registrados'=>val("SELECT COUNT(*) FROM paciente"),
 'Turnos de hoy'=>val("SELECT COUNT(*) FROM turno WHERE fecha_turno=CURDATE()"),
 'En espera'=>val("SELECT COUNT(*) FROM turno WHERE estado='EN_ESPERA' AND fecha_turno=CURDATE()"),
 'Órdenes pendientes'=>val("SELECT COUNT(*) FROM orden_examen WHERE estado IN ('GENERADA','ENVIADA','EN_PROCESO')"),
 'Camas disponibles'=>val("SELECT COUNT(*) FROM cama WHERE estado='DISPONIBLE'"),
 'Emergencias activas'=>val("SELECT COUNT(*) FROM atencion_emergencia WHERE resultado='PENDIENTE'"),
];
include __DIR__.'/../inc/header.php'; ?>
<div class="kpis"><?php foreach($k as $n=>$v) echo '<div class="kpi"><b>'.(int)$v.'</b>'.h($n).'</div>'; ?></div>
<div class="card"><h2>Bienvenido(a)</h2><p>Use el menú lateral para acceder a los módulos habilitados para su rol. Notificaciones sin leer:
<b><?= (int)val("SELECT COUNT(*) FROM notificacion WHERE leida=0 AND id_rol_dest=(SELECT id_rol FROM rol WHERE nombre=?)",[rol_actual()]) ?></b></p></div>
<?php include __DIR__.'/../inc/footer.php';
