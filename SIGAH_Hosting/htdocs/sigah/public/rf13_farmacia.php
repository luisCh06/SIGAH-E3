<?php require __DIR__.'/../lib/bootstrap.php'; $modKey='rf13'; requiere_modulo($modKey);
// RF-13 Validar y dispensar receta (UPDATE de estado con reglas de negocio)
if ($_SERVER['REQUEST_METHOD']==='POST') {
  try {
    $id=(int)post('id'); $a=post('accion');
    $r=row("SELECT r.*,c.destino,c.id_consulta FROM receta r JOIN consulta c ON c.id_consulta=r.id_consulta WHERE r.id_receta=?",[$id]); if(!$r) throw new Exception('Receta no encontrada.');
    if ($a==='validar') {
      if ($r['estado']!=='EMITIDA') throw new Exception('La receta ya fue procesada.');
      if (!val("SELECT COUNT(*) FROM diagnostico WHERE id_consulta=?",[$r['id_consulta']])) throw new Exception('La receta no tiene diagnóstico asociado; no puede validarse.');
      q("UPDATE receta SET estado='VALIDADA',id_farmaceutico=?,validada_en=NOW() WHERE id_receta=?",[$_SESSION['uid'],$id]); flash('Receta validada.');
    } elseif ($a==='rechazar') { q("UPDATE receta SET estado='RECHAZADA',id_farmaceutico=? WHERE id_receta=? AND estado='EMITIDA'",[$_SESSION['uid'],$id]); flash('Receta rechazada.','warn');
    } elseif ($a==='dispensar') {
      if ($r['estado']!=='VALIDADA') throw new Exception('Solo se dispensan recetas validadas.');
      if ($r['destino']==='HOSPITALIZACION' && val("SELECT COUNT(*) FROM hospitalizacion WHERE id_consulta=? AND estado='ACTIVA'",[$r['id_consulta']])) throw new Exception('El paciente sigue hospitalizado; se dispensa al egresar.');
      q("UPDATE receta SET estado='DISPENSADA',dispensada_en=NOW() WHERE id_receta=?",[$id]); flash('Medicamento dispensado.');
    }
    audit('UPDATE','receta',$id,$a);
  } catch (Exception $e) { flash($e->getMessage(),'err'); }
  redirect('rf13_farmacia.php');
}
$list = rows("SELECT r.*,c.destino,p.nombre,p.apellido,t.numero_turno,(SELECT descripcion FROM diagnostico d WHERE d.id_consulta=c.id_consulta LIMIT 1) dx
  FROM receta r JOIN consulta c ON c.id_consulta=r.id_consulta JOIN turno t ON t.id_turno=c.id_turno JOIN paciente p ON p.id_paciente=t.id_paciente
  WHERE r.estado IN ('EMITIDA','VALIDADA') ORDER BY r.id_receta");
include __DIR__.'/../inc/header.php'; ?>
<div class="card"><h2>Recetas pendientes</h2><table><tr><th>Turno</th><th>Paciente</th><th>Diagnóstico</th><th>Medicamento</th><th>Dosis</th><th>Cant.</th><th>Estado</th><th></th></tr>
<?php foreach($list as $r): ?><tr><td><?=$r['numero_turno']?></td><td><?=h($r['nombre'].' '.$r['apellido'])?></td><td><?=h($r['dx'])?></td><td><?=h($r['medicamento'])?></td><td><?=h($r['dosis'])?></td><td><?=$r['cantidad']?></td><td><span class="tag"><?=h($r['estado'])?></span></td>
<td><form method="post" style="display:flex;gap:4px"><?=csrf_field()?><input type="hidden" name="id" value="<?=$r['id_receta']?>">
<?php if($r['estado']==='EMITIDA'): ?><button name="accion" value="validar" class="sm">Validar</button><button name="accion" value="rechazar" class="sm del">Rechazar</button><?php else: ?><button name="accion" value="dispensar" class="sm">Dispensar</button><?php endif; ?></form></td></tr>
<?php endforeach; if(!$list) echo '<tr><td colspan="8" class="muted">No hay recetas pendientes.</td></tr>'; ?></table></div>
<?php include __DIR__.'/../inc/footer.php';
