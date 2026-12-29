// コピー・共有のボタンと、例の月。JavaScript が動かないときは、ボタンを出さない（文と URL は読める）。
const DONE_MILLISECONDS = 2000;

/** 日本時間の先月（`2026-11`）。例の月を、取得できる範囲の月にしておく。 */
function lastMonth(now = new Date()) {
  const tokyo = new Date(now.getTime() + 9 * 60 * 60 * 1000);
  return new Date(Date.UTC(tokyo.getUTCFullYear(), tokyo.getUTCMonth() - 1, 1)).toISOString().slice(0, 7);
}
for (const element of document.querySelectorAll('[data-last-month]')) element.textContent = lastMonth();

async function copy(button, source) {
  const label = button.dataset.label ??= button.textContent;
  try {
    await navigator.clipboard.writeText(source.textContent.trim());
    button.textContent = 'コピーしました';
  } catch {
    // コピーを許可していないブラウザー。手でコピーできるように選んでおく。
    getSelection().selectAllChildren(source);
    button.textContent = '選択しました';
  }
  clearTimeout(button.timer);
  button.timer = setTimeout(() => { button.textContent = label; }, DONE_MILLISECONDS);
}
for (const button of document.querySelectorAll('button[data-copy]')) {
  button.hidden = false;
  button.addEventListener('click', () => copy(button, document.getElementById(button.dataset.copy)));
}

const share = document.getElementById('share');
if (navigator.share) {
  share.hidden = false;
  // 共有の画面を閉じたときも失敗になるので、何もしない。
  share.addEventListener('click', () => navigator.share({ title: document.title, url: location.href.split('#')[0] }).catch(() => {}));
}
