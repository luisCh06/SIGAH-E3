<?php require __DIR__.'/../lib/bootstrap.php'; $modKey='rf11'; requiere_modulo($modKey);
// RF-11 Registrar diagnóstico médico (INSERT / UPDATE / DELETE / SELECT de resultados)
$t=(int)($_GET['turno'] ?? post('turno'));
if ($_SERVER['REQUEST_METHOD']==='POST') {
  try {
    $a=post('accion');
    if ($a==='guardar') {
      if (post('descripcion')==='') throw new Exception('La descripción del diagnóstico es obligatoria.');
      if (val("SELECT COUNT(*) FROM orden_examen WHERE id_turno=? AND estado<>'RESULTADO_CARGADO'",[$t])) throw new Exception('Existen exámenes sin resultado; espere la notificación del laboratorio.');
      db()->beginTransaction();
      $c=val("SELECT id_consulta FROM consulta WHERE id_turno=?",[$t]);
      if(!$c){ q("INSERT INTO consulta (id_turno,id_medico,motivo) VALUES (?,?,?)",[$t,$_SESSION['uid'],post('motivo')]); $c=(int)db()->lastInsertId(); }
      else q("UPDATE consulta SET motivo=? WHERE id_consulta=?",[post('motivo'),$c]);
      q("INSERT INTO diagnostico (id_consulta,codigo_cie10,descripcion,observaciones) VALUES (?,?,?,?)",[$c,post('cie10'),post('descripcion'),post('obs')]);
      db()->commit(); audit('INSERT','diagnostico',(int)db()->lastInsertId(),"Turno $t"); flash('Diagnóstico registrado. Defina el destino (RF-12).'); redirect('rf12_destino.php?turno='.$t);
    } elseif ($a==='eliminar') { q("DELETE FROM diagnostico WHERE id_diagnostico=?",[(int)post('id')]); audit('DELETE','diagnostico',(int)post('id'),'Eliminado'); flash('Diagnóstico eliminado.'); }
    elseif ($a==='editar') { q("UPDATE diagnostico SET descripcion=?,codigo_cie10=? WHERE id_diagnostico=?",[post('descripcion'),post('cie10'),(int)post('id')]); audit('UPDATE','diagnostico',(int)post('id'),'Editado'); flash('Diagnóstico actualizado.'); }
  } catch (Exception $e) { if (db()->inTransaction()) db()->rollBack(); flash($e->getMessage(),'err'); }
  redirect('rf11_diagnostico.php?turno='.$t);
}
$cola = rows("SELECT t.id_turno,t.numero_turno,p.nombre,p.apellido FROM turno t JOIN paciente p ON p.id_paciente=t.id_paciente WHERE t.fecha_turno=CURDATE() AND t.estado='EN_CONSULTA' ORDER BY t.prioridad='URGENTE' DESC,t.numero_turno");
$pac = $t ? row("SELECT t.*,p.nombre,p.apellido,p.cedula,e.alergias FROM turno t JOIN paciente p ON p.id_paciente=t.id_paciente LEFT JOIN expediente_clinico e ON e.id_paciente=p.id_paciente WHERE t.id_turno=?",[$t]) : null;
$sv  = $pac ? row("SELECT * FROM signos_vitales WHERE id_turno=? ORDER BY id_signos DESC LIMIT 1",[$t]) : null;
$res = $pac ? rows("SELECT o.tipo_examen,r.* FROM resultado_lab r JOIN muestra m ON m.id_muestra=r.id_muestra JOIN orden_examen o ON o.id_orden=m.id_orden WHERE o.id_turno=?",[$t]) : [];
$dx  = $pac ? rows("SELECT d.* FROM diagnostico d JOIN consulta c ON c.id_consulta=d.id_consulta WHERE c.id_turno=?",[$t]) : [];
include __DIR__.'/../inc/header.php'; ?>
<div class="card"><h2>Pacientes en consulta (con resultados)</h2><table><tr><th>Turno</th><th>Paciente</th><th></th></tr>
<?php foreach($cola as $c) echo '<tr><td>'.$c['numero_turno'].'</td><td>'.h($c['nombre'].' '.$c['apellido']).'</td><td><a class="btn sm" href="?turno='.$c['id_turno'].'">Atender</a></td></tr>'; if(!$cola) echo '<tr><td colspan="3" class="muted">Sin pacientes en consulta.</td></tr>'; ?></table></div>
<?php if($pac): ?>
<div class="card"><h2><?=h($pac['nombre'].' '.$pac['apellido'])?> <span class="muted">· Turno <?=$pac['numero_turno']?> · Alergias: <?=h($pac['alergias']?:'—')?></span></h2>
<?php if($sv) echo '<p><b>Signos vitales:</b> PA '.$sv['presion_sistolica'].'/'.$sv['presion_diastolica'].' · FC '.$sv['frecuencia_cardiaca'].' · Temp '.$sv['temperatura'].' °C · SatO₂ '.h($sv['saturacion_o2']).'%</p>'; ?>
<table><tr><th>Examen</th><th>Parámetro</th><th>Valor</th><th>Unidad</th><th>Referencia</th></tr><?php foreach($res as $r) echo '<tr><td>'.h($r['tipo_examen']).'</td><td>'.h($r['parametro']).'</td><td><b>'.h($r['valor']).'</b></td><td>'.h($r['unidad']).'</td><td>'.h($r['rango_referencia']).'</td></tr>'; if(!$res) echo '<tr><td colspan="5" class="muted">Sin resultados de laboratorio.</td></tr>'; ?></table></div>
<div class="card"><h2>Diagnóstico</h2>
<?php foreach($dx as $d): ?><form method="post" style="display:flex;gap:6px;margin-bottom:6px"><?=csrf_field()?><input type="hidden" name="turno" value="<?=$t?>"><input type="hidden" name="id" value="<?=$d['id_diagnostico']?>"><input name="cie10" value="<?=h($d['codigo_cie10'])?>" style="width:90px"><input name="descripcion" value="<?=h($d['descripcion'])?>">
<button name="accion" value="editar" class="sm sec">Guardar</button><button name="accion" value="eliminar" class="sm del">Eliminar</button></form><?php endforeach; ?>
<form method="post"><?=csrf_field()?><input type="hidden" name="turno" value="<?=$t?>"><input type="hidden" name="accion" value="guardar">
<div class="g2"><div><label>Motivo de consulta</label><input name="motivo"></div><div><label>Código CIE-10</label><input name="cie10"></div></div>
<label>Diagnóstico *</label><input name="descripcion" required><label>Observaciones</label><textarea name="obs" rows="2"></textarea><button>Registrar diagnóstico</button></form></div>
<?php endif; include __DIR__.'/../inc/footer.php';
