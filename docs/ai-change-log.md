# AI Change Loop Log

## Project
Smart Canteen – Stock-Aware Food Ordering System

## AI Tool Used
ChatGPT

## Purpose
AI was used to assist with test generation, test review, debugging,
and implementation of feature changes.

---

## Session 1 – Test Suite Generation

### Objective
Generate automated tests for the core order functionality.

### Prompt
[To be added]

### AI Output
[To be added]

### Tests Added
[To be added]

### Test Result
[To be added]

---

## Session 2 – Deliberate Failure

### Objective

Verify that the automated test suite can detect a regression
in the stock validation logic.

### Defect Introduced

The stock validation condition was deliberately changed from:

`quantity > stock`

to:

`quantity >= stock`

This introduced an incorrect boundary condition where an order
for exactly the available stock was rejected.

### Test Used

`test_order_exactly_available_stock`

Input:

- Product: Pizza
- Available stock: 5
- Requested quantity: 5

Expected:

- Order should succeed
- Stock should become 0

Actual:

- Order was rejected with "Not enough stock for Pizza."

### Test Result

13 tests collected.

12 passed.

1 failed.

Failed test:

`test_order_exactly_available_stock`

### Diagnosis

The test correctly identified that the implementation was
incorrectly treating `quantity == stock` as insufficient stock.

### Correction

The condition should be:

`quantity > stock`

rather than:

`quantity >= stock`

### Attempts

1 deliberate defect introduced
2. Test suite executed
3. Regression detected
4. Defect corrected
5. Test suite rerun
---

## Session 3 – Maximum Product Quantity Feature

### Feature Request

Customers must not be allowed to order more than 5 units of the
same product in a single order, even when sufficient stock is available.

### AI Tool

VS Code AI coding agent

### AI Actions

The AI agent:
1. Inspected the order service.
2. Inspected the existing pytest suite.
3. Added backend maximum-quantity validation.
4. Added a test for quantity 6.
5. Ran the complete pytest suite.
6. Analyzed failures caused by the new validation rule.
7. Updated affected tests to reflect the new expected behavior.
8. Reran the complete test suite.

### Implementation

Added:

MAX_PER_PRODUCT = 5

The backend rejects quantities greater than 5 before order creation
or stock modification.

### First Test Run

3 tests failed.

The failures occurred because existing tests expected the previous
"Not enough stock" error for quantities above the new maximum.

### Diagnosis

The new maximum-per-product rule is evaluated before the stock check.
Therefore, quantities greater than 5 should produce the new maximum
quantity validation error.

### Correction

The affected tests were updated to assert the new expected validation
behavior.

### Final Result

14 tests passed.

### Attempts

2 test attempts:
1. Initial implementation → 3 failures
2. Test corrections → all tests passed

# Smart Canteen – AI Change Log

## 1. Purpose

This document records the use of AI-assisted development during the
Smart Canteen project.

It records:

- Feature requests given to AI
- AI-generated implementation changes
- Test results
- Failures encountered
- Failure diagnosis
- Corrections
- Number of attempts
- Final validation results

The objective is to maintain a transparent record of the
AI-assisted engineering workflow.

---

# 2. Initial Testing Baseline

Before introducing the new feature, the project contained a
pytest-based order test suite.

### Initial Result

```text
13 tests
13 passed
0 failed