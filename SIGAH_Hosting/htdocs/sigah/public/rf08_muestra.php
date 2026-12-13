<?php require __DIR__.'/../lib/bootstrap.php'; $modKey='rf08'; requiere_modulo($modKey);
// RF-08 Registrar toma y procesamiento de muestra (INSERT / UPDATE)
if ($_SERVER['REQUEST_METHOD']==='POST') {
  try {
    if (post('accion')==='tomar') {
      $o=(int)post('id_orden'); if(!val("SELECT COUNT(*) FROM orden_examen WHERE id_orden=? AND estado='ENVIADA'",[$o])) throw new Exception('La orden no está disponible.');
      db()->beginTransaction();
      q("INSERT INTO muestra (id_orden,id_laboratorista,tipo_muestra) VALUES (?,?,?)",[$o,$_SESSION['uid'],post('tipo_muestra')?:'Sangre venosa']); $mid=(int)db()->lastInsertId();
      q("UPDATE orden_examen SET estado='EN_PROCESO' WHERE id_orden=?",[$o]);
      q("UPDATE turno SET estado='EN_LABORATORIO' WHERE id_turno=(SELECT id_turno FROM orden_examen WHERE id_orden=?)",[$o]); db()->commit();
      audit('INSERT','muestra',$mid,"Orden $o"); flash('Muestra registrada.');
    } elseif (post('accion')==='estado') {
      $e=post('estado'); if(!in_array($e,['TOMADA','PROCESANDO','PROCESADA'])) throw new Exception('Estado inválido.');
      q("UPDATE muestra SET estado=? WHERE id_muestra=?",[$e,(int)post('id')]); audit('UPDATE','muestra',(int)post('id'),"Estado $e"); flash('Estado actualizado.');
    }
  } catch (Exception $e) { if (db()->inTransaction()) db()->rollBack(); flash($e->getMessage(),'err'); }
  redirect('rf08_muestra.php');
}
$ord = rows("SELECT o.*,t.numero_turno,p.nombre,p.apellido FROM orden_examen o JOIN turno t ON t.id_turno=o.id_turno JOIN paciente p ON p.id_paciente=t.id_paciente WHERE o.estado='ENVIADA' ORDER BY o.prioridad='URGENTE' DESC,o.enviada_en");
$mue = rows("SELECT m.*,o.tipo_examen,t.numero_turno,p.nombre,p.apellido FROM muestra m JOIN orden_examen o ON o.id_orden=m.id_orden JOIN turno t ON t.id_turno=o.id_turno JOIN paciente p ON p.id_paciente=t.id_paciente WHERE o.estado='EN_PROCESO' ORDER BY m.id_muestra");
include __DIR__.'/../inc/header.php'; ?>
<div class="card"><h2>Órdenes recibidas (por tomar muestra)</h2><table><tr><th>#</th><th>Turno</th><th>Paciente</th><th>Examen</th><th>Prior.</th><th>Tipo de muestra</th><th></th></tr>
<?php foreach($ord as $o): ?><tr><td><?=$o['id_orden']?></td><td><?=$o['numero_turno']?></td><td><?=h($o['nombre'].' '.$o['apellido'])?></td><td><?=h($o['tipo_examen'])?></td><td><?=h($o['prioridad'])?></td>
<td colspan="2"><form method="post" style="display:flex;gap:6px"><?=csrf_field()?><input type="hidden" name="accion" value="tomar"><input type="hidden" name="id_orden" value="<?=$o['id_orden']?>"><select name="tipo_muestra"><option>Sangre venosa</option><option>Orina</option><option>Heces</option><option>Otra</option></select><button class="sm">Registrar toma</button></form></td></tr><?php endforeach; if(!$ord) echo '<tr><td colspan="7" class="muted">Sin órdenes por atender.</td></tr>'; ?></table></div>
<div class="card"><h2>Muestras en proceso</h2><table><tr><th>Muestra</th><th>Turno</th><th>Paciente</th><th>Examen</th><th>Estado</th><th></th></tr>
<?php foreach($mue as $m): ?><tr><td><?=$m['id_muestra']?></td><td><?=$m['numero_turno']?></td><td><?=h($m['nombre'].' '.$m['apellido'])?></td><td><?=h($m['tipo_examen'])?></td>
<td><form method="post" style="display:flex;gap:6px"><?=csrf_field()?><input type="hidden" name="accion" value="estado"><input type="hidden" name="id" value="<?=$m['id_muestra']?>"><select name="estado"><?php foreach(['TOMADA','PROCESANDO','PROCESADA'] as $s) echo '<option'.($m['estado']===$s?' selected':'').'>'.$s.'</option>'; ?></select><button class="sm">Actualizar</button></form></td>
<td><a class="btn sm" href="rf09_resultados.php?m=<?=$m['id_muestra']?>">Cargar resultados</a></td></tr><?php endforeach; if(!$mue) echo '<tr><td colspan="6" class="muted">Sin muestras en proceso.</td></tr>'; ?></table></div>
<?php include __DIR__.'/../inc/footer.php';
