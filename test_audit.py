import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import audit


HEADER = (
    '| # | Eklenti | Kaynak | Site (domain) | v | Kaynak Tarih | '
    'Bizim Tarih | Seçim | Not |\n'
    '|---|---|---|---|---|---|---|---|---|'
)


def row(number, name, repo, selection):
    return (
        f'| {number} | {name} | [{repo}](https://github.com/{repo}) | '
        f'[old.example](https://old.example) | 1 | 2026-01-01 | '
        f'2026-01-01 | {selection} | |'
    )


def flip():
    old_url = 'https://raw.githubusercontent.com/old/repo/builds/Example.cs3'
    new_url = 'https://raw.githubusercontent.com/new/repo/builds/Example.cs3'
    item = {
        'internalName': 'Example',
        'version': 3,
        'url': new_url,
        'iconUrl': 'https://icons.example/icon.png?domain=https%3A%2F%2Fnew.example',
    }
    return {'internalName': 'Example'}, 'new/repo', item, '2026-12-09', old_url


class RewriteFlipRowsTests(unittest.TestCase):
    def rewrite(self, content, applied):
        with tempfile.TemporaryDirectory() as temp_dir:
            depo_path = Path(temp_dir) / 'DEPO-BILGILERI.md'
            depo_path.write_text(content, encoding='utf-8')
            with patch.object(audit, 'DEPO_PATH', str(depo_path)):
                changed = audit.rewrite_flip_rows([applied])
            return changed, depo_path.read_text(encoding='utf-8')

    def test_existing_target_row_preserves_old_candidate(self):
        old = row(1, 'Example', 'old/repo', 'Aktif')
        target = row(2, 'Example', 'new/repo', 'Duplicate')
        applied = flip()

        changed, result = self.rewrite(f'{HEADER}\n{old}\n{target}\n', applied)

        self.assertEqual(changed, 1)
        self.assertIn(old, result)
        self.assertIn(
            '| 2 | Example | [new/repo](https://github.com/new/repo) | '
            '[new.example](https://new.example) | 3 | 2026-12-09 | '
            '2026-12-09 | Aktif |  |',
            result,
        )

    def test_missing_target_row_reuses_old_candidate(self):
        old = row(1, 'Example', 'old/repo', 'Aktif')
        applied = flip()

        changed, result = self.rewrite(f'{HEADER}\n{old}\n', applied)

        self.assertEqual(changed, 1)
        self.assertIn(
            '| 1 | Example | [new/repo](https://github.com/new/repo) | '
            '[new.example](https://new.example) | 3 | 2026-12-09 | '
            '2026-12-09 | Aktif |  |',
            result,
        )


if __name__ == '__main__':
    unittest.main()
