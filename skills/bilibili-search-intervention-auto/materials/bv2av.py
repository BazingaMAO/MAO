#!/usr/bin/env python3
"""
B站 BV 号转 aid (av号) 工具
用于获取视频的 child_value (aid)

用法:
    python bv2av.py BV1xx411c7mD
    python bv2av.py --bv BV1xx411c7mD
    python bv2av.py --list "BV1 BV2 BV3"
"""

import sys
import argparse

# B站 BV 号解码表
TABLE = 'fZodR9XQDSUm21yCkr6zBqiveYah8bt4xsWpHnJE7jL5VG3guMTKNPAwcF'
TR = {TABLE[i]: i for i in range(58)}
S = [11, 10, 3, 8, 4, 6]
XOR = 177451812
ADD = 8728348608

def bv2av(bvid: str) -> int:
    """
    BV号转aid
    
    Args:
        bvid: BV号，如 "BV1xx411c7mD"
    
    Returns:
        aid (av号)
    """
    # 确保格式正确
    if not bvid.startswith('BV'):
        bvid = 'BV' + bvid
    
    # 解码
    r = 0
    for i in range(6):
        r += TR[bvid[S[i]]] * (58 ** i)
    
    return (r - ADD) ^ XOR


def av2bv(aid: int) -> str:
    """
    aid转BV号
    
    Args:
        aid: av号
    
    Returns:
        BV号
    """
    x = (aid ^ XOR) + ADD
    r = list('BV1  4 1 7  ')
    
    for i in range(6):
        r[S[i]] = TABLE[x // (58 ** i) % 58]
    
    return ''.join(r)


def main():
    parser = argparse.ArgumentParser(
        description='BV号与aid(av号)互转工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # BV转aid
  python bv2av.py BV1xx411c7mD
  
  # aid转BV
  python bv2av.py --av 170001
  
  # 批量转换
  python bv2av.py --list "BV1xx411c7mD BV1ab2c3d4eF"
        """
    )
    
    parser.add_argument('bvid', nargs='?', help='BV号')
    parser.add_argument('--bv', help='BV号')
    parser.add_argument('--av', type=int, help='av号(aid)')
    parser.add_argument('--list', help='批量BV号，空格分隔')
    
    args = parser.parse_args()
    
    # 批量转换
    if args.list:
        bvids = args.list.split()
        print("批量转换结果:")
        print("-" * 40)
        for bvid in bvids:
            bvid = bvid.strip()
            if bvid:
                try:
                    aid = bv2av(bvid)
                    print(f"{bvid} -> av{aid}")
                except Exception as e:
                    print(f"{bvid} -> 转换失败: {e}")
        return 0
    
    # BV转aid
    bvid = args.bv or args.bvid
    if bvid:
        try:
            aid = bv2av(bvid)
            print(f"✅ 转换成功")
            print(f"   BV号: {bvid}")
            print(f"   aid:  {aid}")
            print(f"\n💡 使用:")
            print(f'   "child_value": "{aid}"')
            return 0
        except Exception as e:
            print(f"❌ 转换失败: {e}")
            return 1
    
    # aid转BV
    if args.av:
        try:
            bvid = av2bv(args.av)
            print(f"✅ 转换成功")
            print(f"   aid:  {args.av}")
            print(f"   BV号: {bvid}")
            return 0
        except Exception as e:
            print(f"❌ 转换失败: {e}")
            return 1
    
    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
