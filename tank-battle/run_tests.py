#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试运行脚本
运行所有单元测试和集成测试
"""
import unittest
import sys
import os

# 设置编码
os.environ['PYTHONIOENCODING'] = 'utf-8'

# 设置虚拟显示驱动
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def run_tests():
    """运行所有测试"""
    print("=" * 60)
    print("坦克大战 - 测试套件")
    print("Tank Battle - Test Suite")
    print("=" * 60)
    
    # 发现并运行所有测试
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # 加载测试模块
    test_modules = [
        'tests.test_settings',
        'tests.test_entities',
        'tests.test_systems',
        'tests.test_ui',
        'tests.test_integration',
    ]
    
    for module in test_modules:
        try:
            tests = loader.loadTestsFromName(module)
            suite.addTests(tests)
            print(f"[OK] 加载测试模块: {module}")
        except Exception as e:
            print(f"[FAIL] 加载失败: {module} - {e}")
    
    print("\n" + "-" * 60)
    print("开始运行测试...\n")
    
    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # 输出总结
    print("\n" + "=" * 60)
    print("测试总结 (Test Summary)")
    print("=" * 60)
    print(f"运行测试数 (Total): {result.testsRun}")
    print(f"成功 (Passed): {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"失败 (Failed): {len(result.failures)}")
    print(f"错误 (Errors): {len(result.errors)}")
    
    if result.failures:
        print("\n失败的测试 (Failed Tests):")
        for test, traceback in result.failures:
            print(f"  - {test}")
    
    if result.errors:
        print("\n错误的测试 (Error Tests):")
        for test, traceback in result.errors:
            print(f"  - {test}")
    
    # 最终状态
    print("\n" + "=" * 60)
    if result.wasSuccessful():
        print("所有测试通过! (All tests passed!)")
        print("=" * 60)
        return 0
    else:
        print("存在测试失败! (Some tests failed!)")
        print("=" * 60)
        return 1


if __name__ == '__main__':
    sys.exit(run_tests())
