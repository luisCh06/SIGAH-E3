<?php require __DIR__.'/../lib/bootstrap.php'; $modKey='rf02'; requiere_modulo($modKey);
// RF-02 Verificar existencia de expediente (SELECT por cédula)
$ced = trim($_GET['cedula'] ?? ''); $res = null; $pac = null;
if ($ced !== '') {
  $pac = row("SELECT * FROM paciente WHERE cedula=?",[$ced]);
  $res = $pac ? row("SELECT * FROM expediente_clinico WHERE id_paciente=?",[$pac['id_paciente']]) : null;
  audit('SELECT','expediente_clinico',$res['id_expediente']??null,'Verificación por cédula '.$ced);
}
include __DIR__.'/../inc/header.php'; ?>
<div class="card"><h2>Buscar por cédula</h2><form method="get"><label>Cédula del paciente</label><input name="cedula" value="<?=h($ced)?>" required autofocus><button>Verificar</button></form></div>
<?php if ($ced!==''): ?><div class="card">
<?php if (!$pac): ?><div class="msg warn">El paciente no está registrado. Regístrelo primero.</div><a class="btn" href="rf01_paciente.php">Ir a RF-01 Registrar paciente</a>
<?php elseif ($res): ?><div class="msg ok">El paciente <b><?=h($pac['nombre'].' '.$pac['apellido'])?></b> ya cuenta con expediente <b><?=h($res['num_expediente'])?></b>. No se debe crear uno nuevo.</div>
<a class="btn" href="rf04_turno.php?id=<?=$pac['id_paciente']?>">Generar turno (RF-04)</a>
<?php else: ?><div class="msg warn"><b><?=h($pac['nombre'].' '.$pac['apellido'])?></b> no tiene expediente clínico.</div><a class="btn" href="rf03_expediente.php?id=<?=$pac['id_paciente']?>">Crear expediente (RF-03)</a><?php endif; ?></div><?php endif;
include __DIR__.'/../inc/footer.php';
