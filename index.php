<?php
declare(strict_types=1);

/** Landing page: overview of all 180 days; details live at /day.php?id=N. */

require __DIR__ . '/parse.php';

header('X-Content-Type-Options: nosniff');
header("Content-Security-Policy: default-src 'self'; script-src 'self'; style-src 'self'; frame-ancestors 'none'");

$months = load_plan();
$totalDays = 0;
foreach ($months as $mo) {
    foreach ($mo['weeks'] as $wk) {
        $totalDays += count($wk['days']);
    }
}
?>
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>AI Engineering: 180-Day Tracker</title>
  <link rel="stylesheet" href="style.css">
</head>
<body data-page="index">
<header class="top">
  <h1>AI Engineering: 180-Day Tracker</h1>
  <div class="stats">
    <progress id="overall" max="100" value="0"></progress>
    <span id="overall-text">0%</span>
    <span id="days-text">0 / <?= $totalDays ?> days</span>
    <span id="items-text"></span>
  </div>
  <div class="actions">
    <a class="btn" id="next" href="<?= e(day_url(1)) ?>">Continue: next day</a>
    <label><input type="checkbox" id="hide-done"> Hide completed days</label>
    <button type="button" id="export">Export progress</button>
    <label class="btn">Import progress<input type="file" id="import" accept="application/json" hidden></label>
    <span id="status" role="status"></span>
  </div>
  <p class="hint">Progress is saved in this browser (IndexedDB) for this address. Export a backup before changing host/port or clearing site data.</p>
</header>

<main id="plan" data-total-days="<?= $totalDays ?>">
<?php foreach ($months as $mo): ?>
  <section class="month">
    <h2><?= e($mo['title']) ?></h2>
    <?php foreach ($mo['weeks'] as $wk): ?>
    <details class="week">
      <summary><span><?= e($wk['title']) ?></span> <span class="badge wk-badge"></span></summary>
      <?php foreach ($wk['days'] as $d):
          $n = (int) $d['n'];
          $detail = $d['detail'];
          $keys = [];
          if ($detail && $detail['groups']) {
              foreach ($detail['groups'] as $g) {
                  foreach ($g['items'] as $it) {
                      $keys[] = $it['key'];
                  }
              }
          } else {
              $keys[] = "day:{$n}";
          }
          $mode = $detail && $detail['groups'] ? 'items' : 'toggle';
      ?>
      <a class="day" id="day-<?= $n ?>" href="<?= e(day_url($n)) ?>" data-day="<?= $n ?>" data-mode="<?= $mode ?>" data-keys="<?= e(implode(' ', $keys)) ?>">
        <span class="day-title">Day <?= $n ?> · <?= e($d['focus']) ?></span>
        <?php if ($detail && $detail['timebox']): ?><span class="meta"><?= e($detail['timebox']) ?></span><?php endif; ?>
        <span class="badge day-badge"></span>
      </a>
      <?php endforeach; ?>
    </details>
    <?php endforeach; ?>
  </section>
<?php endforeach; ?>
</main>
<script src="app.js"></script>
</body>
</html>
