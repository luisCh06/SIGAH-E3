<?php require __DIR__.'/../lib/bootstrap.php'; if(!empty($_SESSION['uid'])) audit('LOGOUT','usuario',$_SESSION['uid'],'Cierre de sesión'); session_destroy(); redirect('login.php');
