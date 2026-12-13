<?php require __DIR__.'/../lib/bootstrap.php'; $modKey='rf04'; requiere_modulo($modKey);
// RF-04 Generar turno y brazalete (transacción)
$id = (int)($_GET['id'] ?? post('id'));
if ($_SERVER['REQUEST_METHOD']==='POST') {
  try {
    if (!val("SELECT COUNT(*) FROM expediente_clinico WHERE id_paciente=?",[$id])) throw new Exception('El paciente debe tener expediente antes de generar turno.');
    if (val("SELECT COUNT(*) FROM turno WHERE id_paciente=? AND fecha_turno=CURDATE() AND estado<>'FINALIZADO'",[$id])) throw new Exception('El paciente ya tiene un turno activo hoy.');
    db()->beginTransaction();
    $n = (int)val("SELECT COALESCE(MAX(numero_turno),0)+1 FROM turno WHERE fecha_turno=CURDATE() FOR UPDATE");
    q("INSERT INTO turno (id_paciente,numero_turno,prioridad,fecha_turno) VALUES (?,?,?,CURDATE())",[$id,$n,in_array(post('prioridad'),['NORMAL','URGENTE'])?post('prioridad'):'NORMAL']);
    $tid=(int)db()->lastInsertId();
    q("INSERT INTO brazalete (id_turno,codigo) VALUES (?,?)",[$tid, sprintf('BRZ-%s-%04d',date('Ymd'),$n)]);
    db()->commit(); audit('INSERT','turno',$tid,"Turno $n y brazalete"); flash("Turno N° $n generado.");
    redirect('rf04_turno.php?ver='.$tid);
  } catch (Exception $e) { if (db()->inTransaction()) db()->rollBack(); flash($e->getMessage(),'err'); redirect('rf04_turno.php?id='.$id); }
}
$ver = isset($_GET['ver']) ? row("SELECT t.*,b.codigo,p.nombre,p.apellido,p.cedula,e.num_expediente FROM turno t JOIN brazalete b ON b.id_turno=t.id_turno JOIN paciente p ON p.id_paciente=t.id_paciente JOIN expediente_clinico e ON e.id_paciente=p.id_paciente WHERE t.id_turno=?",[(int)$_GET['ver']]) : null;
$pac = $id ? row("SELECT * FROM paciente WHERE id_paciente=?",[$id]) : null;
$hoy = rows("SELECT t.id_turno,t.numero_turno,t.prioridad,t.estado,p.nombre,p.apellido FROM turno t JOIN paciente p ON p.id_paciente=t.id_paciente WHERE t.fecha_turno=CURDATE() ORDER BY t.numero_turno");
include __DIR__.'/../inc/header.php'; ?>
<?php if ($ver): ?><div class="card"><h2>Brazalete de identificación</h2><div class="brz"><b style="font-size:42px;color:var(--p)">Turno <?=$ver['numero_turno']?></b><br><b><?=h($ver['nombre'].' '.$ver['apellido'])?></b><br>Cédula: <?=h($ver['cedula'])?> · Exp.: <?=h($ver['num_expediente'])?><br>Código: <b><?=h($ver['codigo'])?></b> · Prioridad: <?=h($ver['prioridad'])?><br><span class="muted"><?=h($ver['hora_emision'])?></span></div>
<button class="noprint" onclick="window.print()">Imprimir brazalete</button></div><?php endif; ?>
<?php if ($pac): ?><div class="card"><h2>Generar turno para <?=h($pac['nombre'].' '.$pac['apellido'])?></h2><form method="post"><?=csrf_field()?><input type="hidden" name="id" value="<?=$id?>">
<label>Prioridad</label><select name="prioridad"><option>NORMAL</option><option>URGENTE</option></select><button>Generar turno y brazalete</button></form></div><?php endif; ?>
<div class="card"><h2>Turnos de hoy</h2><table><tr><th>N°</th><th>Paciente</th><th>Prioridad</th><th>Estado</th><th></th></tr>
<?php foreach($hoy as $t) echo '<tr><td>'.$t['numero_turno'].'</td><td>'.h($t['nombre'].' '.$t['apellido']).'</td><td>'.h($t['prioridad']).'</td><td><span class="tag">'.h($t['estado']).'</span></td><td><a class="btn sm sec" href="?ver='.$t['id_turno'].'">Brazalete</a></td></tr>'; if(!$hoy) echo '<tr><td colspan="5" class="muted">Sin turnos hoy.</td></tr>'; ?></table></div>
<?php include __DIR__.'/../inc/footer.php';
