<?php
// Vulnerable PHP file for testing
$password = "hardcoded123";
$user_input = $_GET['input'];
eval($user_input);
system("ls " . $_GET['dir']);
?>