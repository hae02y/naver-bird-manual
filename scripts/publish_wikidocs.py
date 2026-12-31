#!/usr/bin/env python3
"""Publish a personal-agent book and verify the complete WikiDocs manuscript."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
from urllib.parse import quote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
STATE = ROOT / 'docs/PUBLISH_STATE.json'
PAGES = sorted((ROOT / 'pages').glob('[0-1][0-9].md'))
REPOS = {'claude-duet-manual': ('duet-book-cover.png', 'Claude Duet의 능동형 업무 에이전트 사용법, 승인과 연결 도구, 클라우드 실행 및 보안 구조를 공식 자료와 가상 실습으로 설명하는 비공식 한국어 안내서.'), 'naver-bird-manual': ('bird-book-cover.png', '네이버의 일상 AI 에이전트 버드를 처음 시작하는 독자를 위한 비공식 한국어 안내서. 쇼핑·예약·일정부터 권한, 승인, API와 보안 구조까지 공식 자료와 가상 실습으로 설명합니다.')}
LINK = re.compile(r'(!?)\[([^\]\n]*)\]\(([^)\n]+)\)')

def call(cli, *args):
    # Keep serial writes at a modest pace and respect the service's advertised retry delay.
    for attempt in range(5):
        time.sleep(float(os.environ.get('WIKIDOCS_REQUEST_PAUSE', '3.5')))
        r = subprocess.run([cli, '--json', *map(str, args)], text=True, capture_output=True, timeout=120)
        if r.returncode == 0:
            return json.loads(r.stdout)
        message = r.stderr + r.stdout
        if os.environ.get('WIKIDOCS_DEFER_RATE_LIMIT') == '1' and re.search(r'429|rate limit|too many requests', message, re.I):
            raise RuntimeError(f'WikiDocs {args[:2]} rate limited; defer until next scheduled attempt: {message.strip()}')
        transient = re.search(r'fetch failed|connection reset|ETIMEDOUT|temporarily unavailable|MCP 서버에 연결할 수 없습니다', message, re.I)
        if attempt < 4 and (re.search(r'429|rate limit|too many requests|요청.{0,8}초과', message, re.I) or (args[1] != 'create' and transient)):
            retry = re.search(r'"retry_after"\s*:\s*(\d+)', message)
            minimum_delay = int(retry.group(1)) if retry else 30
            delay = max(minimum_delay, 30) * 2 ** attempt
            print(f'WikiDocs temporary limit; retry in {delay}s: {args[:2]}', flush=True)
            time.sleep(delay)
            continue
        raise RuntimeError(f'WikiDocs {args[:2]} failed: {message.strip()}')


def save(state):
    STATE.parent.mkdir(exist_ok=True)
    tmp = STATE.with_suffix('.tmp')
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2) + '\n')
    tmp.replace(STATE)


def identity(reply, *keys):
    if isinstance(reply, dict):
        for key in keys:
            if reply.get(key) is not None:
                return int(reply[key])
        for value in reply.values():
            if isinstance(value, dict):
                try:
                    return identity(value, *keys)
                except KeyError:
                    pass
    raise KeyError(f'no identifier {keys}')


def title(path):
    return path.read_text().splitlines()[0].removeprefix('# ').strip()


def image_url(reply):
    for url in re.findall(r'https://[^\s"<>\\)]+', json.dumps(reply, ensure_ascii=False)):
        if urlsplit(url).hostname in {'static.wikidocs.net','wikidocs.net'}:
            return url
    raise RuntimeError('No WikiDocs image URL returned')


def render(path, state, repo_url):
    def replace(match):
        image, label, dest = match.groups()
        if dest.startswith(('https://', 'http://', 'mailto:', '#')):
            return match.group(0)
        relative, _, anchor = dest.partition('#')
        candidate = (path.parent / relative).resolve()
        if candidate.parent == ROOT / 'pages' and candidate.name in state['pages'] and not image:
            return f'[{label}](https://wikidocs.net/{state["pages"][candidate.name]["id"]}{"#"+anchor if anchor else ""})'
        if image:
            url = state['pages'][path.name]['images'][dest]
            return f'![{label}]({url})'
        new_dest = f'{repo_url}/blob/main/{quote(str(candidate.relative_to(ROOT)), safe="/")}'
        return f'[{label}]({new_dest}{"#"+anchor if anchor else ""})'
    return LINK.sub(replace, path.read_text())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cli', default=os.environ.get('WIKIDOCS_CLI') or shutil.which('wikidocs'))
    parser.add_argument('--reserve-book', action='store_true', help='Create the book record and persist its ID before inserting reciprocal links')
    parser.add_argument('--raw-images', action='store_true', help='Use the already published GitHub asset URLs, reducing WikiDocs upload requests')
    args = parser.parse_args()
    if not args.cli:
        raise RuntimeError('WikiDocs CLI missing')
    if len(PAGES) != 20 or [p.name for p in PAGES] != [f'{i:02}.md' for i in range(20)]:
        raise RuntimeError('Expected 00–19 chapter files')
    repo = ROOT.name
    cover, description = REPOS[repo]
    if not (ROOT / 'assets' / cover).is_file():
        raise FileNotFoundError(cover)
    repo_url = f'https://github.com/hae02y/{repo}'
    state = json.loads(STATE.read_text()) if STATE.exists() else {'pages':{},'asset_uploads':{}}
    if 'book_id' not in state:
        summary = (f'{description}\n\n![책 표지](https://raw.githubusercontent.com/hae02y/{repo}/main/assets/{cover})\n\n'
                   '**함께 읽기** [처음 쓰는 피클 AI](https://wikidocs.net/book/21970) · [처음 쓰는 뮤즈 AI](https://wikidocs.net/book/22782) · '
                   f'[개인 AI 에이전트 시리즈 전체]({repo_url}/blob/main/SERIES.md)\n\n'
                   f'[원고와 출처]({repo_url}) · [독자 오픈채팅방](https://open.kakao.com/o/glN01iXi)')
        result = call(args.cli, 'books', 'create', '--subject', title(ROOT/'README.md'), '--summary', summary, '--open-yn','Y','--book-type','B')
        state['book_id'] = identity(result,'id','book_id')
        save(state)
        print(f'Book: {state["book_id"]}', flush=True)
    if args.reserve_book:
        print(f'Reserved book ID: {state["book_id"]}', flush=True)
        return
    for path in PAGES:
        if '{{DUET_BOOK_URL}}' in path.read_text() or '{{BIRD_BOOK_URL}}' in path.read_text():
            raise RuntimeError(f'Unresolved book link: {path.name}')
    existing = call(args.cli, 'books', 'get', state['book_id'])
    for path in PAGES:
        if path.name not in state['pages']:
            matches = [page for page in existing['pages'] if page['subject'] == title(path)]
            if len(matches) > 1:
                raise RuntimeError(f'Duplicate WikiDocs page title: {title(path)}')
            if matches:
                page_id = matches[0]['id']
            else:
                result = call(args.cli, 'pages', 'create','--book-id',state['book_id'],'--subject',title(path),'--content',title(path),'--open-yn','N')
                page_id = identity(result,'id','page_id')
            state['pages'][path.name] = {'id':page_id,'images':{}}
            save(state)
            print(f'Reserved {path.name}: {state["pages"][path.name]["id"]}',flush=True)
    uploads = state.setdefault('asset_uploads',{})
    raw_ref = subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip() if args.raw_images else None
    for path in PAGES:
        current = state['pages'][path.name]
        images = {}
        for match in LINK.finditer(path.read_text()):
            is_image, _, relative = match.groups()
            if not is_image or relative.startswith(('http://','https://')):
                continue
            source = (path.parent / relative).resolve()
            asset_key = str(source.relative_to(ROOT))
            digest = hashlib.sha256(source.read_bytes()).hexdigest()
            known = uploads.get(asset_key)
            if (not known or known['sha256'] != digest) and args.raw_images:
                known = {'sha256':digest,'url':f'https://raw.githubusercontent.com/hae02y/{repo}/{raw_ref}/{quote(asset_key, safe="/")}'}
                uploads[asset_key] = known
                save(state)
            if not known or known['sha256'] != digest:
                # For a revised image reuse its original file name only for a new page; a hash-prefixed filename avoids cached old content.
                with tempfile.TemporaryDirectory() as temporary:
                    upload_path = Path(temporary) / (f'{digest[:10]}-{source.name}' if known else source.name)
                    shutil.copyfile(source, upload_path)
                    result = call(args.cli,'pages','upload-image',current['id'],'--file',upload_path)
                known = {'sha256':digest, 'url':image_url(result)}
                uploads[asset_key] = known
                save(state)
                time.sleep(2.65)
            images[relative] = known['url']
        current['images'] = images
        content = render(path,state,repo_url)
        digest = hashlib.sha256(content.encode()).hexdigest()
        if current.get('sha256') != digest:
            with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',suffix='.md') as f:
                f.write(content)
                f.flush()
                call(args.cli,'pages','update',current['id'],'--subject',title(path),'--content-file',f.name,'--open-yn','Y')
            current['sha256'] = digest
        save(state)
        print(f'{path.name}: {current["id"]}',flush=True)
    live = call(args.cli,'books','get',state['book_id'])
    expected = [state['pages'][path.name]['id'] for path in PAGES]
    live_pages = sorted(live['pages'],key=lambda page:page['seq'])
    if [item['id'] for item in live_pages] != expected:
        raise RuntimeError('WikiDocs page tree differs from manuscript')
    for path,page in zip(PAGES,live_pages):
        if page['open_yn']!='Y' or page['subject']!=title(path) or page['content'].strip()!=render(path,state,repo_url).strip():
            raise RuntimeError(f'Published page differs: {path.name}')
    state['desired_book_title'] = title(ROOT/'README.md')
    state['observed_book_title'] = live.get('subject')
    state['book_title_update_status'] = 'verified' if state['observed_book_title'] == state['desired_book_title'] else 'pending_authenticated_book_settings'
    save(state)
    if state['book_title_update_status'] != 'verified':
        print('Book title metadata requires the authenticated book settings editor.', flush=True)
    print(f'Verified https://wikidocs.net/book/{state["book_id"]} ({len(PAGES)} pages)',flush=True)

if __name__ == '__main__':
    main()
