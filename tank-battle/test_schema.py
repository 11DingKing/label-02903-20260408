
import unittest
import json
import os
import shutil
from src.systems.level import LevelManager

class TestLevelSchema(unittest.TestCase):
    def setUp(self):
        # Backup original levels.json
        self.original_path = os.path.join('data', 'levels.json')
        self.backup_path = os.path.join('data', 'levels.json.bak')
        if os.path.exists(self.original_path):
            shutil.copy(self.original_path, self.backup_path)
            
    def tearDown(self):
        # Restore original
        if os.path.exists(self.backup_path):
            shutil.move(self.backup_path, self.original_path)

    def test_missing_map_key(self):
        # Create invalid json
        invalid_data = {
            "levels": [
                {
                    "name": "Bad Level",
                    "enemies": []
                    # Missing 'map' key
                }
            ]
        }
        with open(self.original_path, 'w') as f:
            json.dump(invalid_data, f)
            
        manager = LevelManager()
        # This should ideally not crash, or raise a specific custom error, 
        # but based on code it will raise KeyError
        try:
            manager.load_level(0)
            print("\n[TEST RESULT] No crash on missing key")
        except KeyError:
            print("\n[TEST RESULT] Crashed with KeyError as expected")
        except Exception as e:
            print(f"\n[TEST RESULT] Crashed with {type(e).__name__}: {e}")

if __name__ == '__main__':
    unittest.main()
