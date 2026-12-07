<?php
declare(strict_types=1);

/**
 * Router for PHP's built-in server: php -S 127.0.0.1:8000 router.php
 * Serves only the landing page, /day.php?id=N, and two static assets.
 * Everything else (.git, markdown, dotfiles, other PHP files) returns 404.
 */

$path = parse_url($_SERVER['REQUEST_URI'] ?? '/', PHP_URL_PATH) ?: '/';

if ($path === '/' || $path === '/index.php') {
    require __DIR__ . '/index.php';
    return true;
}

if ($path === '/day.php') {
    require __DIR__ . '/day.php';
    return true;
}

$static = [
    '/app.js' => 'text/javascript; charset=utf-8',
    '/style.css' => 'text/css; charset=utf-8',
];
if (isset($static[$path])) {
    header('Content-Type: ' . $static[$path]);
    header('X-Content-Type-Options: nosniff');
    readfile(__DIR__ . $path);
    return true;
}

http_response_code(404);
header('Content-Type: text/plain; charset=utf-8');
echo "Not found\n";
return true;
