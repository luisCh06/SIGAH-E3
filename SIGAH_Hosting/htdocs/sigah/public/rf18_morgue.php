<?php require __DIR__.'/../lib/bootstrap.php'; $modKey='rf18'; requiere_modulo($modKey);
// RF-18 Gestionar proceso de morgue: recepción -> certificado de defunción -> entrega a funeraria
if ($_SERVER['REQUEST_METHOD']==='POST') {
  try {
    $a=post('accion');
    if ($a==='recepcionar') {
      $t=post('tipo'); $id=(int)post('ref');
      if ($t==='E') { $x=row("SELECT id_paciente FROM atencion_emergencia WHERE id_emergencia=? AND resultado='NO_ESTABILIZADO'",[$id]); $e=$id; $c=null; }
      else { $x=row("SELECT t.id_paciente FROM consulta c JOIN turno t ON t.id_turno=c.id_turno WHERE c.id_consulta=? AND c.destino='FALLECIMIENTO'",[$id]); $e=null; $c=$id; }
      if(!$x) throw new Exception('Referencia inválida.');
      q("INSERT INTO registro_morgue (id_paciente,id_emergencia,id_consulta,id_responsable) VALUES (?,?,?,?)",[$x['id_paciente'],$e,$c,$_SESSION['uid']]); audit('INSERT','registro_morgue',(int)db()->lastInsertId(),'Recepción de cadáver'); flash('Cadáver recibido.');
    } elseif ($a==='certificado') {
      if (post('causa')==='') throw new Exception('Indique la causa de muerte.');
      $id=(int)post('id'); $num=sprintf('DEF-%s-%04d',date('Y'),$id);
      $n=q("UPDATE registro_morgue SET causa_muerte=?,num_certificado=?,certificado_en=NOW() WHERE id_morgue=? AND num_certificado IS NULL",[post('causa'),$num,$id])->rowCount();
      if(!$n) throw new Exception('El certificado ya fue emitido.'); audit('UPDATE','registro_morgue',$id,"Certificado $num"); flash("Certificado de defunción emitido: $num");
    } elseif ($a==='entregar') {
      if (post('funeraria')==='') throw new Exception('Indique la funeraria.');
      $n=q("UPDATE registro_morgue SET funeraria=?,entregado_en=NOW() WHERE id_morgue=? AND num_certificado IS NOT NULL AND entregado_en IS NULL",[post('funeraria'),(int)post('id')])->rowCount();
      if(!$n) throw new Exception('Emita primero el certificado de defunción.'); audit('UPDATE','registro_morgue',(int)post('id'),'Entrega a funeraria'); flash('Entrega registrada.');
    }
  } catch (Exception $e) { flash($e->getMessage(),'err'); }
  redirect('rf18_morgue.php');
}
$pe = rows("SELECT 'E' tipo,a.id_emergencia ref,p.nombre,p.apellido,'Emergencia no estabilizada' origen FROM atencion_emergencia a JOIN paciente p ON p.id_paciente=a.id_paciente WHERE a.resultado='NO_ESTABILIZADO' AND a.id_emergencia NOT IN (SELECT id_emergencia FROM registro_morgue WHERE id_emergencia IS NOT NULL)
 UNION ALL SELECT 'C',c.id_consulta,p.nombre,p.apellido,'Fallecimiento en consulta' FROM consulta c JOIN turno t ON t.id_turno=c.id_turno JOIN paciente p ON p.id_paciente=t.id_paciente WHERE c.destino='FALLECIMIENTO' AND c.id_consulta NOT IN (SELECT id_consulta FROM registro_morgue WHERE id_consulta IS NOT NULL)");
$reg = rows("SELECT m.*,p.nombre,p.apellido,p.cedula FROM registro_morgue m JOIN paciente p ON p.id_paciente=m.id_paciente ORDER BY m.id_morgue DESC");
include __DIR__.'/../inc/header.php'; ?>
<div class="card"><h2>Cadáveres por recibir</h2><table><tr><th>Paciente</th><th>Origen</th><th></th></tr><?php foreach($pe as $x): ?><tr><td><?=h($x['nombre'].' '.$x['apellido'])?></td><td><?=h($x['origen'])?></td>
<td><form method="post"><?=csrf_field()?><input type="hidden" name="accion" value="recepcionar"><input type="hidden" name="tipo" value="<?=$x['tipo']?>"><input type="hidden" name="ref" value="<?=$x['ref']?>"><button class="sm">Recepcionar</button></form></td></tr><?php endforeach; if(!$pe) echo '<tr><td colspan="3" class="muted">Ninguno pendiente.</td></tr>'; ?></table></div>
<div class="card"><h2>Registros de morgue</h2><table><tr><th>Paciente</th><th>Recibido</th><th>Certificado</th><th>Entrega</th></tr><?php foreach($reg as $m): ?><tr><td><?=h($m['nombre'].' '.$m['apellido'])?><br><span class="muted"><?=h($m['cedula'])?></span></td><td><?=h($m['recibido_en'])?></td>
<td><?php if($m['num_certificado']): ?><span class="tag"><?=h($m['num_certificado'])?></span><br><span class="muted"><?=h($m['causa_muerte'])?></span><?php else: ?><form method="post" style="display:flex;gap:4px"><?=csrf_field()?><input type="hidden" name="accion" value="certificado"><input type="hidden" name="id" value="<?=$m['id_morgue']?>"><input name="causa" placeholder="Causa de muerte"><button class="sm">Emitir</button></form><?php endif; ?></td>
<td><?php if($m['entregado_en']): ?>Entregado a <b><?=h($m['funeraria'])?></b><br><span class="muted"><?=h($m['entregado_en'])?></span><?php elseif($m['num_certificado']): ?><form method="post" style="display:flex;gap:4px"><?=csrf_field()?><input type="hidden" name="accion" value="entregar"><input type="hidden" name="id" value="<?=$m['id_morgue']?>"><input name="funeraria" placeholder="Funeraria"><button class="sm">Entregar</button></form><?php else: ?><span class="muted">Pendiente de certificado</span><?php endif; ?></td></tr><?php endforeach; ?></table></div>
<?php include __DIR__.'/../inc/footer.php';
