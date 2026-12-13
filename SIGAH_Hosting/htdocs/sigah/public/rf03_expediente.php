<?php require __DIR__.'/../lib/bootstrap.php'; $modKey='rf03'; requiere_modulo($modKey);
// RF-03 Crear nuevo expediente clínico (INSERT / UPDATE)
$id = (int)($_GET['id'] ?? post('id'));
if ($_SERVER['REQUEST_METHOD']==='POST') {
  try {
    if (post('accion')==='crear') {
      if (val("SELECT COUNT(*) FROM expediente_clinico WHERE id_paciente=?",[$id])) throw new Exception('El paciente ya tiene expediente (un solo expediente por paciente).');
      db()->beginTransaction();
      $n = (int)val("SELECT COALESCE(MAX(id_expediente),0)+1 FROM expediente_clinico FOR UPDATE");
      q("INSERT INTO expediente_clinico (id_paciente,num_expediente,grupo_sanguineo,alergias,antecedentes) VALUES (?,?,?,?,?)",
        [$id, sprintf('EXP-%06d',$n), post('grupo'), post('alergias'), post('antecedentes')]);
      $eid=(int)db()->lastInsertId(); db()->commit(); audit('INSERT','expediente_clinico',$eid,'Nuevo expediente'); flash('Expediente creado: '.sprintf('EXP-%06d',$n));
    } else {
      q("UPDATE expediente_clinico SET grupo_sanguineo=?,alergias=?,antecedentes=? WHERE id_paciente=?",[post('grupo'),post('alergias'),post('antecedentes'),$id]);
      audit('UPDATE','expediente_clinico',$id,'Datos clínicos'); flash('Expediente actualizado.');
    }
  } catch (Exception $e) { if (db()->inTransaction()) db()->rollBack(); flash($e->getMessage(),'err'); }
  redirect('rf03_expediente.php?id='.$id);
}
$pac = $id ? row("SELECT * FROM paciente WHERE id_paciente=?",[$id]) : null;
$exp = $pac ? row("SELECT * FROM expediente_clinico WHERE id_paciente=?",[$id]) : null;
$sin = rows("SELECT p.id_paciente,p.cedula,p.nombre,p.apellido FROM paciente p LEFT JOIN expediente_clinico e ON e.id_paciente=p.id_paciente WHERE e.id_expediente IS NULL");
include __DIR__.'/../inc/header.php'; ?>
<?php if ($pac): ?><div class="card"><h2><?=h($pac['nombre'].' '.$pac['apellido'])?> <span class="muted">(<?=h($pac['cedula'])?>)</span> <?= $exp?'<span class="tag">'.h($exp['num_expediente']).'</span>':'' ?></h2>
<form method="post"><?=csrf_field()?><input type="hidden" name="id" value="<?=$id?>"><input type="hidden" name="accion" value="<?= $exp?'actualizar':'crear' ?>">
<div class="g2"><div><label>Grupo sanguíneo</label><select name="grupo"><?php foreach(['','O+','O-','A+','A-','B+','B-','AB+','AB-'] as $g) echo '<option'.(($exp['grupo_sanguineo']??'')===$g?' selected':'').'>'.$g.'</option>'; ?></select></div>
<div><label>Alergias</label><input name="alergias" value="<?=h($exp['alergias']??'')?>"></div></div>
<label>Antecedentes</label><textarea name="antecedentes" rows="3"><?=h($exp['antecedentes']??'')?></textarea>
<button><?= $exp?'Guardar cambios':'Crear expediente' ?></button> <?php if($exp) echo '<a class="btn sec" href="rf04_turno.php?id='.$id.'">Generar turno</a>'; ?></form></div>
<?php endif; ?>
<div class="card"><h2>Pacientes sin expediente</h2><table><tr><th>Cédula</th><th>Paciente</th><th></th></tr>
<?php foreach($sin as $s) echo '<tr><td>'.h($s['cedula']).'</td><td>'.h($s['nombre'].' '.$s['apellido']).'</td><td><a class="btn sm" href="?id='.$s['id_paciente'].'">Crear expediente</a></td></tr>'; if(!$sin) echo '<tr><td colspan="3" class="muted">Todos los pacientes tienen expediente.</td></tr>'; ?></table></div>
<?php include __DIR__.'/../inc/footer.php';
