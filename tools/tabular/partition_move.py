"""找出主键及业务字段均未改变、只从一个交付分区移到另一个分区的记录。"""
from _core import run


def audit(before, after, partition):
    return [{"键": k, "原分区": before[k][partition], "新分区": after[k][partition]}
            for k in sorted(before.keys() & after.keys())
            if before[k][partition] != after[k][partition]
            and {c:v for c,v in before[k].items() if c != partition}
                == {c:v for c,v in after[k].items() if c != partition}]


if __name__ == "__main__":
    run(__doc__, audit, [("partition", "交付文件名或目录分区列")])
