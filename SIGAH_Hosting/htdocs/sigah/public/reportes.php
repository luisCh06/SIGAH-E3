<?php require __DIR__.'/../lib/bootstrap.php'; require __DIR__.'/../lib/reportes.php'; requiere_login(); $titulo='Reportes'; $modKey='';
$k = $_GET['r'] ?? 'atenciones'; if(!isset(reportes()[$k])) $k='atenciones';
$d = $_GET['d'] ?? date('Y-m-01'); $h = $_GET['h'] ?? date('Y-m-d');
[$nom,$cols,$rows] = reporte_datos($k,$d,$h);
include __DIR__.'/../inc/header.php'; ?>
<div class="card"><form method="get" class="g2"><div><label>Reporte</label><select name="r"><?php foreach(reportes() as $id=>$r) echo '<option value="'.$id.'"'.($id===$k?' selected':'').'>'.h($r[0]).'</option>'; ?></select></div>
<div><label>Desde</label><input type="date" name="d" value="<?=h($d)?>"></div><div><label>Hasta</label><input type="date" name="h" value="<?=h($h)?>"></div><div><button>Consultar</button></div></form>
<p style="margin-top:14px"><b>Exportar:</b>
<?php $qs='r='.urlencode($k).'&d='.urlencode($d).'&h='.urlencode($h); foreach(['xlsx'=>'Excel (.xlsx)','txt'=>'Texto (.txt)','pdf'=>'PDF'] as $f=>$l) echo '<a class="btn sm sec" style="margin-right:6px" href="export.php?'.$qs.'&f='.$f.'">'.$l.'</a>'; ?></p></div>
<div class="card"><h2><?=h($nom)?> <span class="muted">(<?=count($rows)?> registros)</span></h2><div style="overflow:auto"><table><tr><?php foreach($cols as $c) echo '<th>'.h($c).'</th>'; ?></tr>
<?php foreach($rows as $r){ echo '<tr>'; foreach($r as $v) echo '<td>'.h($v).'</td>'; echo '</tr>'; } if(!$rows) echo '<tr><td colspan="'.count($cols).'" class="muted">Sin datos en el rango.</td></tr>'; ?></table></div></div>
<?php include __DIR__.'/../inc/footer.php';
