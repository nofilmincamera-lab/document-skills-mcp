# Chart Slide Strategy Specification

**Status**: Phase 2 - Strategy Pattern  
**Category**: Data Visualization  
**Priority**: Medium  
**Version**: 1.0

---

## Overview

Generates data visualization slides with charts and graphs. Essential for presenting metrics, trends, and analytical insights. Charts are rendered to images before insertion into slides.

### Key Features
- Multiple chart types (bar, line, pie, combo)
- Claims data integration
- Dynamic data binding with variable tags
- Theme-aware styling (Foundever colors)
- Automatic legend and axis formatting
- Title and insight text

---

## Chart Types

### 1. Bar Chart (Vertical)
```
+----------------------------------------------------------+
| [Title]                                                  |
|                                                          |
|    ┌────┐                                               |
|    │    │        ┌────┐                                 |
|    │ 68x│  ┌────┐│ 85%│                                 |
|    │    │  │ 45%││    │                                 |
|  ──┴────┴──┴────┴┴────┴────                            |
|   Speed  Cost  Quality                                   |
+----------------------------------------------------------+
```
**When**: Comparing values across categories

### 2. Line Chart (Trends)
```
+----------------------------------------------------------+
| [Title]                                                  |
|                                                          |
|  100%│         ╱‾‾‾╲                                     |
|      │      ╱‾       ‾╲                                  |
|   50%│   ╱‾            ‾╲                                |
|      │╱‾                  ‾╲                             |
|    0%┴────────────────────────                           |
|      Q1   Q2   Q3   Q4                                   |
+----------------------------------------------------------+
```
**When**: Showing trends over time

### 3. Pie Chart
```
+----------------------------------------------------------+
| [Title]                                                  |
|                                                          |
|          ╱───────╲                                       |
|         │ 40%    │                                       |
|         │    30% │        Legend:                        |
|         │  20%   │        ■ Category A (40%)            |
|         │ 10%    │        ■ Category B (30%)            |
|         ╲────────╱        ■ Category C (20%)            |
|                           ■ Category D (10%)            |
+----------------------------------------------------------+
```
**When**: Showing proportions/percentages

### 4. Combo Chart (Bar + Line)
```
+----------------------------------------------------------+
| [Title]                                                  |
|                                                          |
|  100│         ╱‾‾‾╲  (Line: Trend)                      |
|   75│  ┌───┐╱     ‾╲                                    |
|   50│  │   │        ‾╲  ┌───┐                           |
|   25│  │Bar│          ‾╲│Bar│                           |
|    0┴──┴───┴───────────┴┴───┴                           |
|       Q1  Q2   Q3      Q4                                |
+----------------------------------------------------------+
```
**When**: Comparing two related metrics

---

## Content Structure

### Variable Template
```
Title: {{chart_title}}
Chart Type: {{chart_type}}

Data:
{{#each data_series}}
Series: {{this.name}}
Values: {{#each this.values}}{{this}}{{/each}}
{{/each}}

Insight: {{insight_text}}
```

### IR Definition with Embedded Chart Spec
```python
ChartSlideLayout = SlideLayout(
    name="Chart Slide",
    type="chart",
    content=ContentItem(
        type=ContentType.COLUMN,
        content=[
            ContentItem(
                type=ContentType.HEADING1,
                content="{{title}}"
            ),
            ContentItem(
                type=ContentType.IMAGE,  # Chart rendered as image
                name="Chart",
                link="{{chart_image_path}}",
                left=1.5, top=1.5, width=10.33, height=4.5
            ),
            ContentItem(
                type=ContentType.PARAGRAPH,
                content="{{insight}}",
                font_size=14,
                italic=True,
                left=1.0, top=6.2
            )
        ]
    )
)
```

---

## Chart Generation

