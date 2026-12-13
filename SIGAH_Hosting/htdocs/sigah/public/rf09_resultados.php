<?php require __DIR__.'/../lib/bootstrap.php'; $modKey='rf09'; requiere_modulo($modKey);
// RF-09 Cargar resultados de laboratorio (INSERT/UPDATE/DELETE de resultados + cierre de orden + RF-10 notificación)
$m=(int)($_GET['m'] ?? post('m'));
if ($_SERVER['REQUEST_METHOD']==='POST') {
  try {
    $a=post('accion');
    if ($a==='agregar') {
      if (!val("SELECT COUNT(*) FROM muestra m JOIN orden_examen o ON o.id_orden=m.id_orden WHERE m.id_muestra=? AND o.estado='EN_PROCESO'",[$m])) throw new Exception('La muestra no admite más resultados.');
      if (post('parametro')===''||post('valor')==='') throw new Exception('Parámetro y valor son obligatorios.');
      q("INSERT INTO resultado_lab (id_muestra,parametro,valor,unidad,rango_referencia) VALUES (?,?,?,?,?)",[$m,post('parametro'),post('valor'),post('unidad'),post('rango')]);
      audit('INSERT','resultado_lab',(int)db()->lastInsertId(),"Muestra $m"); flash('Resultado agregado.');
    } elseif ($a==='corregir') { q("UPDATE resultado_lab SET valor=? WHERE id_resultado=?",[post('valor'),(int)post('id')]); audit('UPDATE','resultado_lab',(int)post('id'),'Corrección'); flash('Valor corregido.');
    } elseif ($a==='quitar') { q("DELETE FROM resultado_lab WHERE id_resultado=?",[(int)post('id')]); audit('DELETE','resultado_lab',(int)post('id'),'Quitado'); flash('Resultado eliminado.');
    } elseif ($a==='finalizar') {
      if (!val("SELECT COUNT(*) FROM resultado_lab WHERE id_muestra=?",[$m])) throw new Exception('Cargue al menos un resultado.');
      db()->beginTransaction();
      $o=row("SELECT o.id_orden,o.id_turno,o.tipo_examen,t.numero_turno FROM muestra mu JOIN orden_examen o ON o.id_orden=mu.id_orden JOIN turno t ON t.id_turno=o.id_turno WHERE mu.id_muestra=?",[$m]);
      q("UPDATE muestra SET estado='PROCESADA' WHERE id_muestra=?",[$m]);
      q("UPDATE orden_examen SET estado='RESULTADO_CARGADO' WHERE id_orden=?",[$o['id_orden']]);
      if (!val("SELECT COUNT(*) FROM orden_examen WHERE id_turno=? AND estado<>'RESULTADO_CARGADO'",[$o['id_turno']])) q("UPDATE turno SET estado='EN_CONSULTA' WHERE id_turno=? AND estado='EN_LABORATORIO'",[$o['id_turno']]);
      notificar('MEDICO',"Resultados disponibles: {$o['tipo_examen']} - turno {$o['numero_turno']}",(int)$o['id_turno']);   // RF-10
      db()->commit(); audit('UPDATE','orden_examen',(int)$o['id_orden'],'Resultados cargados'); flash('Resultados finalizados y médico notificado.'); redirect('rf08_muestra.php');
    }
  } catch (Exception $e) { if (db()->inTransaction()) db()->rollBack(); flash($e->getMessage(),'err'); }
  redirect('rf09_resultados.php?m='.$m);
}
$info = $m ? row("SELECT mu.*,o.tipo_examen,t.numero_turno,p.nombre,p.apellido FROM muestra mu JOIN orden_examen o ON o.id_orden=mu.id_orden JOIN turno t ON t.id_turno=o.id_turno JOIN paciente p ON p.id_paciente=t.id_paciente WHERE mu.id_muestra=?",[$m]) : null;
$res = $info ? rows("SELECT * FROM resultado_lab WHERE id_muestra=? ORDER BY id_resultado",[$m]) : [];
$lista = rows("SELECT mu.id_muestra,o.tipo_examen,t.numero_turno,p.nombre,p.apellido FROM muestra mu JOIN orden_examen o ON o.id_orden=mu.id_orden JOIN turno t ON t.id_turno=o.id_turno JOIN paciente p ON p.id_paciente=t.id_paciente WHERE o.estado='EN_PROCESO'");
include __DIR__.'/../inc/header.php'; ?>
<?php if(!$info): ?><div class="card"><h2>Seleccione una muestra en proceso</h2><table><tr><th>Muestra</th><th>Turno</th><th>Paciente</th><th>Examen</th><th></th></tr>
<?php foreach($lista as $l) echo '<tr><td>'.$l['id_muestra'].'</td><td>'.$l['numero_turno'].'</td><td>'.h($l['nombre'].' '.$l['apellido']).'</td><td>'.h($l['tipo_examen']).'</td><td><a class="btn sm" href="?m='.$l['id_muestra'].'">Cargar</a></td></tr>'; if(!$lista) echo '<tr><td colspan="5" class="muted">Sin muestras.</td></tr>'; ?></table></div>
<?php else: ?>
<div class="card"><h2><?=h($info['tipo_examen'])?> — <?=h($info['nombre'].' '.$info['apellido'])?> <span class="muted">(turno <?=$info['numero_turno']?>)</span></h2>
<table><tr><th>Parámetro</th><th>Valor</th><th>Unidad</th><th>Referencia</th><th></th></tr>
<?php foreach($res as $r): ?><tr><td><?=h($r['parametro'])?></td><td><form method="post" style="display:flex;gap:6px"><?=csrf_field()?><input type="hidden" name="accion" value="corregir"><input type="hidden" name="m" value="<?=$m?>"><input type="hidden" name="id" value="<?=$r['id_resultado']?>"><input name="valor" value="<?=h($r['valor'])?>" style="width:90px"><button class="sm sec">Corregir</button></form></td><td><?=h($r['unidad'])?></td><td><?=h($r['rango_referencia'])?></td>
<td><form method="post"><?=csrf_field()?><input type="hidden" name="accion" value="quitar"><input type="hidden" name="m" value="<?=$m?>"><input type="hidden" name="id" value="<?=$r['id_resultado']?>"><button class="sm del">Quitar</button></form></td></tr><?php endforeach; if(!$res) echo '<tr><td colspan="5" class="muted">Sin resultados cargados.</td></tr>'; ?></table></div>
<div class="card"><h2>Agregar resultado</h2><form method="post"><?=csrf_field()?><input type="hidden" name="accion" value="agregar"><input type="hidden" name="m" value="<?=$m?>">
<div class="g2"><div><label>Parámetro *</label><input name="parametro" required></div><div><label>Valor *</label><input name="valor" required></div><div><label>Unidad</label><input name="unidad"></div><div><label>Rango de referencia</label><input name="rango"></div></div><button>Agregar</button></form>
<form method="post"><?=csrf_field()?><input type="hidden" name="accion" value="finalizar"><input type="hidden" name="m" value="<?=$m?>"><button class="sec">Finalizar y notificar al médico</button></form></div><?php endif; ?>
<?php include __DIR__.'/../inc/footer.php';
