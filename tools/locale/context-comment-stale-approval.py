"""找出源文、译文均未改而语境备注改变的已审译稿。"""

import argparse
import json
from pathlib import Path

FORMAT = "JSON 对象含 before、after，两者都按键映射到条目；条目含 source、target、context、status。新旧状态都是 approved 才提示。"

def check(data):
    a,b=data['before'],data['after']; result=[]
    for k in sorted(a.keys() & b.keys()):
        x,y=a[k],b[k]
        if x['status']==y['status']=='approved' and x['source']==y['source'] and x['target']==y['target'] and x['context'].strip()!=y['context'].strip(): result.append({'键':k,'需重新审阅':'语境备注变化'})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, epilog=FORMAT)
    parser.add_argument('input', type=Path, help='本地 UTF-8 JSON 输入文件')
    args = parser.parse_args()
    try:
        def unique(pairs):
            result = {}
            for k, v in pairs:
                if k in result:
                    raise ValueError(f'重复字段：{k}')
                result[k] = v
            return result
        data = json.loads(args.input.read_text(encoding='utf-8-sig'), object_pairs_hook=unique)
        result = check(data)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as error:
        parser.exit(2, f'输入错误：{error}\n')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
