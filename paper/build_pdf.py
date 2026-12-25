#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 paper/arxiv-v1.html 打印成 PDF（用本机 Chrome 的 headless 打印，无第三方依赖）。

    python paper/build_pdf.py
    python paper/build_pdf.py --url https://github.com/user/repo   # 顺带把仓库地址写进正文
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'arxiv-v1.html')
PDF = os.path.join(HERE, 'arxiv-v1.pdf')
CANDIDATES = [
    r'C:\Program Files\Google\Chrome\Application\chrome.exe',
    r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
    r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
    r'C:\Program Files\Microsoft\Edge\Application\msedge.exe',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/usr/bin/google-chrome',
    '/usr/bin/chromium',
]


def find_browser():
    for p in CANDIDATES:
        if os.path.exists(p):
            return p
    raise SystemExit('未找到 Chrome / Edge，可手动用浏览器打印 arxiv-v1.html 为 PDF')


def main():
    html = open(SRC, encoding='utf-8').read()
    url = None
    if '--url' in sys.argv:
        url = sys.argv[sys.argv.index('--url') + 1]
        html = html.replace('代码与数据见 GitHub 仓库 libero-plus-weight-sensitivity。',
                            f'代码与数据见 GitHub 仓库 {url}。')
        tmp = SRC.replace('.html', '.build.html')
        open(tmp, 'w', encoding='utf-8').write(html)
        src = tmp
    else:
        src = SRC
    exe = find_browser()
    cmd = [exe, '--headless=new', '--disable-gpu', '--no-pdf-header-footer',
           '--virtual-time-budget=4000', f'--print-to-pdf={PDF}',
           'file:///' + src.replace('\\', '/')]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    size = os.path.getsize(PDF)
    print(f'PDF: {PDF}  ({size/1024:.0f} KB)')
    if url:
        os.remove(src)


if __name__ == '__main__':
    main()
