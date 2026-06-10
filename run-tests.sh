#!/bin/bash

echo "Running tests..."
echo ""

if [ ! -f .env.test ]; then
    echo "Creating .env.test for testing..."
    cp .env .env.test
    sed -i '' 's/cadastre_db/cadastre_db_test/g' .env.test
fi


pytest --cov=app --cov-report=html --cov-report=term-missing tests/

echo ""
echo "✓ Tests completed!"
echo "Coverage report: htmlcov/index.html"
