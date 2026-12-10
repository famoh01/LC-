#!/usr/bin/env python3
"""Summarize a Process Monitor CSV export: which paths the game failed to open.

Process Monitor CSV keeps the first five lines of header material before the
real column header, so the reader is tolerant. Only file-system events coming
from the game executable are kept.
"""
import csv
import sys
from collections import Counter


FAIL = {'NAME NOT FOUND', 'PATH NOT FOUND', 'NO SUCH FILE', 'NOT FOUND'}
WRITE_OPS = ('WriteFile', 'SetBasicInformationFile', 'SetEndOfFileInformationFile',
             'SetAllocationInformationFile', 'SetRenameInformationFile',
             'SetDispositionInformationFile')


def main():
    source, target = sys.argv[1], sys.argv[2]
    failures = Counter()
    writes = Counter()
    processes = Counter()
    header = None
    with open(source, encoding='utf-8-sig', errors='replace', newline='') as handle:
        rows = csv.reader(handle)
        for row in rows:
            if header is None:
                if 'Process Name' in row and 'Path' in row and 'Result' in row:
                    header = {name: index for index, name in enumerate(row)}
                continue
            if len(row) <= max(header.values()):
                continue
            name = row[header['Process Name']]
            path = row[header['Path']]
            result = row[header['Result']]
            operation = row[header['Operation']] if 'Operation' in header else ''
            if not name.lower().startswith('nksp'):
                continue
            processes[name] += 1
            if result in FAIL:
                failures[(operation, path)] += 1
            elif operation in WRITE_OPS and result == 'SUCCESS':
                writes[path] += 1
    lines = [f'PROCESS_EVENTS {sum(processes.values())} names={dict(processes)}',
             f'FAILED_PATHS {len(failures)}',
             f'WRITTEN_PATHS {len(writes)}']
    for (operation, path), count in failures.most_common(220):
        lines.append(f'MISSING {path} ({operation} x{count})')
    for path, count in writes.most_common(20):
        lines.append(f'WROTE {path} x{count}')
    if not failures:
        lines.append('NO_FAILED_OPENS the client never asked for a file that was absent')
    with open(target, 'w', encoding='utf-8') as out:
        out.write('\n'.join(lines) + '\n')
    print('\n'.join(lines[:5]))


if __name__ == '__main__':
    main()
