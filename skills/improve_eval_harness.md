# Skill: Improve Eval Harness

## Description
Enhance the evaluation harness in `backend/evals/` to add new metrics, test cases, or regression gates for better pipeline validation.

## When to Use
- When adding new agents that need evaluation
- When discovering new failure modes in existing agents
- When implementing continuous evaluation gates
- When expanding ground truth data

## Steps
1. **Identify Metric Gaps**: Review current metrics in `metrics.py` and `run_evals.py`
2. **Add Ground Truth**: Extend `ground_truth.json` with new test cases
3. **Implement New Metrics**: Add calculation functions in `metrics.py`
4. **Update Runner**: Modify `run_evals.py` to compute new metrics
5. **Add Regression Gates**: Update environment variables and checks
6. **Test Harness**: Run evals to ensure new metrics work correctly

## Current Metrics
- **Recall**: Fraction of known flaws detected
- **Precision**: Fraction of flagged items that are actual flaws
- **Hallucination Rate**: Fraction of flagged items not in ground truth

## Potential Improvements
- **Citation Accuracy**: Specific metrics for citation verification
- **Fact Check Coverage**: Metrics for cross-document consistency
- **Confidence Calibration**: Evaluate if confidence scores match actual accuracy
- **Latency Metrics**: Performance benchmarks
- **Robustness Tests**: Edge cases and adversarial inputs

## Template for New Metric
```python
def calculate_new_metric(predictions: list, ground_truth: dict) -> float:
    """Calculate [metric name] between predictions and ground truth.
    
    Args:
        predictions: List of pipeline outputs
        ground_truth: Expected results
        
    Returns:
        Metric value between 0.0 and 1.0
    """
    # Implementation
    pass
```

## Best Practices
- Use statistical significance tests for metric comparisons
- Include confidence intervals in reports
- Store historical metrics for trend analysis
- Make metrics interpretable for debugging