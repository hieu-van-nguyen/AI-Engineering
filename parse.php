<?php
declare(strict_types=1);

/**
 * Reads the roadmap (README.md) and the per-day guides (days/dayA_dayB/dayN.md)
 * and returns a structure the tracker page can render. Read-only; fixed paths only.
 */

const ROOT = __DIR__;

/** Relative URL of day N's page (relative so the tracker works in a subfolder too). */
function day_url(int $n): string
{
    return 'day.php?id=' . $n;
}

function e(string $s): string
{
    return htmlspecialchars($s, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

/** Escape first, then allow a tiny safe subset of markdown (code, bold, italic). */
function inline_md(string $s): string
{
    $s = preg_replace('/\[([^\]]+)\]\([^)]*\)/', '$1', $s) ?? $s; // links -> text only
    $s = e($s);
    $s = preg_replace('/`([^`]+)`/', '<code>$1</code>', $s) ?? $s;
    $s = preg_replace('/\*\*([^*]+)\*\*/', '<strong>$1</strong>', $s) ?? $s;
    $s = preg_replace('/(?<![*\w])\*([^*\s][^*]*)\*(?!\w)/', '<em>$1</em>', $s) ?? $s;
    return $s;
}

/** @return list<string> */
function read_lines(string $path): array
{
    $text = is_file($path) ? (string) file_get_contents($path) : '';
    return preg_split('/\R/', $text) ?: [];
}

/**
 * Parse checklist items from a day guide.
 * Skips fenced code blocks; keeps nested items. Items are keyed by day + hash of text
 * (not position), so editing/reordering a guide doesn't shuffle your saved progress.
 *
 * @return array{timebox: string, goal: string, blocks: list<array<string, mixed>>, groups: list<array{title: string, items: list<array{key: string, text: string, depth: int}>}>}|null
 */
function parse_day_file(int $n): ?array
{
    $files = glob(ROOT . "/days/*/day{$n}.md") ?: [];
    if ($files === []) {
        return null;
    }

    $fence = false;
    $code = [];
    $codeIndent = 0;
    $section = 'Checklist';
    $timebox = '';
    $goal = '';
    $groups = [];
    $blocks = [];
    $current = -1;
    $seen = [];

    foreach (read_lines($files[0]) as $i => $line) {
        // Fenced code blocks: rendered as-is, never parsed for checklist items.
        if (preg_match('/^(\s*)```/', $line, $m)) {
            if (!$fence) {
                $fence = true;
                $code = [];
                $codeIndent = strlen($m[1]);
            } else {
                $fence = false;
                $blocks[] = ['type' => 'code', 'text' => implode("\n", $code), 'depth' => intdiv($codeIndent, 2)];
            }
            continue;
        }
        if ($fence) {
            $code[] = strlen($line) >= $codeIndent ? substr($line, $codeIndent) : ltrim($line);
            continue;
        }
        if ($i === 0 && preg_match('/^# /', $line)) {
            continue; // title is shown in the page header
        }
        if (preg_match('/^\[Roadmap\]/', $line) || preg_match('/^Next:/', $line)) {
            continue; // markdown-to-markdown navigation, replaced by the tracker's own nav
        }
        if (preg_match('/^\*\*Time box:\*\*\s*(.+)$/', $line, $m)) {
            $timebox = trim($m[1]);
        }
        if (preg_match('/^#{2,3} (.+)$/', $line, $m)) {
            $section = trim($m[1]);
            $current = -1;
            $blocks[] = ['type' => 'heading', 'text' => $section, 'depth' => strlen(explode(' ', $line, 2)[0]) - 2];
            continue;
        }
        if ($section === 'Goal' && $goal === '' && trim($line) !== '') {
            $goal = trim($line);
        }
        if (preg_match('/^(\s*)- \[[ xX]\] (.+)$/', $line, $m)) {
            $text = trim($m[2]);
            $hash = hash('crc32b', mb_strtolower($text));
            $seen[$hash] = ($seen[$hash] ?? 0) + 1;
            $key = "d{$n}:{$hash}" . ($seen[$hash] > 1 ? '-' . $seen[$hash] : '');

            if ($current < 0) {
                $groups[] = ['title' => $section, 'items' => []];
                $current = count($groups) - 1;
            }
            $item = ['key' => $key, 'text' => $text, 'depth' => intdiv(strlen($m[1]), 2)];
            $groups[$current]['items'][] = $item;
            $blocks[] = ['type' => 'check'] + $item;
        } elseif (preg_match('/^(\s*)[-*] (.+)$/', $line, $m)) {
            $blocks[] = ['type' => 'bullet', 'text' => trim($m[2]), 'depth' => intdiv(strlen($m[1]), 2)];
        } elseif (trim($line) !== '') {
            $blocks[] = ['type' => 'para', 'text' => trim($line), 'depth' => 0];
        }
    }

    return ['timebox' => $timebox, 'goal' => $goal, 'groups' => $groups, 'blocks' => $blocks];
}

/**
 * @return list<array{title: string, weeks: list<array{title: string, days: list<array<string, mixed>>}>}>
 */
function load_plan(): array
{
    $text = implode("\n", read_lines(ROOT . '/README.md'));
    $plan = explode('## Daily Plan', $text, 2)[1] ?? '';

    $months = [];
    $mi = -1;
    $wi = -1;

    foreach (preg_split('/\R/', $plan) ?: [] as $line) {
        if (preg_match('/^## (Month \d+.*)$/', $line, $m)) {
            $months[] = ['title' => trim($m[1]), 'weeks' => []];
            $mi = count($months) - 1;
            $wi = -1;
        } elseif ($mi >= 0 && preg_match('/^### (Week \d+.*)$/', $line, $m)) {
            $months[$mi]['weeks'][] = ['title' => trim($m[1]), 'days' => []];
            $wi = count($months[$mi]['weeks']) - 1;
        } elseif (
            $mi >= 0 && $wi >= 0
            && preg_match('/^\| \[?(\d+)\]?(?:\([^)]*\))? \| ([^|]+) \| (.+) \|\s*$/', $line, $m)
        ) {
            $n = (int) $m[1];
            $months[$mi]['weeks'][$wi]['days'][] = [
                'n' => $n,
                'focus' => trim($m[2]),
                'action' => trim($m[3]),
                'detail' => parse_day_file($n),
            ];
        }
    }

    return $months;
}
