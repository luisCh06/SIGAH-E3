<?php require __DIR__.'/../lib/bootstrap.php'; requiere_login(); csrf_check(); if(rol_actual()!=='ADMIN'){http_response_code(403);exit('Solo administrador');} $titulo='Gestión de usuarios'; $modKey='';
// Administración de usuarios (INSERT / UPDATE / DELETE lógico)
if ($_SERVER['REQUEST_METHOD']==='POST') {
  try { $a=post('accion');
    if ($a==='crear') { if(strlen($_POST['clave']??'')<8) throw new Exception('La contraseña debe tener al menos 8 caracteres.');
      q("INSERT INTO usuario (id_rol,nombre,apellido,username,clave_hash) VALUES (?,?,?,?,?)",[(int)post('id_rol'),post('nombre'),post('apellido'),post('username'),password_hash($_POST['clave'],PASSWORD_BCRYPT)]); audit('INSERT','usuario',(int)db()->lastInsertId(),post('username')); flash('Usuario creado.');
    } elseif ($a==='estado') { if((int)post('id')===$_SESSION['uid']) throw new Exception('No puede desactivarse a sí mismo.'); q("UPDATE usuario SET activo=1-activo WHERE id_usuario=?",[(int)post('id')]); audit('UPDATE','usuario',(int)post('id'),'Cambio de estado'); flash('Estado actualizado.'); }
    elseif ($a==='eliminar') { $id=(int)post('id'); if($id===$_SESSION['uid']) throw new Exception('No puede eliminarse a sí mismo.');
      try { q("DELETE FROM usuario WHERE id_usuario=?",[$id]); audit('DELETE','usuario',$id,'Usuario eliminado'); flash('Usuario eliminado.'); }
      catch (PDOException $e2) { throw new Exception('No se puede eliminar: el usuario tiene historial (pacientes, consultas, órdenes o bitácora). Desactívelo para conservar la trazabilidad.'); } }
  } catch (PDOException $e) { flash('El nombre de usuario ya existe.','err'); } catch (Exception $e) { flash($e->getMessage(),'err'); }
  redirect('usuarios.php');
}
$us = rows("SELECT u.*,r.nombre rol FROM usuario u JOIN rol r ON r.id_rol=u.id_rol ORDER BY u.id_usuario"); $roles=rows("SELECT * FROM rol ORDER BY id_rol");
include __DIR__.'/../inc/header.php'; ?>
<div class="card"><h2>Nuevo usuario</h2><form method="post"><?=csrf_field()?><input type="hidden" name="accion" value="crear"><div class="g2"><div><label>Nombre</label><input name="nombre" required></div><div><label>Apellido</label><input name="apellido" required></div><div><label>Usuario</label><input name="username" required></div><div><label>Contraseña (mín. 8)</label><input type="password" name="clave" required></div>
<div><label>Rol</label><select name="id_rol"><?php foreach($roles as $r) echo '<option value="'.$r['id_rol'].'">'.h($r['nombre']).'</option>'; ?></select></div></div><button>Crear usuario</button></form></div>
<div class="card"><h2>Usuarios</h2><table><tr><th>Usuario</th><th>Nombre</th><th>Rol</th><th>Activo</th><th></th></tr><?php foreach($us as $u): ?><tr><td><?=h($u['username'])?></td><td><?=h($u['nombre'].' '.$u['apellido'])?></td><td><?=h($u['rol'])?></td><td><?=$u['activo']?'Sí':'No'?></td>
<td><form method="post"><?=csrf_field()?><input type="hidden" name="accion" value="estado"><input type="hidden" name="id" value="<?=$u['id_usuario']?>"><button class="sm sec"><?=$u['activo']?'Desactivar':'Activar'?></button></form>
<?php if($u['id_usuario']!=$_SESSION['uid']): ?><form method="post" style="display:inline" onsubmit="return confirm('¿Eliminar definitivamente a <?=h($u['username'])?>?')"><?=csrf_field()?><input type="hidden" name="accion" value="eliminar"><input type="hidden" name="id" value="<?=$u['id_usuario']?>"><button class="sm" style="background:#B91C1C">Eliminar</button></form><?php endif; ?></td></tr><?php endforeach; ?></table></div>
<?php include __DIR__.'/../inc/footer.php';
