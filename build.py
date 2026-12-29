"""Timepie のサイト（トップ・プライバシーポリシー・利用規約・サポート）を書き出す。

python3 build.py 2027年1月10日   # 公開する日（ポリシーの改定日と、規約の制定日）を渡す

ポリシーと規約の文は text/ の Markdown。ai.html・openapi.json は書き出さない（別に作ったものを置いている）。
"""
import html as escaping
import re
import sys

if len(sys.argv) != 2 or not re.fullmatch(r'\d{4}年\d{1,2}月\d{1,2}日', sys.argv[1]):
    sys.exit('公開する日を渡してください（例: python3 build.py 2027年1月10日）')
PUBLISHED = sys.argv[1]

EMAIL = 'timepie.app@gmail.com'
OPERATOR = 'Timepie 開発者'

def mail():
    return f'<a href="mailto:{EMAIL}">{EMAIL}</a>'

def inline(text):
    text = escaping.escape(text, quote=False)
    text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
    text = re.sub(r'\[([^\]]+)\]\((https://[^)]+)\)', r'<a href="\2">\1</a>', text)
    text = text.replace('https://pipo3944.github.io/timepie-site/', '')
    return text.replace(EMAIL, mail())

def markdown(path):
    """text/ の Markdown のうち、使っている書き方（見出し・段落・2段までの箇条書き・表）だけを HTML にする。"""
    out = []
    for block in re.split(r'\n{2,}', open(path).read().replace('{公開日}', PUBLISHED).strip()):
        lines = block.split('\n')
        heading = re.fullmatch(r'(#{1,3}) (.+)', block)
        if heading:
            level = len(heading[1])
            out.append(f'<h{level}>{inline(heading[2])}</h{level}>')
        elif lines[0].startswith('- '):
            depth, items = 0, ''
            for line in lines:
                item = re.fullmatch(r'((?:  )?)- (.+)', line)
                if not item:
                    sys.exit(f'{path}: 読めない行: {line}')
                level = 2 if item[1] else 1
                items += '<ul>' if level > depth else '</li></ul></li>' if level < depth else '</li>'
                items += f'<li>{inline(item[2])}'
                depth = level
            out.append(items + '</li></ul>' * depth)
        elif lines[0].startswith('|'):
            rows = [[inline(cell.strip()) for cell in line.strip('|').split('|')] for line in lines]
            head = ''.join(f'<th>{cell}</th>' for cell in rows[0])
            body = ''.join('<tr>' + ''.join(f'<td>{cell}</td>' for cell in row) + '</tr>' for row in rows[2:])
            out.append(f'<table class="policy"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>')
        elif lines[0].startswith('運営者：'):
            out.append('<p class="meta">' + '<br>'.join(inline(line) for line in lines) + '</p>')
        else:
            out.append('<p>' + inline(''.join(lines)) + '</p>')
    return '\n'.join(out)

def page(file, title, current, body):
    links = ''.join(
        f'<a href="{href}"{" aria-current=page" if href == current else ""}>{label}</a>'
        for href, label in [('privacy.html', 'プライバシー'), ('support.html', 'サポート')])
    html = f'''<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><link rel="icon" href="icon.svg"><link rel="stylesheet" href="style.css"></head>
<body><div class="wrap">
<nav><a href="./"><img src="icon.svg" alt=""></a><a class="name" href="./">Timepie</a><div class="links">{links}</div></nav>
{body}
<footer><span>© 2026 {OPERATOR}</span><a href="privacy.html">プライバシーポリシー</a><a href="terms.html">利用規約</a><a href="support.html">サポート</a></footer>
</div></body></html>
'''
    open(file, 'w').write(html)

page('index.html', 'Timepie — 稼働時間を押すだけで記録、収入もすぐ分かる', './', '''
<div class="hero"><img src="icon.svg" alt="Timepie のアイコン"><h1>Timepie</h1>
<p class="lead">稼働時間を押すだけで記録、収入もすぐ分かる</p>
<span class="badge">App Store で近日公開</span></div>
<div class="feats">
<div class="feat"><b>押すだけで計測</b><span>クライアントのカードを押して開始、もう一度押して停止</span></div>
<div class="feat"><b>今月の収入がすぐ分かる</b><span>時給・丸め・税の設定から、その場で計算</span></div>
<div class="feat"><b>ウィジェットとロック画面</b><span>アプリを開かずに始めて、止められる</span></div>
<div class="feat"><b>月末の明細は PDF で</b><span>クライアントごとの稼働明細を出力</span></div>
<div class="feat"><b>機種を変えても、そのまま</b><span>Apple でログインすると、無料でクラウドに保存</span></div>
<div class="feat"><b>買い切りの Pro</b><span>クライアントを何件でも。月の目標・年のまとめ・AI 連携も</span></div>
</div>
''')

page('privacy.html', 'プライバシーポリシー — Timepie', 'privacy.html', markdown('text/privacy.md'))
page('terms.html', '利用規約 — Timepie', 'terms.html', markdown('text/terms.md'))

page('support.html', 'サポート — Timepie', 'support.html', f'''
<h1>サポート</h1>
<p>困ったときは、まず下のよくある質問をご覧ください。解決しないときは、{mail()} までお送りください。</p>

<h2>よくある質問</h2>
<h3>ログインしないで使えますか？</h3>
<p>使えます。記録はこの iPhone の中に保存されます。クラウドに保存したいときだけ、Apple でログインしてください。</p>

<h3>機種を変えたとき、記録を引き継ぐには？</h3>
<p>前の iPhone で、設定 → クラウドとバックアップ → クラウドに保存 から Apple でログインしておきます。新しい iPhone でも同じ Apple Account でログインすると、記録が戻ります。クラウドに保存しない場合は、設定 → クラウドとバックアップ の「バックアップを書き出す」で作ったファイルから復元できます。</p>

<h3>無料で使える範囲は？</h3>
<p>クライアント2件までなら、計測・記録・レポート・明細の出力・クラウドに保存をすべて無料で使えます。Timepie Pro（買い切り）を買うと、クライアントを何件でも登録でき、月の目標・年のまとめ・AI 連携も使えます。</p>

<h3>機種を変えたら Pro が使えなくなりました</h3>
<p>設定の Timepie Pro の欄にある「購入を復元」を押してください。購入したときと同じ Apple Account で App Store にサインインしている必要があります。</p>

<h3>ホーム画面にウィジェットを置くには？</h3>
<p>ホーム画面の空いているところを長押しして「編集」→「ウィジェットを追加」から Timepie を選びます。ロック画面とコントロールセンターにも置けます。</p>

<h3>アカウントを削除するには？</h3>
<p>設定 → クラウドとバックアップ → クラウドに保存 →「アカウントを削除」から消せます。クラウドの記録は消えますが、iPhone の中の記録は残ります。くわしくは<a href="privacy.html">プライバシーポリシー</a>の「6. 保存期間と削除」をご覧ください。</p>

<h2>お問い合わせ</h2>
<div class="box"><p>メール：{mail()}</p><p class="meta">お使いの iPhone の機種と iOS のバージョン、アプリのバージョン（設定のいちばん下）を添えていただけると、早くお答えできます。</p></div>
''')
print('ok')
