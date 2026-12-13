<?php require __DIR__.'/../lib/bootstrap.php'; $modKey='rf05'; requiere_modulo($modKey);
// RF-05 Registrar signos vitales (INSERT + UPDATE estado de turno)
if ($_SERVER['REQUEST_METHOD']==='POST') {
  try {
    $t=(int)post('id_turno');
    $v=['sis'=>(int)post('sis'),'dia'=>(int)post('dia'),'fc'=>(int)post('fc'),'temp'=>(float)post('temp'),'sat'=>post('sat')===''?null:(int)post('sat'),'peso'=>post('peso')===''?null:(float)post('peso')];
    if ($v['sis']<40||$v['sis']>300||$v['dia']<20||$v['dia']>200||$v['dia']>=$v['sis']) throw new Exception('Presión arterial fuera de rango o inconsistente.');
    if ($v['fc']<20||$v['fc']>250) throw new Exception('Frecuencia cardíaca fuera de rango (20-250).');
    if ($v['temp']<25||$v['temp']>45) throw new Exception('Temperatura fuera de rango (25-45 °C).');
    if (!val("SELECT COUNT(*) FROM turno WHERE id_turno=? AND estado IN ('EN_ESPERA','EN_TRIAJE')",[$t])) throw new Exception('El turno no está disponible para triaje.');
    db()->beginTransaction();
    q("INSERT INTO signos_vitales (id_turno,id_enfermero,presion_sistolica,presion_diastolica,frecuencia_cardiaca,temperatura,saturacion_o2,peso_kg,observaciones) VALUES (?,?,?,?,?,?,?,?,?)",
      [$t,$_SESSION['uid'],$v['sis'],$v['dia'],$v['fc'],$v['temp'],$v['sat'],$v['peso'],post('obs')]);
    $sid=(int)db()->lastInsertId(); q("UPDATE turno SET estado='EN_TRIAJE' WHERE id_turno=?",[$t]); db()->commit();
    audit('INSERT','signos_vitales',$sid,"Turno $t"); flash('Signos vitales registrados.'); redirect('rf06_orden.php?turno='.$t);
  } catch (Exception $e) { if (db()->inTransaction()) db()->rollBack(); flash($e->getMessage(),'err'); redirect('rf05_signos.php'); }
}
$cola = rows("SELECT t.id_turno,t.numero_turno,t.prioridad,t.estado,p.nombre,p.apellido,p.fecha_nacimiento FROM turno t JOIN paciente p ON p.id_paciente=t.id_paciente WHERE t.fecha_turno=CURDATE() AND t.estado IN ('EN_ESPERA','EN_TRIAJE') ORDER BY t.prioridad='URGENTE' DESC, t.numero_turno");
$sel = (int)($_GET['turno'] ?? 0);
$hist = rows("SELECT s.*,t.numero_turno FROM signos_vitales s JOIN turno t ON t.id_turno=s.id_turno ORDER BY s.id_signos DESC LIMIT 10");
include __DIR__.'/../inc/header.php'; ?>
<div class="card"><h2>Registrar signos vitales</h2><form method="post"><?=csrf_field()?>
<label>Paciente (turno en cola, urgentes primero)</label><select name="id_turno" required><option value="">-- seleccione --</option>
<?php foreach($cola as $c) echo '<option value="'.$c['id_turno'].'"'.($sel==$c['id_turno']?' selected':'').'>Turno '.$c['numero_turno'].' · '.h($c['nombre'].' '.$c['apellido']).($c['prioridad']==='URGENTE'?' ⚠ URGENTE':'').'</option>'; ?></select>
<div class="g2"><div><label>Presión sistólica (mmHg) *</label><input type="number" name="sis" required></div><div><label>Presión diastólica (mmHg) *</label><input type="number" name="dia" required></div>
<div><label>Frecuencia cardíaca (lpm) *</label><input type="number" name="fc" required></div><div><label>Temperatura (°C) *</label><input type="number" step="0.1" name="temp" required></div>
<div><label>Saturación O₂ (%)</label><input type="number" name="sat" min="0" max="100"></div><div><label>Peso (kg)</label><input type="number" step="0.1" name="peso"></div></div>
<label>Observaciones</label><input name="obs"><button>Guardar y generar orden</button></form></div>
<div class="card"><h2>Últimos registros</h2><table><tr><th>Turno</th><th>PA</th><th>FC</th><th>Temp.</th><th>SatO₂</th><th>Fecha</th></tr>
<?php foreach($hist as $s) echo "<tr><td>{$s['numero_turno']}</td><td>{$s['presion_sistolica']}/{$s['presion_diastolica']}</td><td>{$s['frecuencia_cardiaca']}</td><td>{$s['temperatura']}</td><td>".h($s['saturacion_o2'])."</td><td>{$s['registrado_en']}</td></tr>"; ?></table></div>
<?php include __DIR__.'/../inc/footer.php';
