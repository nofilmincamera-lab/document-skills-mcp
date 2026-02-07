#!/usr/bin/env python3
"""
Knowledge Graph MCP Tools
Expose KG semantic search and recommendation capabilities via MCP
"""
import sys
from pathlib import Path
from typing import List, Dict, Optional

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from knowledge_graph.kg_loader import KnowledgeGraphLoader
from knowledge_graph.kg_query import KGQueryEngine
from knowledge_graph.kg_recommender import KGRecommender

class KGMCPTools:
    """Knowledge Graph tools for MCP server"""

    def __init__(self, kg_path: str = None):
        """
        Initialize KG tools.

        Args:
            kg_path: Path to unified_knowledge_graph.json
        """
        if kg_path is None:
            kg_path = str(Path(__file__).parent / "Slide Library" / "knowledge_graph_output" / "unified_knowledge_graph.json")

        self.kg_path = kg_path
        self.kg_loader = None
        self.query_engine = None
        self.recommender = None
        self.initialized = False

        try:
            self._initialize()
        except Exception as e:
            print(f"Warning: KG initialization failed: {e}")

    def _initialize(self):
        """Load Knowledge Graph"""
        # Initialize loader
        kg_dir = str(Path(self.kg_path).parent)
        self.kg_loader = KnowledgeGraphLoader(kg_path=kg_dir)

        # Initialize query engine and recommender
        self.query_engine = KGQueryEngine(self.kg_loader)
        self.recommender = KGRecommender(self.kg_loader)

        self.initialized = True
        print(f"✅ Knowledge Graph initialized: {len(self.kg_loader.nodes)} nodes")

    def kg_semantic_search(
        self,
        query: str,
        limit: int = 50,
        include_context: bool = True
    ) -> Dict:
        """
        Semantic search using Knowledge Graph.

        Workflow:
        1. Parse query into keywords
        2. Find matching topics/categories/variables in KG
        3. Get connected slides with relationship scores
        4. Return top N candidates with context

        Args:
            query: Search query (e.g., "customer service quality assurance")
            limit: Max slides to return (default 50)
            include_context: Include relationship context

        Returns:
            Dict with slides and context information
        """
        if not self.initialized:
            return {'error': 'Knowledge Graph not initialized'}

        # Parse query into keywords
        keywords = [word.strip() for word in query.split() if len(word.strip()) > 2]

        # Use recommender for keyword-based search
        results = self.recommender.recommend_by_keywords(keywords, limit=limit)

        # Enhance with context if requested
        if include_context:
            for result in results:
                # Get full taxonomy for each slide
                taxonomy = self.query_engine.find_taxonomy_for_slide(result['name'])
                result['context'] = {
                    'topics': [{'name': t['name'], 'similarity': t.get('similarity', 0.0)}
                              for t in taxonomy['topics'][:5]],
                    'categories': [{'name': c['name'], 'similarity': c.get('similarity', 0.0)}
                                  for c in taxonomy['categories'][:3]],
                    'variables': [{'name': v['name']}
                                 for v in taxonomy['variables'][:5]]
                }

        return {
            'query': query,
            'total_results': len(results),
            'slides': results,
            'kg_stats': {
                'total_nodes': len(self.kg_loader.nodes),
                'total_connections': len(self.kg_loader.connections)
            }
        }

    def kg_recommend_by_topics(
        self,
        topics: List[str],
        categories: List[str] = None,
        variables: List[str] = None,
        limit: int = 50
    ) -> Dict:
        """
        Multi-factor recommendation by topics, categories, and variables.

        Scoring:
        - Topic relevance: 40%
        - Category matching: 25%
        - Variable compatibility: 20%
        - Slide similarity: 15%

        Args:
            topics: List of topic names (required)
            categories: Optional category names
            variables: Optional variable names
            limit: Max slides to return

        Returns:
            Dict with ranked slides and composite scores
        """
        if not self.initialized:
            return {'error': 'Knowledge Graph not initialized'}

        results = self.recommender.recommend_by_topics(
            topics=topics,
            categories=categories or [],
            variables=variables or [],
            limit=limit
        )

        # Add context for each result
        for result in results:
            taxonomy = self.query_engine.find_taxonomy_for_slide(result['name'])
            result['full_context'] = taxonomy

        return {
            'query_context': {
                'topics': topics,
                'categories': categories or [],
                'variables': variables or []
            },
            'total_results': len(results),
            'slides': results,
            'scoring_weights': {
                'topic_relevance': '40%',
                'category_matching': '25%',
                'variable_compatibility': '20%',
                'slide_similarity': '15%'
            }
        }

    def kg_find_similar_slides(
        self,
        slide_path: str,
        limit: int = 20
    ) -> Dict:
        """
        Find slides similar to a given slide using KG relationships.

        Args:
            slide_path: Source slide file path
            limit: Max similar slides to return

        Returns:
            Dict with similar slides ranked by composite score
        """
        if not self.initialized:
            return {'error': 'Knowledge Graph not initialized'}

        # Get similar slides
        results = self.recommender.recommend_similar_to_slide(
            slide_path=slide_path,
            limit=limit
        )

        # Get source slide taxonomy
        source_taxonomy = self.query_engine.find_taxonomy_for_slide(slide_path)

        return {
            'source_slide': slide_path,
            'source_taxonomy': source_taxonomy,
            'similar_slides': results,
            'total_results': len(results)
        }

    def kg_explain_recommendation(
        self,
        slide_id: str,
        query_topics: List[str],
        query_categories: List[str] = None,
        query_variables: List[str] = None
    ) -> Dict:
        """
        Explain why a slide was recommended.

        Args:
            slide_id: Slide ID from KG
            query_topics: Topics used in query
            query_categories: Categories used in query
            query_variables: Variables used in query

        Returns:
            Dict with detailed explanation
        """
        if not self.initialized:
            return {'error': 'Knowledge Graph not initialized'}

        query_context = {
            'topics': query_topics,
            'categories': query_categories or [],
            'variables': query_variables or []
        }

        explanation = self.recommender.explain_recommendation(
            slide_id=slide_id,
            query_context=query_context
        )

        return explanation

    def kg_get_diverse_recommendations(
        self,
        topics: List[str],
        limit: int = 20,
        diversity_factor: float = 0.3
    ) -> Dict:
        """
        Get diverse slide recommendations (avoid redundancy).

        Args:
            topics: List of topic names
            limit: Max slides to return
            diversity_factor: 0-1, higher = more diverse

        Returns:
            Dict with diverse slide recommendations
        """
        if not self.initialized:
            return {'error': 'Knowledge Graph not initialized'}

        results = self.recommender.get_diverse_recommendations(
            topics=topics,
            limit=limit,
            diversity_factor=diversity_factor
        )

        return {
            'topics': topics,
            'diversity_factor': diversity_factor,
            'total_results': len(results),
            'slides': results
        }

    def kg_get_taxonomy_summary(self) -> Dict:
        """
        Get summary of Knowledge Graph taxonomy.

        Returns:
            Dict with node counts by type
        """
        if not self.initialized:
            return {'error': 'Knowledge Graph not initialized'}

        # Count nodes by type
        topics = self.kg_loader.get_nodes_by_type('topic')
        categories = self.kg_loader.get_nodes_by_type('category')
        variables = self.kg_loader.get_nodes_by_type('variable')
        slides = self.kg_loader.get_nodes_by_type('slide')

        return {
            'total_nodes': len(self.kg_loader.nodes),
            'total_connections': len(self.kg_loader.connections),
            'node_types': {
                'topics': len(topics),
                'categories': len(categories),
                'variables': len(variables),
                'slides': len(slides)
            },
            'top_topics': [{'name': t.name, 'id': t.id} for t in topics[:10]],
            'top_categories': [{'name': c.name, 'id': c.id} for c in categories[:10]]
        }

    def kg_get_slide_context(self, slide_path: str) -> Dict:
        """
        Get complete KG context for a specific slide.

        Args:
            slide_path: Slide file path

        Returns:
            Dict with all taxonomy connections
        """
        if not self.initialized:
            return {'error': 'Knowledge Graph not initialized'}

        taxonomy = self.query_engine.find_taxonomy_for_slide(slide_path)

        # Get connection strengths
        slide_node = self.query_engine._find_node_by_name(slide_path, 'slide')
        connections = []

        if slide_node:
            all_connections = self.kg_loader.get_connections_for_node(slide_node.id)
            for conn in all_connections:
                other_id = conn.target if conn.source == slide_node.id else conn.source
                other_node = self.kg_loader.get_node(other_id)
                connections.append({
                    'target_name': other_node.name,
                    'target_type': other_node.type,
                    'similarity': conn.similarity,
                    'reason': conn.reason if hasattr(conn, 'reason') else None
                })

        return {
            'slide': slide_path,
            'taxonomy': taxonomy,
            'connections': connections,
            'total_connections': len(connections)
        }


# Singleton instance
_kg_tools_instance = None

def get_kg_tools() -> KGMCPTools:
    """Get singleton KG tools instance"""
    global _kg_tools_instance
    if _kg_tools_instance is None:
        _kg_tools_instance = KGMCPTools()
    return _kg_tools_instance
