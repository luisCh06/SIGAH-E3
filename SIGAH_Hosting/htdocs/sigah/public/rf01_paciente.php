<?php require __DIR__.'/../lib/bootstrap.php'; $modKey='rf01'; requiere_modulo($modKey);
// RF-01 Registrar datos del paciente  (DML: INSERT, UPDATE, DELETE, SELECT)
$a = post('accion');
if ($_SERVER['REQUEST_METHOD']==='POST') {
  try {
    if ($a==='crear' || $a==='actualizar') {
      $d = [post('cedula'),post('nombre'),post('apellido'),post('fecha_nacimiento'),post('sexo'),post('telefono'),post('direccion'),post('contacto')];
      if (!$d[0]||!$d[1]||!$d[2]||!$d[3]||!in_array($d[4],['M','F'])) throw new Exception('Complete los campos obligatorios (cédula, nombre, apellido, fecha de nacimiento y sexo).');
      if ($d[3] > date('Y-m-d')) throw new Exception('La fecha de nacimiento no puede ser futura.');
      if ($a==='crear') {
        q("INSERT INTO paciente (cedula,nombre,apellido,fecha_nacimiento,sexo,telefono,direccion,contacto_emergencia,registrado_por) VALUES (?,?,?,?,?,?,?,?,?)", [...$d,$_SESSION['uid']]);
        $id=(int)db()->lastInsertId(); audit('INSERT','paciente',$id,'Registro de paciente '.$d[0]); flash('Paciente registrado. Verifique su expediente (RF-02).');
      } else {
        $id=(int)post('id'); q("UPDATE paciente SET cedula=?,nombre=?,apellido=?,fecha_nacimiento=?,sexo=?,telefono=?,direccion=?,contacto_emergencia=? WHERE id_paciente=?", [...$d,$id]);
        audit('UPDATE','paciente',$id,'Actualización de datos'); flash('Datos actualizados.');
      }
    } elseif ($a==='eliminar') {
      $id=(int)post('id');
      if (val("SELECT COUNT(*) FROM expediente_clinico WHERE id_paciente=?",[$id])) throw new Exception('No se puede eliminar: el paciente ya tiene expediente clínico.');
      q("DELETE FROM paciente WHERE id_paciente=?",[$id]); audit('DELETE','paciente',$id,'Eliminado'); flash('Paciente eliminado.');
    }
  } catch (PDOException $e) { flash($e->getCode()==23000 ? 'Ya existe un paciente con esa cédula o hay datos relacionados.' : 'Error de base de datos.', 'err'); }
  catch (Exception $e) { flash($e->getMessage(),'err'); }
  redirect('rf01_paciente.php');
}
$edit = isset($_GET['edit']) ? row("SELECT * FROM paciente WHERE id_paciente=?",[(int)$_GET['edit']]) : null;
$bus = trim($_GET['q'] ?? '');
$lista = rows("SELECT p.*, e.num_expediente FROM paciente p LEFT JOIN expediente_clinico e ON e.id_paciente=p.id_paciente
               WHERE (?='' OR p.cedula LIKE CONCAT('%',?,'%') OR p.nombre LIKE CONCAT('%',?,'%') OR p.apellido LIKE CONCAT('%',?,'%')) ORDER BY p.id_paciente DESC LIMIT 100",[$bus,$bus,$bus,$bus]);
include __DIR__.'/../inc/header.php'; ?>
<div class="card"><h2><?= $edit?'Editar paciente':'Nuevo paciente' ?></h2>
<form method="post"><?=csrf_field()?><input type="hidden" name="accion" value="<?= $edit?'actualizar':'crear' ?>"><input type="hidden" name="id" value="<?=h($edit['id_paciente']??'')?>">
<div class="g2">
<div><label>Cédula *</label><input name="cedula" required value="<?=h($edit['cedula']??'')?>"></div>
<div><label>Nombre *</label><input name="nombre" required value="<?=h($edit['nombre']??'')?>"></div>
<div><label>Apellido *</label><input name="apellido" required value="<?=h($edit['apellido']??'')?>"></div>
<div><label>Fecha de nacimiento *</label><input type="date" name="fecha_nacimiento" required max="<?=date('Y-m-d')?>" value="<?=h($edit['fecha_nacimiento']??'')?>"></div>
<div><label>Sexo *</label><select name="sexo"><?php foreach(['M'=>'Masculino','F'=>'Femenino'] as $k=>$v) echo '<option value="'.$k.'"'.(($edit['sexo']??'')===$k?' selected':'').'>'.$v.'</option>'; ?></select></div>
<div><label>Teléfono</label><input name="telefono" value="<?=h($edit['telefono']??'')?>"></div>
<div><label>Dirección</label><input name="direccion" value="<?=h($edit['direccion']??'')?>"></div>
<div><label>Contacto de emergencia</label><input name="contacto" value="<?=h($edit['contacto_emergencia']??'')?>"></div></div>
<button><?= $edit?'Guardar cambios':'Registrar paciente' ?></button> <?php if($edit) echo '<a class="btn sec" href="rf01_paciente.php">Cancelar</a>'; ?></form></div>
<div class="card"><h2>Pacientes</h2><form method="get"><input name="q" placeholder="Buscar por cédula, nombre o apellido" value="<?=h($bus)?>"></form><br>
<table><tr><th>Cédula</th><th>Paciente</th><th>Nacimiento</th><th>Expediente</th><th></th></tr>
<?php foreach($lista as $p): ?><tr><td><?=h($p['cedula'])?></td><td><?=h($p['nombre'].' '.$p['apellido'])?></td><td><?=h($p['fecha_nacimiento'])?></td>
<td><?= $p['num_expediente']?'<span class="tag">'.h($p['num_expediente']).'</span>':'<span class="muted">Sin expediente</span>' ?></td>
<td><a class="btn sm sec" href="?edit=<?=$p['id_paciente']?>">Editar</a>
<form method="post" style="display:inline" onsubmit="return confirm('¿Eliminar paciente?')"><?=csrf_field()?><input type="hidden" name="accion" value="eliminar"><input type="hidden" name="id" value="<?=$p['id_paciente']?>"><button class="sm del">Eliminar</button></form></td></tr>
<?php endforeach; if(!$lista) echo '<tr><td colspan="5" class="muted">Sin resultados.</td></tr>'; ?></table></div>
<?php include __DIR__.'/../inc/footer.php';
