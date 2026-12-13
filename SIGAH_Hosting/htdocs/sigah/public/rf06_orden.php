<?php require __DIR__.'/../lib/bootstrap.php'; $modKey='rf06'; requiere_modulo($modKey);
// RF-06 Generar orden de exámenes (INSERT / DELETE de órdenes aún no enviadas)
if ($_SERVER['REQUEST_METHOD']==='POST') {
  try {
    if (post('accion')==='crear') {
      $t=(int)post('id_turno'); $ex=post('tipo_examen'); if($ex==='otro') $ex=post('otro');
      if (!$t||$ex==='') throw new Exception('Seleccione el turno y el examen.');
      if (!val("SELECT COUNT(*) FROM signos_vitales WHERE id_turno=?",[$t])) throw new Exception('Registre primero los signos vitales del paciente (RF-05).');
      q("INSERT INTO orden_examen (id_turno,id_solicitante,tipo_examen,prioridad) VALUES (?,?,?,?)",[$t,$_SESSION['uid'],$ex,post('prioridad')==='URGENTE'?'URGENTE':'NORMAL']);
      audit('INSERT','orden_examen',(int)db()->lastInsertId(),"$ex turno $t"); flash('Orden generada. Puede enviarla al laboratorio (RF-07).');
    } elseif (post('accion')==='eliminar') {
      $n=q("DELETE FROM orden_examen WHERE id_orden=? AND estado='GENERADA'",[(int)post('id')])->rowCount();
      if(!$n) throw new Exception('Solo se pueden eliminar órdenes no enviadas.'); audit('DELETE','orden_examen',(int)post('id'),'Orden eliminada'); flash('Orden eliminada.');
    }
  } catch (Exception $e) { flash($e->getMessage(),'err'); }
  redirect('rf06_orden.php');
}
$sel=(int)($_GET['turno'] ?? 0);
$turnos = rows("SELECT t.id_turno,t.numero_turno,p.nombre,p.apellido FROM turno t JOIN paciente p ON p.id_paciente=t.id_paciente WHERE t.fecha_turno=CURDATE() AND t.estado IN ('EN_TRIAJE','EN_ESPERA','EN_LABORATORIO','EN_CONSULTA') ORDER BY t.numero_turno");
$ordenes = rows("SELECT o.*,t.numero_turno,p.nombre,p.apellido FROM orden_examen o JOIN turno t ON t.id_turno=o.id_turno JOIN paciente p ON p.id_paciente=t.id_paciente ORDER BY o.id_orden DESC LIMIT 30");
include __DIR__.'/../inc/header.php'; ?>
<div class="card"><h2>Nueva orden de exámenes</h2><form method="post"><?=csrf_field()?><input type="hidden" name="accion" value="crear">
<label>Paciente</label><select name="id_turno" required><option value="">-- seleccione --</option><?php foreach($turnos as $c) echo '<option value="'.$c['id_turno'].'"'.($sel==$c['id_turno']?' selected':'').'>Turno '.$c['numero_turno'].' · '.h($c['nombre'].' '.$c['apellido']).'</option>'; ?></select>
<div class="g2"><div><label>Examen</label><select name="tipo_examen"><?php foreach(['Hemograma completo','Química sanguínea','Glucosa en ayunas','Examen general de orina','Perfil lipídico','Pruebas de función hepática','otro'] as $e) echo '<option>'.h($e).'</option>'; ?></select></div>
<div><label>Si eligió “otro”, especifique</label><input name="otro"></div><div><label>Prioridad</label><select name="prioridad"><option>NORMAL</option><option>URGENTE</option></select></div></div>
<button>Generar orden</button></form></div>
<div class="card"><h2>Órdenes recientes</h2><table><tr><th>#</th><th>Turno</th><th>Paciente</th><th>Examen</th><th>Estado</th><th></th></tr>
<?php foreach($ordenes as $o): ?><tr><td><?=$o['id_orden']?></td><td><?=$o['numero_turno']?></td><td><?=h($o['nombre'].' '.$o['apellido'])?></td><td><?=h($o['tipo_examen'])?></td><td><span class="tag"><?=h($o['estado'])?></span></td>
<td><?php if($o['estado']==='GENERADA'): ?><form method="post" style="display:inline"><?=csrf_field()?><input type="hidden" name="accion" value="eliminar"><input type="hidden" name="id" value="<?=$o['id_orden']?>"><button class="sm del">Eliminar</button></form><?php endif; ?></td></tr><?php endforeach; ?></table></div>
<?php include __DIR__.'/../inc/footer.php';
