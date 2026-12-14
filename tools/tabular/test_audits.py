"""逐工具核对预警样例与无变化对照。"""
from importlib import import_module
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


def rt(**rows):
    return {k: dict(v=v) if isinstance(v,str) else v for k,v in rows.items()}


class Audits(unittest.TestCase):
    def test_behavior(self):
        with tempfile.TemporaryDirectory() as root:
            middle = Path(root, "middle.csv")
            middle.write_text("id,stable\nz,z1\n", encoding="utf-8")
            examples = {
                "pair_swap": (rt(a="x",b="y"),rt(a="y",b="x"),["v"],[["a","b"]]),
                "label_reuse": (rt(a="x"),rt(b="x"),["v"],[{"标签":"x","旧归属":"a","新归属":"b"}]),
                "partition_move": (rt(a=dict(v="x",w="value")),rt(a=dict(v="y",w="value")),["v"],
                                   [{"键":"a","原分区":"x","新分区":"y"}]),
                "sentinel_takeover": (rt(a="real",b=""),rt(a="NA",b="NA"),["v","NA"],["a"]),
                "normalized_split": (rt(a="é",b="é"),rt(a="e\u0301",b="é"),["v"],["é"]),
                "identifier_collapse": (rt(a="123456789",b="123456788"),rt(a="1.23457e8",b="1.23457e8"),["v"],["1.23457e8"]),
                "unit_scale_drift": (rt(a="1",b="2"),rt(a="100",b="200"),["v","100"],["a","b"]),
                "cross_release_payload_clone": (rt(a="sig"),rt(z="sig"),["v"],["z"]),
                "implied_label_fill": (rt(a="g",b=""),rt(a="g",b="g"),["v"],["b"]),
                "stable_date_flip": (rt(a="2025-05-04"),rt(a="2025-04-05"),["v"],["a"]),
                "retired_id_in_label": (rt(a="x",b="old"),rt(b="a"),["v"],["b"]),
                "reused_key_after_gap": (rt(a="old",z="x"),rt(a="new",z="y"),["v",str(middle),"id"],["a"]),
                "unchanged_token_locale": (rt(a="1,234",b="1"),rt(a="1,234",b="1"),["v"],["a"]),
                "all_zero_to_blank": (rt(a="0",b="1"),rt(a="",b="1"),["v"],["a"]),
                "pair_dependency_break": (rt(a=dict(g="a",v="x"),b=dict(g="a",v="x")),
                                          rt(a=dict(g="a",v="y"),b=dict(g="a",v="x")),["g","v"],["a"]),
                "run_boundary_swap": (rt(a="g",b="g"),rt(b="g",a="g"),["v"],["g"]),
                "compensated_offset": (rt(a=dict(g="g",v="5"),b=dict(g="g",v="2")),
                                       rt(a=dict(g="g",v="4"),b=dict(g="g",v="3")),["g","v"],["g"]),
                "split_boundary_crossing": (rt(a=dict(x="a|b",y="c")),rt(a=dict(x="a",y="b|c")),
                                            ["x","y","|"],["a"]),
            }
            for name,(a,b,args,expected) in examples.items():
                with self.subTest(tool=name):
                    fn = import_module(name).audit
                    self.assertEqual(fn(a,b,*args),expected)
                    self.assertEqual(fn({}, {}, *args), [])
                    self.assertEqual(fn(a,a,*args), expected if name=="unchanged_token_locale" else [])
                    old,new=Path(root,"old.csv"),Path(root,"new.csv")
                    columns=list(next(iter(a.values())))
                    for path,rows in [(old,a),(new,b)]:
                        with path.open("w",newline="",encoding="utf-8") as f:
                            writer=csv.DictWriter(f,fieldnames=["id",*columns])
                            writer.writeheader()
                            for key,row in rows.items():
                                writer.writerow({"id":key,**row})
                    proc=subprocess.run([sys.executable,str(Path(__file__).with_name(name+".py")),
                                         str(old),str(new),"id",*args],capture_output=True,text=True)
                    self.assertEqual(proc.returncode,0,proc.stderr)
                    self.assertEqual(json.loads(proc.stdout),expected)

    def test_bad_input(self):
        with tempfile.TemporaryDirectory() as root:
            bad=Path(root,"bad.csv")
            bad.write_text("id,v\na,x\na,y\n",encoding="utf-8")
            p=subprocess.run([sys.executable,str(Path(__file__).with_name("pair_swap.py")),
                              str(bad),str(bad),"id","v"],capture_output=True,text=True)
            self.assertEqual(p.returncode,2)
            self.assertIn("重复",p.stderr)


if __name__ == "__main__":
    unittest.main()
