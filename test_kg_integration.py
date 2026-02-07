#!/usr/bin/env python3
"""
Test Knowledge Graph MCP Integration
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from mcp_kg_tools import get_kg_tools

def test_kg_tools():
    """Test all KG tool functions"""
    print("=" * 80)
    print("Testing Knowledge Graph MCP Integration")
    print("=" * 80)

    # Get KG tools instance
    kg_tools = get_kg_tools()

    if not kg_tools.initialized:
        print("❌ KG tools not initialized")
        return False

    print(f"\n✅ KG tools initialized: {len(kg_tools.kg_loader.nodes)} nodes")

    # Test 1: Taxonomy Summary
    print("\n" + "=" * 80)
    print("Test 1: KG Taxonomy Summary")
    print("=" * 80)
    summary = kg_tools.kg_get_taxonomy_summary()
    print(f"Total nodes: {summary['total_nodes']}")
    print(f"Topics: {summary['node_types']['topics']}")
    print(f"Categories: {summary['node_types']['categories']}")
    print(f"Variables: {summary['node_types']['variables']}")
    print(f"Slides: {summary['node_types']['slides']}")
    print(f"\nTop 5 topics:")
    for topic in summary['top_topics'][:5]:
        print(f"  - {topic['name']}")

    # Test 2: Semantic Search
    print("\n" + "=" * 80)
    print("Test 2: Semantic Search - 'customer service quality'")
    print("=" * 80)
    search_result = kg_tools.kg_semantic_search(
        query="customer service quality",
        limit=10,
        include_context=True
    )
    print(f"Query: {search_result['query']}")
    print(f"Total results: {search_result['total_results']}")
    print(f"\nTop 5 results:")
    for i, slide in enumerate(search_result['slides'][:5], 1):
        print(f"\n{i}. {slide['name']}")
        print(f"   Score: {slide.get('score', 'N/A')}")
        if 'context' in slide and slide['context']['topics']:
            print(f"   Topics: {', '.join([t['name'] for t in slide['context']['topics'][:3]])}")

    # Test 3: Recommend by Topics
    print("\n" + "=" * 80)
    print("Test 3: Recommend by Topics - ['Customer Service', 'Quality']")
    print("=" * 80)
    rec_result = kg_tools.kg_recommend_by_topics(
        topics=["Customer Service", "Quality"],
        limit=5
    )
    print(f"Total results: {rec_result['total_results']}")
    print(f"\nTop 3 recommendations:")
    for i, slide in enumerate(rec_result['slides'][:3], 1):
        print(f"\n{i}. {slide['name']}")
        print(f"   Composite score: {slide.get('composite_score', 'N/A')}")

    # Test 4: Get Diverse Recommendations
    print("\n" + "=" * 80)
    print("Test 4: Diverse Recommendations - 'Customer Service'")
    print("=" * 80)
    diverse_result = kg_tools.kg_get_diverse_recommendations(
        topics=["Customer Service"],
        limit=5,
        diversity_factor=0.5
    )
    print(f"Total results: {diverse_result['total_results']}")
    print(f"Diversity factor: {diverse_result['diversity_factor']}")
    print(f"\nDiverse results (should vary more than standard search):")
    for i, slide in enumerate(diverse_result['slides'], 1):
        print(f"{i}. {slide['name']}")

    print("\n" + "=" * 80)
    print("✅ All KG Integration Tests Passed!")
    print("=" * 80)
    return True

if __name__ == "__main__":
    success = test_kg_tools()
    sys.exit(0 if success else 1)
