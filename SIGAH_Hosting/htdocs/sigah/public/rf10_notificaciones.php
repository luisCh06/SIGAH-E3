<?php require __DIR__.'/../lib/bootstrap.php'; $modKey='rf10'; requiere_modulo($modKey);
// RF-10 Notificar disponibilidad de resultados (SELECT / UPDATE leída)
$rid = (int)val("SELECT id_rol FROM rol WHERE nombre=?",[rol_actual()]);
if ($_SERVER['REQUEST_METHOD']==='POST') {
  if (post('id')==='todas') q("UPDATE notificacion SET leida=1 WHERE id_rol_dest=?",[$rid]); else q("UPDATE notificacion SET leida=1 WHERE id_notificacion=? AND id_rol_dest=?",[(int)post('id'),$rid]);
  redirect('rf10_notificaciones.php');
}
$n = rol_actual()==='ADMIN' ? rows("SELECT n.*,r.nombre rol FROM notificacion n JOIN rol r ON r.id_rol=n.id_rol_dest ORDER BY n.id_notificacion DESC LIMIT 60")
                            : rows("SELECT n.*,r.nombre rol FROM notificacion n JOIN rol r ON r.id_rol=n.id_rol_dest WHERE n.id_rol_dest=? ORDER BY n.id_notificacion DESC LIMIT 60",[$rid]);
include __DIR__.'/../inc/header.php'; ?>
<div class="card"><h2>Mis notificaciones</h2><table><tr><th>Fecha</th><th>Destino</th><th>Mensaje</th><th></th></tr>
<?php foreach($n as $x): ?><tr style="<?= $x['leida']?'opacity:.55':'font-weight:600' ?>"><td><?=h($x['creada_en'])?></td><td><?=h($x['rol'])?></td><td><?=h($x['mensaje'])?></td>
<td><?php if(!$x['leida']): ?><form method="post"><?=csrf_field()?><input type="hidden" name="id" value="<?=$x['id_notificacion']?>"><button class="sm sec">Marcar leída</button></form><?php endif; ?></td></tr><?php endforeach; if(!$n) echo '<tr><td colspan="4" class="muted">Sin notificaciones.</td></tr>'; ?></table>
<form method="post"><?=csrf_field()?><input type="hidden" name="id" value="todas"><button>Marcar todas como leídas</button></form></div>
<?php include __DIR__.'/../inc/footer.php';