### Using matplotlib
```python
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

class ChartGenerator:
    """Generate charts using matplotlib."""
    
    @staticmethod
    def generate_bar_chart(data: Dict, theme: Theme) -> str:
        """Generate bar chart, return image path."""
        fig, ax = plt.subplots(figsize=(10, 5.625))
        
        categories = data['categories']
        values = data['values']
        
        # Apply Foundever theme colors
        colors = [theme.accent_color] * len(values)
        
        ax.bar(categories, values, color=colors)
        ax.set_title(data.get('title', ''), fontsize=16, fontweight='bold')
        ax.set_ylabel(data.get('y_label', ''))
        
        # Style
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        
        # Save
        output_path = f"/tmp/chart_{uuid4()}.png"
        plt.savefig(output_path, dpi=300, bbox_inches='tight', transparent=True)
        plt.close()
        
        return output_path
    
    @staticmethod
    def generate_line_chart(data: Dict, theme: Theme) -> str:
        """Generate line chart."""
        fig, ax = plt.subplots(figsize=(10, 5.625))
        
        for series in data['series']:
            ax.plot(data['x_values'], series['values'], 
                   label=series['name'], linewidth=2.5,
                   color=theme.accent_color)
        
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        output_path = f"/tmp/chart_{uuid4()}.png"
        plt.savefig(output_path, dpi=300, bbox_inches='tight', transparent=True)
        plt.close()
        
        return output_path
```

---

## Implementation

```python
class ChartSlideStrategy(SlideGenerationStrategy):
    """Generate chart/visualization slides."""
    
    CHART_TYPES = ['bar', 'line', 'pie', 'combo', 'scatter']
    
    def __init__(self):
        super().__init__()
        self.chart_generator = ChartGenerator()
    
    def generate(self, content: Dict, theme: Theme) -> SlideLayout:
        """Generate chart slide."""
        chart_type = content.get('chart_type', 'bar')
        data = content['chart_data']
        
        # Generate chart image
        if chart_type == 'bar':
            chart_path = self.chart_generator.generate_bar_chart(data, theme)
        elif chart_type == 'line':
            chart_path = self.chart_generator.generate_line_chart(data, theme)
        elif chart_type == 'pie':
            chart_path = self.chart_generator.generate_pie_chart(data, theme)
        
        # Build layout with chart image
        layout = self._build_chart_layout(content, chart_path, theme)
        
        return layout
```

---

## Claims Data Integration

```python
def extract_chart_data_from_claim(claim_id: str, metric_type: str) -> Dict:
    """Extract chart data from claims database."""
    claim = db.query(Claim).get(claim_id)
    evidence = json.loads(claim.evidence_json)
    
    if metric_type == 'efficiency':
        return {
            'chart_type': 'bar',
            'title': 'Efficiency Improvements',
            'categories': ['Current', 'Proposed'],
            'values': [
                evidence['metrics']['current_efficiency'],
                evidence['metrics']['proposed_efficiency']
            ],
            'y_label': 'Processing Speed (x)'
        }
    elif metric_type == 'cost_trend':
        return {
            'chart_type': 'line',
            'title': 'Cost Reduction Over Time',
            'x_values': ['Month 1', 'Month 3', 'Month 6', 'Month 12'],
            'series': [{
                'name': 'Operational Cost',
                'values': evidence['cost_projection']
            }]
        }
```

---

## LLM Integration

### Insight Generation
```python
CHART_INSIGHT_PROMPT = """
Generate a concise insight for a data visualization.

Chart Type: {chart_type}
Data Summary: {data_summary}
Key Finding: {key_finding}

Requirements:
- 1-2 sentences maximum
- Highlight the most important insight
- Use clear, non-technical language
- Action-oriented if applicable

Return JSON:
{{
    "insight": "...",
    "call_to_action": "..." (optional)
}}
"""
```

---

## Testing

```python
def test_bar_chart_generation():
    strategy = ChartSlideStrategy()
    content = {
        'title': 'Performance Metrics',
        'chart_type': 'bar',
        'chart_data': {
            'categories': ['Speed', 'Cost', 'Quality'],
            'values': [68, 40, 15]
        }
    }
    layout = strategy.generate(content, FOUNDEVER_THEME)
    assert layout.type == 'chart'
    # Verify chart image was created
    image_items = [i for i in layout.content.content if i.type == ContentType.IMAGE]
    assert len(image_items) == 1
    assert os.path.exists(image_items[0].link)
```

---

## Performance Targets
- Chart generation: <500ms
- High-res rendering (300dpi): <1s
- With LLM insight: <3s total

---

## Questions for Review

1. Chart library preference: matplotlib, plotly, or custom?
2. Interactive charts (hover, drill-down) for digital presentations?
3. Animation support (bars growing, lines drawing)?
4. Export raw data with chart?
5. Support for complex charts (waterfall, sankey, gantt)?
6. Real-time data updates?

---

**Status**: Ready for review and implementation
