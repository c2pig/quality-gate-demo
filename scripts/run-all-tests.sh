#!/bin/bash

# run-all-tests.sh
# Runs all PromptFoo test suites for BlindCV Quality Gates

set -e  # Exit on error

echo "=========================================="
echo "BlindCV Quality Gates - Running All Tests"
echo "=========================================="
echo ""

# Color codes for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if promptfoo is installed
if ! command -v promptfoo &> /dev/null
then
    echo -e "${RED}Error: promptfoo is not installed${NC}"
    echo "Please install it with: npm install -g promptfoo"
    exit 1
fi

# Check AWS credentials
if [ -z "$AWS_ACCESS_KEY_ID" ] || [ -z "$AWS_SECRET_ACCESS_KEY" ]; then
    echo -e "${YELLOW}Warning: AWS credentials not found in environment${NC}"
    echo "Make sure AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY are set"
    echo "Or AWS CLI is configured with 'aws configure'"
    echo ""
fi

# Track overall success
OVERALL_SUCCESS=true

# Test Suite 1: Candidate Profile
echo -e "${YELLOW}[1/4] Running Candidate Profile Tests...${NC}"
cd promptfoo/candidate-profile
if promptfoo eval; then
    echo -e "${GREEN}✓ Candidate Profile tests completed${NC}"
else
    echo -e "${RED}✗ Candidate Profile tests failed${NC}"
    OVERALL_SUCCESS=false
fi
cd ../..
echo ""

# Test Suite 2: Job Requirement Match
echo -e "${YELLOW}[2/4] Running Job Requirement Match Tests...${NC}"
cd promptfoo/job-req-match
if promptfoo eval; then
    echo -e "${GREEN}✓ Job Requirement Match tests completed${NC}"
else
    echo -e "${RED}✗ Job Requirement Match tests failed${NC}"
    OVERALL_SUCCESS=false
fi
cd ../..
echo ""

# Test Suite 3: CV Summary & Rating
echo -e "${YELLOW}[3/4] Running CV Summary Tests...${NC}"
cd promptfoo/cv-summary
if promptfoo eval; then
    echo -e "${GREEN}✓ CV Summary tests completed${NC}"
else
    echo -e "${RED}✗ CV Summary tests failed${NC}"
    OVERALL_SUCCESS=false
fi
cd ../..
echo ""

# Test Suite 4: Job Requirement Validation
echo -e "${YELLOW}[4/4] Running Job Requirement Validation Tests...${NC}"
cd promptfoo/job-req-validation
if promptfoo eval; then
    echo -e "${GREEN}✓ Job Requirement Validation tests completed${NC}"
else
    echo -e "${RED}✗ Job Requirement Validation tests failed${NC}"
    OVERALL_SUCCESS=false
fi
cd ../..
echo ""

# Summary
echo "=========================================="
echo "Test Summary"
echo "=========================================="

if [ "$OVERALL_SUCCESS" = true ]; then
    echo -e "${GREEN}✓ All test suites completed successfully!${NC}"
    echo ""
    echo "View detailed results:"
    echo "  - Candidate Profile: promptfoo/candidate-profile/output/eval-results.json"
    echo "  - Job Req Match: promptfoo/job-req-match/output/eval-results.json"
    echo "  - CV Summary: promptfoo/cv-summary/output/eval-results.json"
    echo "  - Job Req Validation: promptfoo/job-req-validation/output/eval-results.json"
    echo ""
    echo "To view interactive results, run: promptfoo view"
    exit 0
else
    echo -e "${RED}✗ Some test suites failed${NC}"
    echo ""
    echo "Check the output above for details"
    echo "Or view detailed results in promptfoo/*/output/eval-results.json"
    exit 1
fi
