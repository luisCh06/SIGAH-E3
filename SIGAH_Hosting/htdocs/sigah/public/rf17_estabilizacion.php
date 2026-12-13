<?php require __DIR__.'/../lib/bootstrap.php'; $modKey='rf17'; requiere_modulo($modKey);
// RF-17 Registrar resultado de estabilización (UPDATE + derivación: flujo normal o Morgue)
if ($_SERVER['REQUEST_METHOD']==='POST') {
  try {
    $id=(int)post('id'); $r=post('resultado'); if(!in_array($r,['ESTABILIZADO','NO_ESTABILIZADO'])) throw new Exception('Seleccione el resultado.');
    $e=row("SELECT * FROM atencion_emergencia WHERE id_emergencia=? AND resultado='PENDIENTE'",[$id]); if(!$e) throw new Exception('La emergencia ya fue resuelta.');
    db()->beginTransaction(); q("UPDATE atencion_emergencia SET resultado=?,resultado_en=NOW() WHERE id_emergencia=?",[$r,$id]);
    if ($r==='ESTABILIZADO') {   // se incorpora al flujo normal a partir de Consultorio 1 (triaje) con turno urgente
      if (!val("SELECT COUNT(*) FROM expediente_clinico WHERE id_paciente=?",[$e['id_paciente']])) { $n=(int)val("SELECT COALESCE(MAX(id_expediente),0)+1 FROM expediente_clinico FOR UPDATE"); q("INSERT INTO expediente_clinico (id_paciente,num_expediente) VALUES (?,?)",[$e['id_paciente'],sprintf('EXP-%06d',$n)]); }
      $n=(int)val("SELECT COALESCE(MAX(numero_turno),0)+1 FROM turno WHERE fecha_turno=CURDATE() FOR UPDATE");
      q("INSERT INTO turno (id_paciente,numero_turno,prioridad,estado,fecha_turno) VALUES (?,?,'URGENTE','EN_TRIAJE',CURDATE())",[$e['id_paciente'],$n]); $tid=(int)db()->lastInsertId();
      q("INSERT INTO brazalete (id_turno,codigo) VALUES (?,?)",[$tid,sprintf('BRZ-%s-%04d',date('Ymd'),$n)]); notificar('ENFERMERO',"Paciente estabilizado ingresa a Consultorio 1 - turno urgente $n",$tid);
      $m="Estabilizado: turno urgente $n creado."; } else { notificar('MORGUE',"Paciente no estabilizado (emergencia #$id): recibir cadáver"); $m='No estabilizado: derivado a Morgue.'; }
    db()->commit(); audit('UPDATE','atencion_emergencia',$id,$r); flash($m);
  } catch (Exception $e) { if (db()->inTransaction()) db()->rollBack(); flash($e->getMessage(),'err'); }
  redirect('rf17_estabilizacion.php');
}
$p = rows("SELECT a.*,p.nombre,p.apellido FROM atencion_emergencia a JOIN paciente p ON p.id_paciente=a.id_paciente WHERE a.resultado='PENDIENTE' ORDER BY a.llegada_en");
include __DIR__.'/../inc/header.php'; ?>
<div class="card"><h2>Emergencias pendientes de resultado</h2><table><tr><th>Llegada</th><th>Paciente</th><th>Condición</th><th>Maniobras</th><th>Resultado</th></tr>
<?php foreach($p as $a): ?><tr><td><?=h(substr($a['llegada_en'],11,5))?></td><td><?=h($a['nombre'].' '.$a['apellido'])?></td><td><?=h($a['condicion'])?></td><td><?=h($a['maniobras'])?></td>
<td><form method="post" style="display:flex;gap:4px" onsubmit="return confirm('¿Confirmar el resultado? No se puede revertir.')"><?=csrf_field()?><input type="hidden" name="id" value="<?=$a['id_emergencia']?>"><button name="resultado" value="ESTABILIZADO" class="sm">Estabilizado</button><button name="resultado" value="NO_ESTABILIZADO" class="sm del">No estabilizado</button></form></td></tr><?php endforeach; if(!$p) echo '<tr><td colspan="5" class="muted">Sin emergencias pendientes.</td></tr>'; ?></table></div>
<?php include __DIR__.'/../inc/footer.php';
