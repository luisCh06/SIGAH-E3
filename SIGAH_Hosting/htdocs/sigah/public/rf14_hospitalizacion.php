<?php require __DIR__.'/../lib/bootstrap.php'; $modKey='rf14'; requiere_modulo($modKey);
// RF-14 Asignar cama y registrar tratamiento (transacciones sobre cama/hospitalizacion)
if ($_SERVER['REQUEST_METHOD']==='POST') {
  try {
    $a=post('accion');
    if ($a==='asignar') {
      db()->beginTransaction();
      $cama=row("SELECT * FROM cama WHERE id_cama=? FOR UPDATE",[(int)post('id_cama')]);
      if(!$cama||$cama['estado']!=='DISPONIBLE') throw new Exception('La cama seleccionada no está disponible.');
      if (val("SELECT COUNT(*) FROM hospitalizacion WHERE id_consulta=?",[(int)post('id_consulta')])) throw new Exception('El paciente ya tiene cama asignada.');
      q("INSERT INTO hospitalizacion (id_consulta,id_cama,id_responsable) VALUES (?,?,?)",[(int)post('id_consulta'),$cama['id_cama'],$_SESSION['uid']]);
      $hid=(int)db()->lastInsertId(); q("UPDATE cama SET estado='OCUPADA' WHERE id_cama=?",[$cama['id_cama']]); db()->commit(); audit('INSERT','hospitalizacion',$hid,'Cama '.$cama['codigo']); flash('Cama '.$cama['codigo'].' asignada.');
    } elseif ($a==='tratamiento') {
      if (post('texto')==='') throw new Exception('Escriba el tratamiento suministrado.');
      $linea = '['.date('Y-m-d H:i').'] '.post('texto').' ('.$_SESSION['nombre'].")\n";
      q("UPDATE hospitalizacion SET tratamiento=CONCAT(COALESCE(tratamiento,''),?) WHERE id_hospitalizacion=? AND estado='ACTIVA'",[$linea,(int)post('id')]); audit('UPDATE','hospitalizacion',(int)post('id'),'Tratamiento diario'); flash('Tratamiento registrado.');
    } elseif ($a==='alta') {
      db()->beginTransaction(); $h=row("SELECT h.*,t.numero_turno FROM hospitalizacion h JOIN consulta c ON c.id_consulta=h.id_consulta JOIN turno t ON t.id_turno=c.id_turno WHERE h.id_hospitalizacion=? AND h.estado='ACTIVA' FOR UPDATE",[(int)post('id')]);
      if(!$h) throw new Exception('Hospitalización no activa.');
      q("UPDATE hospitalizacion SET estado='ALTA',fecha_alta=NOW() WHERE id_hospitalizacion=?",[$h['id_hospitalizacion']]); q("UPDATE cama SET estado='DISPONIBLE' WHERE id_cama=?",[$h['id_cama']]);
      notificar('FARMACEUTICO',"Egreso hospitalario: dispensar receta - turno {$h['numero_turno']}"); db()->commit(); audit('UPDATE','hospitalizacion',$h['id_hospitalizacion'],'Alta'); flash('Alta registrada; cama liberada y Farmacia notificada.');
    }
  } catch (Exception $e) { if (db()->inTransaction()) db()->rollBack(); flash($e->getMessage(),'err'); }
  redirect('rf14_hospitalizacion.php');
}
$pend = rows("SELECT c.id_consulta,t.numero_turno,p.nombre,p.apellido FROM consulta c JOIN turno t ON t.id_turno=c.id_turno JOIN paciente p ON p.id_paciente=t.id_paciente LEFT JOIN hospitalizacion h ON h.id_consulta=c.id_consulta WHERE c.destino='HOSPITALIZACION' AND h.id_hospitalizacion IS NULL");
$camas = rows("SELECT * FROM cama WHERE estado='DISPONIBLE' ORDER BY sala,codigo");
$todas = rows("SELECT sala,estado,COUNT(*) n FROM cama GROUP BY sala,estado ORDER BY sala");
$act = rows("SELECT h.*,cm.codigo,cm.sala,p.nombre,p.apellido FROM hospitalizacion h JOIN cama cm ON cm.id_cama=h.id_cama JOIN consulta c ON c.id_consulta=h.id_consulta JOIN turno t ON t.id_turno=c.id_turno JOIN paciente p ON p.id_paciente=t.id_paciente WHERE h.estado='ACTIVA'");
include __DIR__.'/../inc/header.php'; ?>
<div class="card"><h2>Pacientes por hospitalizar</h2><?php foreach($pend as $x): ?><form method="post" style="display:flex;gap:8px;align-items:center;margin-bottom:6px"><?=csrf_field()?><input type="hidden" name="accion" value="asignar"><input type="hidden" name="id_consulta" value="<?=$x['id_consulta']?>">
<b>Turno <?=$x['numero_turno']?> · <?=h($x['nombre'].' '.$x['apellido'])?></b><select name="id_cama" style="width:240px"><?php foreach($camas as $c) echo '<option value="'.$c['id_cama'].'">'.h($c['codigo'].' · '.$c['sala']).'</option>'; ?></select><button class="sm">Asignar cama</button></form><?php endforeach; if(!$pend) echo '<p class="muted">Sin pacientes pendientes de cama.</p>'; ?>
<p class="muted">Camas disponibles: <?=count($camas)?> · <?php foreach($todas as $t) echo h($t['sala'].' '.strtolower($t['estado']).': '.$t['n']).' | '; ?></p></div>
<div class="card"><h2>Pacientes hospitalizados</h2><?php foreach($act as $h): ?><div style="border-bottom:1px solid var(--bd);padding:8px 0"><b><?=h($h['nombre'].' '.$h['apellido'])?></b> · Cama <?=h($h['codigo'])?> (<?=h($h['sala'])?>) · ingreso <?=h($h['fecha_ingreso'])?>
<pre style="background:var(--bg);padding:8px;border-radius:6px;white-space:pre-wrap"><?=h($h['tratamiento']?:'Sin tratamiento registrado')?></pre>
<form method="post" style="display:flex;gap:6px"><?=csrf_field()?><input type="hidden" name="id" value="<?=$h['id_hospitalizacion']?>"><input name="texto" placeholder="Tratamiento del día"><button name="accion" value="tratamiento" class="sm">Registrar</button><button name="accion" value="alta" class="sm sec">Dar de alta</button></form></div><?php endforeach; if(!$act) echo '<p class="muted">Sin pacientes hospitalizados.</p>'; ?></div>
<?php include __DIR__.'/../inc/footer.php';
