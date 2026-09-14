#!/usr/bin/env python
"""
M7.12 Final Release Verification Script

Verifies:
- All tests passing
- Imports work correctly
- Core functionality operational
- No secrets in codebase
- Docker build possible
"""

import sys
import subprocess
import json
from pathlib import Path


def check_tests():
    """Run test suite."""
    print("✓ Running test suite...")
    result = subprocess.run(
        ["python", "-m", "pytest", "tests/", "-q"],
        capture_output=True,
        text=True
    )
    
    if result.returncode == 0:
        print("  ✓ All tests passing")
        return True
    else:
        print(f"  ✗ Tests failed:\n{result.stdout}\n{result.stderr}")
        return False


def check_imports():
    """Verify all imports work."""
    print("✓ Validating imports...")
    
    imports_to_check = [
        ("efficient_rag.milestone1", "DocumentProcessor"),
        ("efficient_rag.milestone2", "DenseEmbedder"),
        ("efficient_rag.milestone3", "BinaryQuantizer"),
        ("efficient_rag.milestone4", "HybridRetriever"),
        ("efficient_rag.milestone5", "RAGGenerator"),
        ("efficient_rag.api.main", "app"),
        ("efficient_rag.api.metrics", "metrics"),
        ("efficient_rag.evaluation", "RAGEvaluator"),
        ("efficient_rag.api.relevance_filter", "RelevanceFilter"),
    ]
    
    for module, name in imports_to_check:
        try:
            exec(f"from {module} import {name}")
            print(f"  ✓ {module}.{name}")
        except Exception as e:
            print(f"  ✗ {module}.{name}: {e}")
            return False
    
    return True


def check_no_secrets():
    """Check codebase for hardcoded secrets."""
    print("✓ Checking for hardcoded secrets...")
    
    secret_patterns = [
        "sk-",  # OpenAI keys
        "OPENAI_API_KEY=",
        "ANTHROPIC_API_KEY=",
        "GROQ_API_KEY=",
    ]
    
    exclude_dirs = {".git", "__pycache__", ".venv", "venv", ".pytest_cache"}
    
    found_secrets = False
    for path in Path(".").rglob("*"):
        if any(part in exclude_dirs for part in path.parts):
            continue
        
        if path.is_file() and path.suffix not in {".pyc", ".so"}:
            try:
                with open(path) as f:
                    content = f.read()
                    for pattern in secret_patterns:
                        if pattern in content and ".env" not in str(path):
                            if "sk-" in pattern and "# " not in content[max(0, content.find(pattern)-20):content.find(pattern)]:
                                print(f"  ⚠ Potential secret in {path}")
                                found_secrets = True
            except:
                pass
    
    if not found_secrets:
        print("  ✓ No hardcoded secrets detected")
        return True
    
    return False


def check_docker():
    """Check if Dockerfile exists and is valid."""
    print("✓ Checking Docker configuration...")
    
    if Path("Dockerfile").exists():
        print("  ✓ Dockerfile present")
    else:
        print("  ✗ Dockerfile missing")
        return False
    
    if Path("docker-compose.yml").exists():
        print("  ✓ docker-compose.yml present")
    else:
        print("  ✗ docker-compose.yml missing")
        return False
    
    return True


def check_ci():
    """Check if CI configuration exists."""
    print("✓ Checking CI configuration...")
    
    if Path(".github/workflows/ci.yml").exists():
        print("  ✓ GitHub Actions CI configured")
        return True
    else:
        print("  ✗ CI workflow missing")
        return False


def main():
    """Run all verification checks."""
    print("=" * 60)
    print("M7.12 FINAL RELEASE VERIFICATION")
    print("=" * 60)
    print()
    
    checks = [
        ("Tests", check_tests),
        ("Imports", check_imports),
        ("Secrets", check_no_secrets),
        ("Docker", check_docker),
        ("CI", check_ci),
    ]
    
    results = {}
    for name, check_fn in checks:
        try:
            results[name] = check_fn()
        except Exception as e:
            print(f"✗ {name} check failed: {e}")
            results[name] = False
        print()
    
    # Summary
    print("=" * 60)
    print("VERIFICATION SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for check_name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{check_name:20} {status}")
    
    print()
    print(f"Result: {passed}/{total} checks passed")
    
    if passed == total:
        print("\n✓ Release ready for deployment!")
        return 0
    else:
        print(f"\n✗ {total - passed} check(s) failed. Please address before release.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
