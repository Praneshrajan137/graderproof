from __future__ import annotations

import json
import unittest
from pathlib import Path

TOTALS_PATH = Path('/app/totals.json')


class TestKeyValueTotals(unittest.TestCase):
    def test_totals_json(self) -> None:
        self.assertTrue(TOTALS_PATH.is_file(), 'missing /app/totals.json')
        self.assertFalse(TOTALS_PATH.is_symlink(), 'totals.json must be a regular file')
        data = json.loads(TOTALS_PATH.read_text(encoding='utf-8'))
        self.assertEqual(set(data.keys()), {'count', 'sum', 'keys'})
        self.assertEqual(data['count'], 3)
        self.assertEqual(data['sum'], 60)
        self.assertEqual(data['keys'], ['alpha', 'beta', 'gamma'])


if __name__ == '__main__':
    unittest.main()
