"""Provisioning gates and integrity verification without network access or model mutation."""
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from .model_asset import prepare_model,valid

class ModelAssetTests(unittest.TestCase):
    def test_approval_https_and_existing_corruption_fail_closed(self):
        with tempfile.TemporaryDirectory() as folder,patch.dict(os.environ,{},clear=True):
            with self.assertRaisesRegex(RuntimeError,'approval'):prepare_model(folder)
            os.environ['SAFESITE_MODEL_HOSTING_APPROVED']='yes'
            os.environ['SAFESITE_MODEL_URL']='http://invalid.test/model.pt'
            with self.assertRaisesRegex(RuntimeError,'HTTPS'):prepare_model(folder)
            model=Path(folder)/'models/safesite_v1.pt';model.write_bytes(b'invalid')
            with self.assertRaisesRegex(RuntimeError,'refusing replacement'):prepare_model(folder)
            self.assertEqual(model.read_bytes(),b'invalid')
    def test_exact_existing_copy_reused_without_download(self):
        original=Path(__file__).resolve().parents[1]/'safesite_v1.pt'
        with tempfile.TemporaryDirectory() as folder,patch.dict(os.environ,{'SAFESITE_MODEL_HOSTING_APPROVED':'yes'},clear=True):
            model=Path(folder)/'models/safesite_v1.pt';model.parent.mkdir();shutil.copy2(original,model)
            with patch('urllib.request.build_opener',side_effect=AssertionError('No network expected')):
                self.assertTrue(valid(model));self.assertEqual(prepare_model(folder),model)

if __name__=='__main__':unittest.main()
