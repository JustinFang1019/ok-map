#!/usr/bin/env python3
"""檢查 official.json 的格式。改完一定要跑：python3 check.py（全部通過才可以 commit）"""
import json, re, sys

off = json.load(open('official.json', encoding='utf-8'))
ids = json.load(open('ids.json', encoding='utf-8'))
errs = []
if not re.fullmatch(r'\d{4}-\d\d-\d\d \d\d:\d\d', off.get('updated', '')):
    errs.append('updated 要是 YYYY-MM-DD HH:MM')
T = r'\d\d:\d\d'
for park, p in off.get('parks', {}).items():
    if park not in ids:
        errs.append(f'不認得的園區 {park}'); continue
    days = p.get('days', {})
    for date, e in days.items():
        where = f'{park} {date}'
        if not re.fullmatch(r'\d{4}-\d\d-\d\d', date): errs.append(f'{where}: 日期格式不對')
        if e.get('base') and e['base'] not in days: errs.append(f'{where}: base 指到不存在的日期')
        if e.get('provisional') and not e.get('base'): errs.append(f'{where}: provisional 一定要有 base')
        if not e.get('src'): errs.append(f'{where}: 少了 src（資料來源）')
        for z, h in e.get('hours', {}).items():
            if z not in ids[park]['zones']: errs.append(f'{where}: 沒有分區 {z}')
            if not re.fullmatch(rf'{T}–{T}', h): errs.append(f'{where}: 分區 {z} 的時間要寫成 10:00–20:00（中間是 – ）：{h}')
        for poi, c in e.get('closed', {}).items():
            if poi not in ids[park]['pois']: errs.append(f'{where}: 沒有景點 {poi}')
            if not isinstance(c, str): errs.append(f'{where}: closed.{poi} 要是文字')
        for poi, lst in e.get('times', {}).items():
            if poi not in ids[park]['pois']: errs.append(f'{where}: 沒有景點 {poi}')
            if not isinstance(lst, list): errs.append(f'{where}: times.{poi} 要是陣列'); continue
            for item in lst:
                if not (isinstance(item, list) and len(item) == 2 and item[0] and isinstance(item[1], str)):
                    errs.append(f'{where}: times.{poi} 每筆要是 [名稱, 時間]'); continue
                if not re.fullmatch(rf'{T}([ –]{T})*', item[1]):
                    errs.append(f'{where}: {poi}「{item[0]}」時間格式不對：{item[1]}（多場用空格分開，區間用 – ）')
                for a, b in zip(re.findall(T, item[1]), re.findall(T, item[1])[1:]):
                    if '–' not in item[1] and a >= b and b != '00:00': errs.append(f'{where}: {poi}「{item[0]}」場次沒有由早到晚：{item[1]}')
if errs:
    print('\n'.join('✗ ' + x for x in errs)); sys.exit(1)
print('✓ official.json 格式正確，版本', off['updated'])
