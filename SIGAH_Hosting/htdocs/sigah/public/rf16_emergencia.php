<?php require __DIR__.'/../lib/bootstrap.php'; $modKey='rf16'; requiere_modulo($modKey);
// RF-16 Registrar atención de emergencia (INSERT / UPDATE maniobras)
if ($_SERVER['REQUEST_METHOD']==='POST') {
  try {
    if (post('accion')==='crear') {
      if (post('condicion')==='') throw new Exception('Indique la condición del paciente.');
      db()->beginTransaction(); $ced=post('cedula'); $p=$ced!==''?row("SELECT id_paciente FROM paciente WHERE cedula=?",[$ced]):null;
      if (!$p) { // paciente desconocido o no registrado: registro mínimo (identificación provisional)
        $ced = $ced!=='' ? $ced : 'NN-'.date('YmdHis');
        q("INSERT INTO paciente (cedula,nombre,apellido,fecha_nacimiento,sexo,registrado_por) VALUES (?,?,?,?,?,?)",[$ced,post('nombre')?:'Paciente',post('apellido')?:'Sin identificar',post('nac')?:date('Y-m-d'),post('sexo')==='F'?'F':'M',$_SESSION['uid']]);
        $pid=(int)db()->lastInsertId(); } else $pid=(int)$p['id_paciente'];
      q("INSERT INTO atencion_emergencia (id_paciente,id_registrador,condicion,maniobras) VALUES (?,?,?,?)",[$pid,$_SESSION['uid'],post('condicion'),post('maniobras')]);
      $eid=(int)db()->lastInsertId(); db()->commit(); audit('INSERT','atencion_emergencia',$eid,'Ingreso por ambulancia'); flash('Emergencia registrada.');
    } elseif (post('accion')==='maniobras') {
      q("UPDATE atencion_emergencia SET maniobras=CONCAT(COALESCE(maniobras,''),' | ',?) WHERE id_emergencia=? AND resultado='PENDIENTE'",[date('H:i').' '.post('texto'),(int)post('id')]); audit('UPDATE','atencion_emergencia',(int)post('id'),'Maniobra'); flash('Maniobra registrada.');
    }
  } catch (PDOException $e) { if (db()->inTransaction()) db()->rollBack(); flash('No se pudo registrar (cédula duplicada u otro error).','err'); }
  catch (Exception $e) { if (db()->inTransaction()) db()->rollBack(); flash($e->getMessage(),'err'); }
  redirect('rf16_emergencia.php');
}
$act = rows("SELECT a.*,p.nombre,p.apellido,p.cedula FROM atencion_emergencia a JOIN paciente p ON p.id_paciente=a.id_paciente ORDER BY a.resultado='PENDIENTE' DESC,a.id_emergencia DESC LIMIT 30");
include __DIR__.'/../inc/header.php'; ?>
<div class="card"><h2>Recepción en área de choque</h2><form method="post"><?=csrf_field()?><input type="hidden" name="accion" value="crear">
<div class="g2"><div><label>Cédula (vacío si se desconoce)</label><input name="cedula"></div><div><label>Nombre</label><input name="nombre"></div><div><label>Apellido</label><input name="apellido"></div><div><label>Sexo</label><select name="sexo"><option value="M">M</option><option value="F">F</option></select></div></div>
<label>Condición del paciente *</label><input name="condicion" required placeholder="Ej.: paro cardiorrespiratorio, politraumatismo…"><label>Maniobras de reanimación aplicadas</label><input name="maniobras"><button>Registrar emergencia</button></form></div>
<div class="card"><h2>Emergencias</h2><table><tr><th>Llegada</th><th>Paciente</th><th>Condición</th><th>Maniobras</th><th>Resultado</th><th></th></tr>
<?php foreach($act as $a): ?><tr><td><?=h(substr($a['llegada_en'],11,5))?></td><td><?=h($a['nombre'].' '.$a['apellido'])?></td><td><?=h($a['condicion'])?></td><td><?=h($a['maniobras'])?></td><td><span class="tag"><?=h($a['resultado'])?></span></td>
<td><?php if($a['resultado']==='PENDIENTE'): ?><form method="post" style="display:flex;gap:4px"><?=csrf_field()?><input type="hidden" name="accion" value="maniobras"><input type="hidden" name="id" value="<?=$a['id_emergencia']?>"><input name="texto" placeholder="Nueva maniobra"><button class="sm">+</button></form><?php endif; ?></td></tr><?php endforeach; ?></table></div>
<?php include __DIR__.'/../inc/footer.php';
