#!/usr/bin/env python3
"""
check-test-results.py
Parses PromptFoo test results and provides summary statistics.
Used for CI/CD to determine pass/fail status.
"""

import json
import sys
from pathlib import Path
from typing import Dict, List, Tuple


def parse_promptfoo_results(result_file: Path) -> Dict:
    """Parse a PromptFoo eval-results.json file."""
    if not result_file.exists():
        return {
            'suite': result_file.parent.parent.name,
            'exists': False,
            'pass_count': 0,
            'fail_count': 0,
            'total_count': 0,
            'pass_rate': 0.0
        }

    with open(result_file, 'r') as f:
        data = json.load(f)

    # PromptFoo result structure may vary, handle different formats
    stats = data.get('stats', {})
    results = data.get('results', [])

    # Count passes and failures
    pass_count = 0
    fail_count = 0

    for result in results:
        # Check if test passed
        success = result.get('success', False)
        if success:
            pass_count += 1
        else:
            fail_count += 1

    total_count = pass_count + fail_count
    pass_rate = (pass_count / total_count * 100) if total_count > 0 else 0.0

    return {
        'suite': result_file.parent.parent.name,
        'exists': True,
        'pass_count': pass_count,
        'fail_count': fail_count,
        'total_count': total_count,
        'pass_rate': pass_rate
    }


def check_all_results(base_path: Path) -> Tuple[List[Dict], bool]:
    """Check all test suite results."""
    suites = [
        'candidate-profile',
        'job-req-match',
        'cv-summary',
        'job-req-validation'
    ]

    results = []
    all_passed = True

    for suite in suites:
        result_file = base_path / 'promptfoo' / suite / 'output' / 'eval-results.json'
        suite_result = parse_promptfoo_results(result_file)
        results.append(suite_result)

        if not suite_result['exists']:
            all_passed = False
            print(f"⚠️  Warning: Results not found for {suite}")
        elif suite_result['fail_count'] > 0:
            all_passed = False

    return results, all_passed


def print_summary(results: List[Dict], all_passed: bool):
    """Print formatted summary of test results."""
    print("=" * 80)
    print("BlindCV Quality Gates - Test Results Summary")
    print("=" * 80)
    print()

    total_pass = 0
    total_fail = 0
    total_tests = 0

    for suite_result in results:
        suite = suite_result['suite']

        if not suite_result['exists']:
            print(f"❌ {suite:25s} - Results not found")
            continue

        pass_count = suite_result['pass_count']
        fail_count = suite_result['fail_count']
        total = suite_result['total_count']
        pass_rate = suite_result['pass_rate']

        total_pass += pass_count
        total_fail += fail_count
        total_tests += total

        status = "✅" if fail_count == 0 else "❌"
        print(f"{status} {suite:25s} - {pass_count}/{total} passed ({pass_rate:.1f}%)")

    print()
    print("-" * 80)

    overall_pass_rate = (total_pass / total_tests * 100) if total_tests > 0 else 0.0

    print(f"Overall: {total_pass}/{total_tests} tests passed ({overall_pass_rate:.1f}%)")
    print(f"  ✅ Passed: {total_pass}")
    print(f"  ❌ Failed: {total_fail}")
    print()

    if all_passed:
        print("🎉 All tests passed!")
        print()
        return 0
    else:
        print("⚠️  Some tests failed")
        print()
        print("Next steps:")
        print("  1. Review failed tests in promptfoo/*/output/eval-results.json")
        print("  2. Run 'promptfoo view' to see interactive results")
        print("  3. Fix prompts or test assertions as needed")
        print()
        return 1


def main():
    """Main entry point."""
    # Determine base path (repo root)
    script_path = Path(__file__).resolve()
    base_path = script_path.parent.parent

    print(f"Checking test results in: {base_path}")
    print()

    # Parse all results
    results, all_passed = check_all_results(base_path)

    # Print summary and exit with appropriate code
    exit_code = print_summary(results, all_passed)
    sys.exit(exit_code)


if __name__ == '__main__':
    main()
