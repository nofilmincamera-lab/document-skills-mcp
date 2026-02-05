# Table Slide Strategy Specification

**Status**: Phase 2 - Strategy Pattern  
**Category**: Data Presentation  
**Priority**: Medium  
**Version**: 1.0

---

## Overview

Generates data tables with professional formatting, highlighting, and comparison layouts. Essential for presenting structured data, metrics, and comparisons.

### Key Features
- Dynamic table generation from data arrays
- Header and row styling
- Cell highlighting (conditional formatting)
- Comparison tables (before/after, competitive analysis)
- Variable tag support for data binding
- Auto-sizing and overflow handling

---

## Layout Variants

### Variant 1: Simple Data Table
```
+----------------------------------------------------------+
| [Title]                                                  |
|                                                          |
| ┌──────────┬─────────┬─────────┬─────────┐            |
| │ Header 1 │ Header 2│ Header 3│ Header 4│            |
| ├──────────┼─────────┼─────────┼─────────┤            |
| │ Data 1   │ Data 2  │ Data 3  │ Data 4  │            |
| │ Data 5   │ Data 6  │ Data 7  │ Data 8  │            |
| └──────────┴─────────┴─────────┴─────────┘            |
+----------------------------------------------------------+
```

### Variant 2: Comparison Table (Before/After)
```
+----------------------------------------------------------+
| [Title]                                                  |
|                                                          |
| ┌─────────────┬────────────┬───────────┬──────────┐   |
| │ Metric      │ Before     │ After     │ Change   │   |
| ├─────────────┼────────────┼───────────┼──────────┤   |
| │ Cost        │ $100K      │ $60K      │ ↓ 40%    │   |
| │ Efficiency  │ 1x         │ 68x       │ ↑ 6700%  │   |
| │ Quality     │ 85%        │ 95%       │ ↑ 10%    │   |
| └─────────────┴────────────┴───────────┴──────────┘   |
+----------------------------------------------------------+
```

### Variant 3: Highlighted Cells
```
+----------------------------------------------------------+
| [Title]                                                  |
|                                                          |
| ┌──────────┬─────────┬─────────┬─────────┐            |
| │ Region   │ Q1      │ Q2      │ Q3      │            |
| ├──────────┼─────────┼─────────┼─────────┤            |
| │ North    │ 45%     │ 52%     │ [58%]   │ ← Best     |
| │ South    │ 38%     │ 41%     │ 43%     │            |
| │ East     │ [22%]   │ 28%     │ 35%     │ ← Worst    |
| └──────────┴─────────┴─────────┴─────────┘            |
+----------------------------------------------------------+
```

### Variant 4: Competitive Matrix
```
+----------------------------------------------------------+
| [Title]                                                  |
|                                                          |
| ┌──────────┬─────┬──────┬──────┬──────┐               |
| │ Feature  │ Us  │ Comp A│Comp B│Comp C│               |
| ├──────────┼─────┼──────┼──────┼──────┤               |
| │ Price    │ ✓   │  ✗   │  ✓   │  ✗   │               |
| │ Quality  │ ✓✓  │  ✓   │  ✓   │  ✗   │               |
| │ Speed    │ ✓✓  │  ✓   │  ✗   │  ✓   │               |
| └──────────┴─────┴──────┴──────┴──────┘               |
+----------------------------------------------------------+
```

---

## Content Structure

### Variable Template
```
Title: {{table_title}}

{{#with table_data}}
Headers: {{#each headers}}{{this}}{{/each}}
{{#each rows}}
Row: {{#each this}}{{this}}{{/each}}
{{/each}}
{{/with}}
```

### IR Definition
```python
TableSlideLayout = SlideLayout(
    name="Table Slide",
    type="table",
    content=ContentItem(
        type=ContentType.COLUMN,
        content=[
            ContentItem(
                type=ContentType.HEADING1,
                content="{{title}}",
                left=0.5, top=0.5
            ),
            ContentItem(
                type=ContentType.TABLE,
                content=[
                    ["Header1", "Header2", "Header3"],  # Headers
                    ["Data1", "Data2", "Data3"],         # Row 1
                    ["Data4", "Data5", "Data6"]          # Row 2
                ],
                left=1.0, top=1.5, width=11.33, height=5.0
            )
        ]
    )
)
```

