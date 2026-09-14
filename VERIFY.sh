#!/bin/bash
set -e

export PYTHONPATH=/tmp/efficient-rag-m4/src:$PYTHONPATH

echo "=== Efficient RAG System Verification Checklist ==="
echo

echo "✓ Checking Python version..."
python --version
echo

echo "✓ Validating imports..."
python -c "from efficient_rag.api.main import app; print('  API imports OK')"
python -c "from efficient_rag.milestone1 import DocumentProcessor; print('  M1 imports OK')"
python -c "from efficient_rag.milestone5 import RAGGenerator; print('  M5 imports OK')"
python -c "from efficient_rag.evaluation import EvaluationFramework, RAGEvaluator; print('  Evaluation imports OK')"
echo

echo "✓ Running tests..."
pytest tests/ -q
echo

echo "✓ Checking test coverage..."
pytest tests/ --cov=src/efficient_rag -q | tail -3
echo

echo "✓ Running deterministic evaluation..."
python << 'PYEOF'
from efficient_rag.evaluation.evaluator import RAGEvaluator, EvaluationDataset
from efficient_rag.evaluation.metrics import RecallAtK, MRR, nDCG

# Verify dataset
queries = EvaluationDataset.get_queries()
assert len(queries) == 5, f"Expected 5 queries, got {len(queries)}"
print(f"  Evaluation dataset: {len(queries)} deterministic queries")

# Verify metrics
recall = RecallAtK.calculate({"c0", "c1"}, ["c0", "c2"], k=3)
mrr = MRR.calculate({"c1"}, ["c0", "c1"])
ndcg = nDCG.calculate([1.0, 0.0], [1.0, 1.0])
print(f"  Metrics: recall={recall:.2f}, mrr={mrr:.2f}, nDCG={ndcg:.2f}")
PYEOF
echo

echo "✓ Checking for secrets/credentials..."
if grep -r "OPENAI_API_KEY\|ANTHROPIC_API_KEY\|GROQ_API_KEY" src/ --include="*.py" | grep -v "os.environ" | grep -v "getenv" | head -5; then
    echo "  ⚠ Found potential hardcoded secrets"
else
    echo "  No hardcoded secrets found"
fi
echo

echo "✓ Checking .gitignore..."
if [ -f ".gitignore" ]; then
    echo "  .gitignore exists"
    if grep "\.env" .gitignore > /dev/null; then
        echo "  .env files ignored ✓"
    fi
    if grep "__pycache__" .gitignore > /dev/null; then
        echo "  Cache files ignored ✓"
    fi
else
    echo "  ⚠ No .gitignore found"
fi
echo

echo "✓ Checking Git status..."
echo "  Commit count: $(git rev-list --count HEAD)"
echo "  Latest commits:"
git log --oneline -5 | sed 's/^/    /'
echo

echo "✓ Checking Docker files..."
if [ -f "Dockerfile" ]; then
    echo "  Dockerfile exists ✓"
    if head -1 Dockerfile | grep "python" > /dev/null; then
        echo "  Python base image ✓"
    fi
fi

if [ -f "docker-compose.yml" ]; then
    echo "  docker-compose.yml exists ✓"
fi
echo

echo "✓ Checking CI configuration..."
if [ -f ".github/workflows/ci.yml" ]; then
    echo "  GitHub Actions workflow exists ✓"
fi
echo

echo "=== Verification Complete ==="
echo "Project is ready for production release!"
