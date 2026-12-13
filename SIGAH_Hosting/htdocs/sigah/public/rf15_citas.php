<?php require __DIR__.'/../lib/bootstrap.php'; $modKey='rf15'; requiere_modulo($modKey);
// RF-15 Agendar cita de control (INSERT con control de cruces, UPDATE reprogramar, DELETE cancelar)
if ($_SERVER['REQUEST_METHOD']==='POST') {
  try {
    $a=post('accion');
    if ($a==='agendar' || $a==='reprogramar') {
      $f=str_replace('T',' ',post('fecha')).':00'; if (strtotime($f)<=time()) throw new Exception('La fecha y hora deben ser futuras.');
      if ((int)date('G',strtotime($f))<7 || (int)date('G',strtotime($f))>=17) throw new Exception('Horario de citas: 7:00 a 17:00.');
      if ($a==='agendar') { q("INSERT INTO cita_control (id_consulta,id_medico,fecha_hora,motivo,id_agendador) VALUES (?,?,?,?,?)",[(int)post('id_consulta'),(int)post('id_medico'),$f,post('motivo'),$_SESSION['uid']]); audit('INSERT','cita_control',(int)db()->lastInsertId(),$f); flash('Cita agendada.'); }
      else { q("UPDATE cita_control SET fecha_hora=? WHERE id_cita=? AND estado='PROGRAMADA'",[$f,(int)post('id')]); audit('UPDATE','cita_control',(int)post('id'),"Reprogramada $f"); flash('Cita reprogramada.'); }
    } elseif ($a==='cancelar') { q("DELETE FROM cita_control WHERE id_cita=? AND estado='PROGRAMADA'",[(int)post('id')]); audit('DELETE','cita_control',(int)post('id'),'Cancelada'); flash('Cita cancelada.'); }
  } catch (PDOException $e) { flash($e->getCode()==23000 ? 'El médico ya tiene una cita en ese horario. Elija otro.' : 'Error de base de datos.','err'); }
  catch (Exception $e) { flash($e->getMessage(),'err'); }
  redirect('rf15_citas.php');
}
$pend = rows("SELECT c.id_consulta,t.numero_turno,p.nombre,p.apellido FROM consulta c JOIN turno t ON t.id_turno=c.id_turno JOIN paciente p ON p.id_paciente=t.id_paciente LEFT JOIN cita_control ct ON ct.id_consulta=c.id_consulta WHERE c.destino='CITA_CONTROL' AND ct.id_cita IS NULL");
$med = rows("SELECT u.id_usuario,u.nombre,u.apellido FROM usuario u JOIN rol r ON r.id_rol=u.id_rol WHERE r.nombre='MEDICO' AND u.activo=1");
$ag = rows("SELECT ct.*,p.nombre,p.apellido,u.apellido AS medico FROM cita_control ct JOIN consulta c ON c.id_consulta=ct.id_consulta JOIN turno t ON t.id_turno=c.id_turno JOIN paciente p ON p.id_paciente=t.id_paciente JOIN usuario u ON u.id_usuario=ct.id_medico WHERE ct.estado='PROGRAMADA' ORDER BY ct.fecha_hora");
include __DIR__.'/../inc/header.php'; ?>
<div class="card"><h2>Agendar cita de control</h2><form method="post"><?=csrf_field()?><input type="hidden" name="accion" value="agendar"><div class="g2">
<div><label>Paciente (con destino “cita de control”)</label><select name="id_consulta" required><?php foreach($pend as $x) echo '<option value="'.$x['id_consulta'].'">Turno '.$x['numero_turno'].' · '.h($x['nombre'].' '.$x['apellido']).'</option>'; ?></select></div>
<div><label>Médico</label><select name="id_medico"><?php foreach($med as $m) echo '<option value="'.$m['id_usuario'].'">Dr(a). '.h($m['nombre'].' '.$m['apellido']).'</option>'; ?></select></div>
<div><label>Fecha y hora</label><input type="datetime-local" name="fecha" required></div><div><label>Motivo</label><input name="motivo" value="Control post-consulta"></div></div>
<button <?= $pend?'':'disabled' ?>>Agendar cita</button><?php if(!$pend) echo ' <span class="muted">No hay pacientes pendientes de cita.</span>'; ?></form></div>
<div class="card"><h2>Agenda de citas programadas</h2><table><tr><th>Fecha y hora</th><th>Paciente</th><th>Médico</th><th>Motivo</th><th></th></tr>
<?php foreach($ag as $c): ?><tr><td><b><?=h(substr($c['fecha_hora'],0,16))?></b></td><td><?=h($c['nombre'].' '.$c['apellido'])?></td><td>Dr(a). <?=h($c['medico'])?></td><td><?=h($c['motivo'])?></td>
<td><form method="post" style="display:flex;gap:4px"><?=csrf_field()?><input type="hidden" name="id" value="<?=$c['id_cita']?>"><input type="datetime-local" name="fecha" style="width:190px"><button name="accion" value="reprogramar" class="sm sec">Reprogramar</button><button name="accion" value="cancelar" class="sm del">Cancelar</button></form></td></tr><?php endforeach; if(!$ag) echo '<tr><td colspan="5" class="muted">Sin citas programadas.</td></tr>'; ?></table></div>
<?php include __DIR__.'/../inc/footer.php';
