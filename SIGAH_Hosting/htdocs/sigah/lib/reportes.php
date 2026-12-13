<?php
// Definición de reportes (SELECT) y exportadores a Excel (.xlsx), texto (.txt) y PDF
function reportes(): array {
  return [
   'atenciones'=>['Atenciones por período',"SELECT t.fecha_turno AS Fecha, t.numero_turno AS Turno, p.cedula AS Cédula, CONCAT(p.nombre,' ',p.apellido) AS Paciente, t.estado AS Estado, COALESCE(c.destino,'—') AS Destino, COALESCE(d.descripcion,'—') AS Diagnóstico
      FROM turno t JOIN paciente p ON p.id_paciente=t.id_paciente LEFT JOIN consulta c ON c.id_turno=t.id_turno LEFT JOIN diagnostico d ON d.id_consulta=c.id_consulta
      WHERE t.fecha_turno BETWEEN :d AND :h ORDER BY t.fecha_turno,t.numero_turno",true],
   'laboratorio'=>['Resultados de laboratorio',"SELECT o.generada_en AS Fecha, CONCAT(p.nombre,' ',p.apellido) AS Paciente, o.tipo_examen AS Examen, r.parametro AS Parámetro, r.valor AS Valor, r.unidad AS Unidad, r.rango_referencia AS Referencia
      FROM resultado_lab r JOIN muestra m ON m.id_muestra=r.id_muestra JOIN orden_examen o ON o.id_orden=m.id_orden JOIN turno t ON t.id_turno=o.id_turno JOIN paciente p ON p.id_paciente=t.id_paciente
      WHERE DATE(o.generada_en) BETWEEN :d AND :h ORDER BY o.generada_en",true],
   'farmacia'=>['Recetas dispensadas',"SELECT r.dispensada_en AS Fecha, CONCAT(p.nombre,' ',p.apellido) AS Paciente, r.medicamento AS Medicamento, r.dosis AS Dosis, r.cantidad AS Cantidad, CONCAT(u.nombre,' ',u.apellido) AS Farmacéutico
      FROM receta r JOIN consulta c ON c.id_consulta=r.id_consulta JOIN turno t ON t.id_turno=c.id_turno JOIN paciente p ON p.id_paciente=t.id_paciente LEFT JOIN usuario u ON u.id_usuario=r.id_farmaceutico
      WHERE r.estado='DISPENSADA' AND DATE(r.dispensada_en) BETWEEN :d AND :h ORDER BY r.dispensada_en",true],
   'camas'=>['Ocupación de camas',"SELECT cm.codigo AS Cama, cm.sala AS Sala, cm.estado AS Estado, COALESCE(CONCAT(p.nombre,' ',p.apellido),'—') AS Paciente, COALESCE(h.fecha_ingreso,'—') AS Ingreso
      FROM cama cm LEFT JOIN hospitalizacion h ON h.id_cama=cm.id_cama AND h.estado='ACTIVA' LEFT JOIN consulta c ON c.id_consulta=h.id_consulta LEFT JOIN turno t ON t.id_turno=c.id_turno LEFT JOIN paciente p ON p.id_paciente=t.id_paciente ORDER BY cm.sala,cm.codigo",false],
   'citas'=>['Citas de control programadas',"SELECT ct.fecha_hora AS Fecha, CONCAT(p.nombre,' ',p.apellido) AS Paciente, CONCAT('Dr(a). ',u.apellido) AS Médico, ct.motivo AS Motivo, ct.estado AS Estado
      FROM cita_control ct JOIN consulta c ON c.id_consulta=ct.id_consulta JOIN turno t ON t.id_turno=c.id_turno JOIN paciente p ON p.id_paciente=t.id_paciente JOIN usuario u ON u.id_usuario=ct.id_medico
      WHERE DATE(ct.fecha_hora) BETWEEN :d AND :h ORDER BY ct.fecha_hora",true],
   'emergencias'=>['Emergencias y resultado',"SELECT a.llegada_en AS Llegada, CONCAT(p.nombre,' ',p.apellido) AS Paciente, a.condicion AS Condición, a.resultado AS Resultado, COALESCE(a.resultado_en,'—') AS Resolución
      FROM atencion_emergencia a JOIN paciente p ON p.id_paciente=a.id_paciente WHERE DATE(a.llegada_en) BETWEEN :d AND :h ORDER BY a.llegada_en",true],
   'morgue'=>['Registro de morgue',"SELECT m.recibido_en AS Recibido, CONCAT(p.nombre,' ',p.apellido) AS Paciente, COALESCE(m.num_certificado,'—') AS Certificado, COALESCE(m.causa_muerte,'—') AS Causa, COALESCE(m.funeraria,'—') AS Funeraria
      FROM registro_morgue m JOIN paciente p ON p.id_paciente=m.id_paciente WHERE DATE(m.recibido_en) BETWEEN :d AND :h ORDER BY m.recibido_en",true],
  ];
}
function reporte_datos(string $k, string $d, string $h): array {
  $r = reportes()[$k]; $p = $r[2] ? [':d'=>$d, ':h'=>$h] : [];
  $st = q($r[1], $p); $rows = $st->fetchAll(PDO::FETCH_NUM); $cols = [];
  for ($i=0;$i<$st->columnCount();$i++) $cols[] = $st->getColumnMeta($i)['name'];
  return [$r[0], $cols, $rows];
}
function col_letra(int $i): string { $s=''; $i++; while($i>0){ $m=($i-1)%26; $s=chr(65+$m).$s; $i=intdiv($i-1,26);} return $s; }
/** Genera un archivo .xlsx real (Office Open XML) sin librerías externas */
function exportar_xlsx(string $titulo, array $cols, array $rows, string $archivo): void {
  $z = new ZipArchive(); $tmp = tempnam(sys_get_temp_dir(),'xl'); $z->open($tmp, ZipArchive::OVERWRITE);
  $z->addFromString('[Content_Types].xml','<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/></Types>');
  $z->addFromString('_rels/.rels','<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>');
  $z->addFromString('xl/workbook.xml','<?xml version="1.0" encoding="UTF-8"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Reporte" sheetId="1" r:id="rId1"/></sheets></workbook>');
  $z->addFromString('xl/_rels/workbook.xml.rels','<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>');
  $z->addFromString('xl/styles.xml','<?xml version="1.0" encoding="UTF-8"?><styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><color rgb="FFFFFFFF"/><sz val="11"/><name val="Calibri"/></font></fonts><fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FF0F766E"/></patternFill></fill></fills><borders count="1"><border/></borders><cellStyleXfs count="1"><xf/></cellStyleXfs><cellXfs count="2"><xf/><xf fontId="1" fillId="2" applyFont="1" applyFill="1"/></cellXfs></styleSheet>');
  $cell = function($c,$r,$v,$s){ $v=htmlspecialchars((string)$v,ENT_XML1|ENT_QUOTES,'UTF-8'); return '<c r="'.col_letra($c).$r.'" t="inlineStr"'.($s?' s="1"':'').'><is><t>'.$v.'</t></is></c>'; };
  $x='<?xml version="1.0" encoding="UTF-8"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><cols><col min="1" max="'.count($cols).'" width="22" customWidth="1"/></cols><sheetData><row r="1">';
  foreach($cols as $i=>$c) $x.=$cell($i,1,$c,true); $x.='</row>';
  foreach($rows as $ri=>$row){ $x.='<row r="'.($ri+2).'">'; foreach($row as $i=>$v) $x.=$cell($i,$ri+2,$v,false); $x.='</row>'; }
  $x.='</sheetData></worksheet>'; $z->addFromString('xl/worksheets/sheet1.xml',$x); $z->close();
  header('Content-Type: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'); header('Content-Disposition: attachment; filename="'.$archivo.'.xlsx"'); readfile($tmp); unlink($tmp);
}
function exportar_txt(string $titulo, array $cols, array $rows, string $archivo): void {
  header('Content-Type: text/plain; charset=utf-8'); header('Content-Disposition: attachment; filename="'.$archivo.'.txt"');
  echo "SIGAH - $titulo\nGenerado: ".date('Y-m-d H:i')."\n\n".implode("\t",$cols)."\n";
  foreach($rows as $r) echo implode("\t",array_map(fn($v)=>str_replace(["\t","\n"],' ',(string)$v),$r))."\n";
}
function exportar_pdf(string $titulo, array $cols, array $rows, string $archivo, string $rango): void {
  require_once __DIR__.'/fpdf/fpdf.php';
  $pdf = new FPDF('L','mm','A4'); $pdf->AddPage(); $c = fn($s)=>iconv('UTF-8','windows-1252//TRANSLIT',(string)$s);
  $pdf->SetFillColor(15,118,110); $pdf->Rect(10,8,277,14,'F'); $pdf->SetTextColor(255); $pdf->SetFont('Arial','B',14); $pdf->SetXY(14,10); $pdf->Cell(0,10,$c('SIGAH · '.$titulo),0,1);
  $pdf->SetTextColor(31,41,55); $pdf->SetFont('Arial','',9); $pdf->SetXY(10,25); $pdf->Cell(0,6,$c("Generado: ".date('Y-m-d H:i')." · $rango · Registros: ".count($rows)),0,1);
  $w = 277/max(1,count($cols)); $pdf->SetFont('Arial','B',9); $pdf->SetFillColor(204,251,241);
  foreach($cols as $n) $pdf->Cell($w,7,$c($n),1,0,'L',true); $pdf->Ln(); $pdf->SetFont('Arial','',8);
  foreach($rows as $r){ if($pdf->GetY()>185){ $pdf->AddPage(); } foreach($r as $v) $pdf->Cell($w,6,$c(mb_substr((string)$v,0,(int)($w/1.9))),1); $pdf->Ln(); }
  $pdf->Output('D',$archivo.'.pdf');
}
