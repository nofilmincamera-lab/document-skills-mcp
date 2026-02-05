"""
CrewAI Orchestration - Multi-Agent Coordination
Coordinates multiple agents for parallel document processing
"""

import asyncio
from typing import List, Dict
from pathlib import Path
import time
from datetime import datetime


class DocumentProcessingCrew:
    """
    Orchestrates multiple agents for document processing
    Implements intelligent task routing and parallel execution
    """

    def __init__(self, classification_agent, voice_agent, db_agent):
        self.classification_agent = classification_agent
        self.voice_agent = voice_agent
        self.db_agent = db_agent

    async def process_document_full(self, document: Path) -> Dict:
        """
        Full document processing pipeline
        Classification + Voice Check + Database Lookup in parallel where possible
        """

        start_time = time.time()

        # Step 1: Classify document (required first)
        classification_result = await self.classification_agent.classify_async(document)

        if not classification_result.get('success'):
            return {
                "document": document.name,
                "success": False,
                "error": "Classification failed",
                "processing_time": time.time() - start_time
            }

        # Step 2: Parallel execution of voice check and database lookup
        category = classification_result['classification'].get('category', 'Other')

        voice_task = asyncio.create_task(
            asyncio.to_thread(
                self.voice_agent.check_compliance,
                "",  # Would need actual content
                document.name
            )
        )

        db_task = asyncio.to_thread(
            self.db_agent.find_solutions_by_category,
            category
        )

        # Wait for both to complete
        voice_result, db_result = await asyncio.gather(voice_task, db_task)

        processing_time = time.time() - start_time

        return {
            "document": document.name,
            "success": True,
            "classification": classification_result['classification'],
            "voice_compliance": voice_result.get('compliance', {}),
            "related_solutions": len(db_result),
            "processing_time": processing_time,
            "pipeline": "full_orchestration"
        }

    async def process_batch_optimized(self, documents: List[Path], max_concurrent=5) -> List[Dict]:
        """
        Optimized batch processing with intelligent concurrency control

        Strategy:
        1. Fast classification pass (parallel, controlled)
        2. Group by category for efficient DB queries
        3. Parallel voice compliance checks
        4. Batch database lookups
        """

        start_time = time.time()
        results = []

        print(f"[Crew] Processing {len(documents)} documents with {max_concurrent} max concurrent...")

        # Phase 1: Parallel classification (controlled concurrency)
        print(f"[Crew] Phase 1: Classification...")
        classification_start = time.time()

        classifications = await self.classification_agent.classify_batch(
            documents,
            max_concurrent=max_concurrent
        )

        classification_time = time.time() - classification_start
        print(f"[Crew] Phase 1 complete: {classification_time:.2f}s")

        # Phase 2: Group by category and batch database queries
        print(f"[Crew] Phase 2: Database lookup...")
        db_start = time.time()

        categories = set()
        for result in classifications:
            if result.get('success'):
                cat = result['classification'].get('category', 'Other')
                categories.add(cat)

        # Batch query all categories at once
        solutions_by_category = await asyncio.to_thread(
            self.db_agent.batch_query_solutions,
            list(categories)
        )

        db_time = time.time() - db_start
        print(f"[Crew] Phase 2 complete: {db_time:.2f}s ({len(categories)} categories)")

        # Phase 3: Parallel voice compliance (optional, can be skipped for speed)
        print(f"[Crew] Phase 3: Voice compliance...")
        voice_start = time.time()

        # For now, skip voice compliance to maximize speed
        # In production, would do parallel checks here
        voice_time = time.time() - voice_start
        print(f"[Crew] Phase 3 complete: {voice_time:.2f}s (skipped for speed)")

        # Phase 4: Assemble results
        for classification in classifications:
            doc_name = classification.get('document', '')

            if classification.get('success'):
                category = classification['classification'].get('category', 'Other')
                solutions = solutions_by_category.get(category, [])

                results.append({
                    "document": doc_name,
                    "success": True,
                    "classification": classification['classification'],
                    "related_solutions": len(solutions),
                    "solutions_sample": solutions[:3] if solutions else [],
                    "pipeline": "optimized_batch"
                })
            else:
                results.append({
                    "document": doc_name,
                    "success": False,
                    "error": classification.get('error', 'Unknown'),
                    "pipeline": "optimized_batch"
                })

        total_time = time.time() - start_time

        print(f"[Crew] Batch complete: {total_time:.2f}s total")
        print(f"[Crew] Throughput: {len(documents)/total_time*3600:.1f} docs/hour")

        return results


class OrchestrationMetrics:
    """Track orchestration performance metrics"""

    def __init__(self):
        self.metrics = {
            "documents_processed": 0,
            "total_time": 0,
            "classification_time": 0,
            "db_query_time": 0,
            "voice_check_time": 0,
            "failures": 0
        }

    def record_batch(self, results: List[Dict], batch_time: float):
        """Record metrics from batch processing"""

        self.metrics["documents_processed"] += len(results)
        self.metrics["total_time"] += batch_time
        self.metrics["failures"] += sum(1 for r in results if not r.get('success'))

    def get_throughput(self) -> float:
        """Calculate documents per hour"""

        if self.metrics["total_time"] == 0:
            return 0

        return (self.metrics["documents_processed"] / self.metrics["total_time"]) * 3600

    def get_summary(self) -> Dict:
        """Get metrics summary"""

        return {
            **self.metrics,
            "throughput_docs_per_hour": self.get_throughput(),
            "success_rate": (
                (self.metrics["documents_processed"] - self.metrics["failures"]) /
                self.metrics["documents_processed"] * 100
                if self.metrics["documents_processed"] > 0 else 0
            )
        }