---

## Table Features

### Conditional Formatting Rules
```python
class ConditionalFormatting:
    """Apply conditional formatting to table cells."""
    
    @staticmethod
    def highlight_max(values: List[float]) -> List[str]:
        """Highlight maximum value in green."""
        max_val = max(values)
        return ['highlight_green' if v == max_val else '' for v in values]
    
    @staticmethod
    def highlight_threshold(values: List[float], threshold: float) -> List[str]:
        """Highlight values above threshold."""
        return ['highlight_green' if v > threshold else 'highlight_red' for v in values]
    
    @staticmethod
    def gradient_fill(values: List[float]) -> List[str]:
        """Apply gradient fill based on value range."""
        min_val, max_val = min(values), max(values)
        range_val = max_val - min_val
        
        colors = []
        for v in values:
            intensity = (v - min_val) / range_val if range_val > 0 else 0
            # Generate color from light to dark green
            colors.append(f"gradient_{int(intensity * 100)}")
        
        return colors
```

---

## Implementation

```python
class TableSlideStrategy(SlideGenerationStrategy):
    """Generate table slides."""
    
    VARIANTS = ['simple', 'comparison', 'highlighted', 'competitive']
    MAX_ROWS_VISIBLE = 12
    MAX_COLS_VISIBLE = 6
    
    def generate(self, content: Dict, theme: Theme) -> SlideLayout:
        """Generate table slide from data."""
        data = content['table_data']
        variant = content.get('variant', 'simple')
        
        # Validate dimensions
        if len(data['rows']) > self.MAX_ROWS_VISIBLE:
            data = self._split_or_summarize(data)
        
        # Apply formatting
        if 'formatting_rules' in content:
            data = self._apply_conditional_formatting(data, content['formatting_rules'])
        
        return self._build_table_layout(data, variant, theme)
    
    def _apply_conditional_formatting(self, data: Dict, rules: List) -> Dict:
        """Apply conditional formatting rules."""
        formatted_data = data.copy()
        
        for rule in rules:
            if rule['type'] == 'highlight_max':
                # Apply highlighting logic
                pass
            elif rule['type'] == 'color_scale':
                # Apply color scale
                pass
        
        return formatted_data
```

---

## Data Integration

### From Claims Database
```python
def extract_table_from_claim(claim_id: str) -> Dict:
    """Extract table data from claims evidence."""
    claim = db.query(Claim).get(claim_id)
    evidence = json.loads(claim.evidence_json)
    
    # Extract metrics comparison
    metrics_data = {
        'headers': ['Metric', 'Current', 'Proposed', 'Improvement'],
        'rows': []
    }
    
    for metric in evidence.get('metrics', []):
        row = [
            metric['name'],
            metric['current_value'],
            metric['proposed_value'],
            f"+{metric['improvement']}%"
        ]
        metrics_data['rows'].append(row)
    
    return metrics_data
```

---

## Testing

```python
def test_simple_table():
    strategy = TableSlideStrategy()
    content = {
        'title': 'Quarterly Results',
        'table_data': {
            'headers': ['Q1', 'Q2', 'Q3', 'Q4'],
            'rows': [
                ['100', '120', '140', '160'],
                ['85', '95', '105', '115']
            ]
        }
    }
    layout = strategy.generate(content, FOUNDEVER_THEME)
    assert layout.type == 'table'
    
def test_conditional_formatting():
    strategy = TableSlideStrategy()
    content = {
        'title': 'Performance Metrics',
        'table_data': {...},
        'formatting_rules': [
            {'type': 'highlight_max', 'column': 3}
        ]
    }
    layout = strategy.generate(content, FOUNDEVER_THEME)
    # Verify highlighting applied
```

---

## Performance Targets
- Generation: <100ms for tables up to 50 cells
- Rendering: <500ms
- Large tables (100+ cells): <1s

---

## Questions for Review

1. Maximum table size (rows × columns)?
2. Support for merged cells?
3. Sortable headers (for interactive presentations)?
4. Export table data to CSV/Excel?
5. Support for nested tables?
6. Cell formulas/calculations?

---

**Status**: Ready for review and implementation
