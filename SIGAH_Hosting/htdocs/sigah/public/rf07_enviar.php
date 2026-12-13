<?php require __DIR__.'/../lib/bootstrap.php'; $modKey='rf07'; requiere_modulo($modKey);
// RF-07 Enviar orden a laboratorio (UPDATE estado + notificación al rol LABORATORIO)
if ($_SERVER['REQUEST_METHOD']==='POST') {
  try {
    $ids = post('id')==='todas' ? array_column(rows("SELECT id_orden FROM orden_examen WHERE estado='GENERADA'"),'id_orden') : [(int)post('id')];
    $n=0; foreach ($ids as $id) {
      $o = row("SELECT o.*,t.numero_turno FROM orden_examen o JOIN turno t ON t.id_turno=o.id_turno WHERE o.id_orden=? AND o.estado='GENERADA'",[$id]); if(!$o) continue;
      q("UPDATE orden_examen SET estado='ENVIADA',enviada_en=NOW() WHERE id_orden=?",[$id]);
      notificar('LABORATORIO',"Nueva orden #$id ({$o['tipo_examen']}) - turno {$o['numero_turno']}".($o['prioridad']==='URGENTE'?' [URGENTE]':''),(int)$o['id_turno']);
      audit('UPDATE','orden_examen',$id,'Enviada a laboratorio'); $n++; }
    flash($n? "$n orden(es) enviada(s) al laboratorio." : 'No hay órdenes pendientes de envío.', $n?'ok':'warn');
  } catch (Exception $e) { flash($e->getMessage(),'err'); }
  redirect('rf07_enviar.php');
}
$pend = rows("SELECT o.*,t.numero_turno,p.nombre,p.apellido FROM orden_examen o JOIN turno t ON t.id_turno=o.id_turno JOIN paciente p ON p.id_paciente=t.id_paciente WHERE o.estado='GENERADA' ORDER BY o.prioridad='URGENTE' DESC,o.id_orden");
include __DIR__.'/../inc/header.php'; ?>
<div class="card"><h2>Órdenes pendientes de envío</h2><table><tr><th>#</th><th>Turno</th><th>Paciente</th><th>Examen</th><th>Prioridad</th><th></th></tr>
<?php foreach($pend as $o): ?><tr><td><?=$o['id_orden']?></td><td><?=$o['numero_turno']?></td><td><?=h($o['nombre'].' '.$o['apellido'])?></td><td><?=h($o['tipo_examen'])?></td><td><?=h($o['prioridad'])?></td>
<td><form method="post"><?=csrf_field()?><input type="hidden" name="id" value="<?=$o['id_orden']?>"><button class="sm">Enviar</button></form></td></tr><?php endforeach; if(!$pend) echo '<tr><td colspan="6" class="muted">No hay órdenes pendientes.</td></tr>'; ?></table>
<?php if($pend): ?><form method="post"><?=csrf_field()?><input type="hidden" name="id" value="todas"><button>Enviar todas</button></form><?php endif; ?></div>
<?php include __DIR__.'/../inc/footer.php';
