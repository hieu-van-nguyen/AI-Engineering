<?php
declare(strict_types=1);

/** Day detail page, opened as /day.php?id=N (id is validated below). */

require __DIR__ . '/parse.php';

header('X-Content-Type-Options: nosniff');
header("Content-Security-Policy: default-src 'self'; script-src 'self'; style-src 'self'; frame-ancestors 'none'");

$n = filter_var($_GET['id'] ?? null, FILTER_VALIDATE_INT, ['options' => ['min_range' => 1, 'max_range' => 999]]);

$day = null;
$monthTitle = $weekTitle = '';
$last = 0;
foreach (load_plan() as $mo) {
    foreach ($mo['weeks'] as $wk) {
        foreach ($wk['days'] as $d) {
            $last = max($last, (int) $d['n']);
            if ($n !== false && (int) $d['n'] === $n) {
                $day = $d;
                $monthTitle = $mo['title'];
                $weekTitle = $wk['title'];
            }
        }
    }
}

if ($day === null) {
    http_response_code(404);
    header('Content-Type: text/plain; charset=utf-8');
    echo "Day not found\n";
    return;
}

$detail = $day['detail'];
$hasItems = $detail && $detail['groups'];
?>
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Day <?= $n ?> · <?= e($day['focus']) ?> · AI Engineering Tracker</title>
  <link rel="stylesheet" href="style.css">
</head>
<body data-page="day">
<header class="top">
  <nav class="daynav">
    <a href="./">← All days</a>
    <span>
      <?php if ($n > 1): ?><a href="<?= e(day_url($n - 1)) ?>">← Day <?= $n - 1 ?></a><?php endif; ?>
      <?php if ($n < $last): ?><a href="<?= e(day_url($n + 1)) ?>">Day <?= $n + 1 ?> →</a><?php endif; ?>
    </span>
  </nav>
  <h1>Day <?= $n ?> · <?= e($day['focus']) ?></h1>
  <p class="hint"><?= e($monthTitle) ?> · <?= e($weekTitle) ?><?= $detail && $detail['timebox'] ? ' · ' . e($detail['timebox']) : '' ?></p>
  <div class="stats"><span class="badge" id="day-progress"></span><span id="status" role="status"></span></div>
</header>

<main id="day-main" data-day="<?= $n ?>" data-mode="<?= $hasItems ? 'items' : 'toggle' ?>">
  <?php if ($hasItems): ?>
    <div class="bulk">
      <button type="button" data-action="all">Check all</button>
      <button type="button" data-action="none">Clear</button>
    </div>
    <?php foreach ($detail['blocks'] as $b): $d = min((int) ($b['depth'] ?? 0), 3); ?>
      <?php if ($b['type'] === 'heading'): ?>
        <?= $b['depth'] === 0 ? '<h3>' : '<h5>' ?><?= inline_md($b['text']) ?><?= $b['depth'] === 0 ? '</h3>' : '</h5>' ?>
      <?php elseif ($b['type'] === 'check'): ?>
        <div class="row depth-<?= $d ?>"><label><input type="checkbox" data-key="<?= e($b['key']) ?>"> <span><?= inline_md($b['text']) ?></span></label></div>
      <?php elseif ($b['type'] === 'bullet'): ?>
        <div class="row bullet depth-<?= $d ?>">• <?= inline_md($b['text']) ?></div>
      <?php elseif ($b['type'] === 'code'): ?>
        <pre class="depth-<?= $d ?>"><code><?= e($b['text']) ?></code></pre>
      <?php else: ?>
        <p class="para"><?= inline_md($b['text']) ?></p>
      <?php endif; ?>
    <?php endforeach; ?>
  <?php else: ?>
    <p class="no-guide">No detailed guide for this day yet. Roadmap plan: <?= inline_md($day['action']) ?></p>
    <label class="toggle"><input type="checkbox" data-key="day:<?= $n ?>"> <span>Day complete</span></label>
  <?php endif; ?>

  <label class="notes">Notes
    <textarea data-notes="<?= $n ?>" rows="6" maxlength="10000" placeholder="What I did, what broke, what I learned"></textarea>
  </label>
</main>
<script src="app.js"></script>
</body>
</html>
