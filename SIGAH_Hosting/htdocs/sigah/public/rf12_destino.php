<?php require __DIR__.'/../lib/bootstrap.php'; $modKey='rf12'; requiere_modulo($modKey);
// RF-12 Definir destino del paciente (UPDATE consulta + INSERT/DELETE receta + notificación al área)
$t=(int)($_GET['turno'] ?? post('turno'));
if ($_SERVER['REQUEST_METHOD']==='POST') {
  try {
    $c=(int)val("SELECT id_consulta FROM consulta WHERE id_turno=?",[$t]); if(!$c) throw new Exception('Registre primero el diagnóstico (RF-11).');
    $a=post('accion');
    if ($a==='receta') {
      if (post('medicamento')===''||post('dosis')===''||(int)post('cantidad')<1) throw new Exception('Complete medicamento, dosis y cantidad (>0).');
      q("INSERT INTO receta (id_consulta,medicamento,dosis,cantidad) VALUES (?,?,?,?)",[$c,post('medicamento'),post('dosis'),(int)post('cantidad')]); audit('INSERT','receta',(int)db()->lastInsertId(),"Consulta $c"); flash('Medicamento recetado.');
    } elseif ($a==='quitar') { q("DELETE FROM receta WHERE id_receta=? AND estado='EMITIDA'",[(int)post('id')]); audit('DELETE','receta',(int)post('id'),'Receta quitada'); flash('Medicamento quitado de la receta.');
    } elseif ($a==='destino') {
      $d=post('destino'); if(!in_array($d,['ALTA','HOSPITALIZACION','CITA_CONTROL','FALLECIMIENTO'])) throw new Exception('Seleccione un destino.');
      $num=val("SELECT numero_turno FROM turno WHERE id_turno=?",[$t]);
      if ($d==='ALTA' && !val("SELECT COUNT(*) FROM receta WHERE id_consulta=?",[$c])) flash('Aviso: el alta se registró sin receta médica.','warn');
      db()->beginTransaction();
      q("UPDATE consulta SET destino=? WHERE id_consulta=?",[$d,$c]);
      q("UPDATE turno SET estado='FINALIZADO' WHERE id_turno=?",[$t]);
      $map=['ALTA'=>['FARMACEUTICO',"Receta por dispensar - turno $num (alta médica)"],'HOSPITALIZACION'=>['HOSPITALIZACION',"Paciente turno $num requiere cama de hospitalización"],
            'CITA_CONTROL'=>['CITAS',"Agendar cita de control - turno $num"],'FALLECIMIENTO'=>['MORGUE',"Fallecimiento - recibir cadáver del turno $num"]];
      notificar($map[$d][0],$map[$d][1],$t);
      if ($d==='HOSPITALIZACION' || $d==='CITA_CONTROL') { if (val("SELECT COUNT(*) FROM receta WHERE id_consulta=? AND estado='EMITIDA'",[$c])) notificar('FARMACEUTICO',"Receta por validar - turno $num",$t); }
      db()->commit(); audit('UPDATE','consulta',$c,"Destino $d"); flash("Destino registrado: $d. Se notificó al área correspondiente.");
    }
  } catch (Exception $e) { if (db()->inTransaction()) db()->rollBack(); flash($e->getMessage(),'err'); }
  redirect('rf12_destino.php?turno='.$t);
}
$cola = rows("SELECT t.id_turno,t.numero_turno,p.nombre,p.apellido,c.destino FROM consulta c JOIN turno t ON t.id_turno=c.id_turno JOIN paciente p ON p.id_paciente=t.id_paciente WHERE t.fecha_turno=CURDATE() ORDER BY c.destino IS NOT NULL,t.numero_turno");
$con = $t ? row("SELECT c.*,t.numero_turno,p.nombre,p.apellido FROM consulta c JOIN turno t ON t.id_turno=c.id_turno JOIN paciente p ON p.id_paciente=t.id_paciente WHERE c.id_turno=?",[$t]) : null;
$rec = $con ? rows("SELECT * FROM receta WHERE id_consulta=?",[$con['id_consulta']]) : [];
include __DIR__.'/../inc/header.php'; ?>
<div class="card"><h2>Consultas de hoy</h2><table><tr><th>Turno</th><th>Paciente</th><th>Destino</th><th></th></tr>
<?php foreach($cola as $c) echo '<tr><td>'.$c['numero_turno'].'</td><td>'.h($c['nombre'].' '.$c['apellido']).'</td><td>'.($c['destino']?'<span class="tag">'.h($c['destino']).'</span>':'<span class="muted">Pendiente</span>').'</td><td><a class="btn sm" href="?turno='.$c['id_turno'].'">Abrir</a></td></tr>'; if(!$cola) echo '<tr><td colspan="4" class="muted">Sin consultas.</td></tr>'; ?></table></div>
<?php if($con): ?><div class="card"><h2>Receta — <?=h($con['nombre'].' '.$con['apellido'])?></h2>
<table><tr><th>Medicamento</th><th>Dosis</th><th>Cant.</th><th>Estado</th><th></th></tr><?php foreach($rec as $r): ?><tr><td><?=h($r['medicamento'])?></td><td><?=h($r['dosis'])?></td><td><?=$r['cantidad']?></td><td><span class="tag"><?=h($r['estado'])?></span></td>
<td><?php if($r['estado']==='EMITIDA'): ?><form method="post"><?=csrf_field()?><input type="hidden" name="turno" value="<?=$t?>"><input type="hidden" name="accion" value="quitar"><input type="hidden" name="id" value="<?=$r['id_receta']?>"><button class="sm del">Quitar</button></form><?php endif; ?></td></tr><?php endforeach; ?></table>
<?php if(!$con['destino']): ?><form method="post"><?=csrf_field()?><input type="hidden" name="turno" value="<?=$t?>"><input type="hidden" name="accion" value="receta"><div class="g2"><div><label>Medicamento</label><input name="medicamento"></div><div><label>Dosis</label><input name="dosis"></div><div><label>Cantidad</label><input type="number" name="cantidad" min="1" value="1"></div></div><button class="sec">Agregar a la receta</button></form><?php endif; ?></div>
<div class="card"><h2>Destino del paciente</h2><?php if($con['destino']): ?><div class="msg ok">Destino ya definido: <b><?=h($con['destino'])?></b></div><?php else: ?>
<form method="post"><?=csrf_field()?><input type="hidden" name="turno" value="<?=$t?>"><input type="hidden" name="accion" value="destino"><label>Destino *</label><select name="destino"><option value="">-- seleccione --</option><option value="ALTA">Alta médica (Farmacia)</option><option value="HOSPITALIZACION">Hospitalización</option><option value="CITA_CONTROL">Cita de control</option><option value="FALLECIMIENTO">Fallecimiento (Morgue)</option></select><button>Registrar destino</button></form><?php endif; ?></div><?php endif;
include __DIR__.'/../inc/footer.php';
