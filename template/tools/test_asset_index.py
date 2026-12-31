import tempfile, unittest
from pathlib import Path
from asset_index import make
class TestIndex(unittest.TestCase):
    def test_build_relocate_tamper(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td); (p/"a").mkdir();(p/"b").mkdir()
            for r in ("a","b"): (p/r/"file.bin").write_bytes(b"data")
            spec={"project_id":"P","requirement_id":"REQ","index_revision":"R1","roots":{"media":{"hint":"portable"}},"assets":[{
                "asset_id":"video","asset_version":"V1","root_id":"media","relative_path":"file.bin",
                "kind":"video","workflow_node":"render","source":"explicit","status":"candidate"}]}
            result=make(spec,{"media":p/"a"})
            self.assertEqual(result,make(result,{"media":p/"b"},True))
            (p/"b"/"file.bin").write_bytes(b"changed")
            with self.assertRaises(ValueError): make(result,{"media":p/"b"},True)
    def test_unsafe_path_and_link_and_duplicate(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td);(p/"file").write_text("x");(p/"link").symlink_to(p/"file")
            e={"asset_id":"a","asset_version":"1","root_id":"r","relative_path":"file","kind":"file","workflow_node":"x","source":"s","status":"candidate"}
            spec={"project_id":"P","requirement_id":"Q","index_revision":"R","roots":{"r":{}},"assets":[e]}
            for path in ("../file","/file","link"):
                with self.assertRaises(ValueError): make({**spec,"assets":[{**e,"relative_path":path}]},{"r":p})
            with self.assertRaises(ValueError): make({**spec,"assets":[e,e]},{"r":p})
if __name__=="__main__": unittest.main()
