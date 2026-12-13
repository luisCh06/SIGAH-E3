<?php require __DIR__.'/../lib/bootstrap.php'; require __DIR__.'/../lib/reportes.php'; requiere_login();
$k=$_GET['r'] ?? ''; if(!isset(reportes()[$k])) { http_response_code(404); exit('Reporte no existe'); }
$d=$_GET['d'] ?? date('Y-m-01'); $h=$_GET['h'] ?? date('Y-m-d'); [$nom,$cols,$rows]=reporte_datos($k,$d,$h);
$arch="SIGAH_{$k}_".date('Ymd'); audit('EXPORT','reporte',null,"$k ".($_GET['f']??''));
switch($_GET['f'] ?? '') { case 'xlsx': exportar_xlsx($nom,$cols,$rows,$arch); break; case 'txt': exportar_txt($nom,$cols,$rows,$arch); break; case 'pdf': exportar_pdf($nom,$cols,$rows,$arch,"Período $d a $h"); break; default: http_response_code(400); echo 'Formato inválido'; }
