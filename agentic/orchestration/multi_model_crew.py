"""
Multi-Model Crew Orchestration
Intelligent routing between fast and complex models for optimal throughput
"""

import asyncio
from typing import List, Dict
from pathlib import Path
import time


class MultiModelCrew:
    """
    Orchestrates processing across multiple specialized models

    Strategy:
    1. Fast triage with qwen2.5:7b (3-5s per doc)
    2. Route complex docs to gpt-oss:120b (15-20s per doc)
    3. Process both streams in parallel
    4. Combine results

    Expected: 3-4x speedup vs single large model
    """

    def __init__(self, fast_classifier, complex_classifier, voice_agent, db_agent):
        self.fast_classifier = fast_classifier  # FastClassifierAgent (qwen2.5:7b)
        self.complex_classifier = complex_classifier  # ClassificationAgent (gpt-oss:120b)
        self.voice_agent = voice_agent
        self.db_agent = db_agent

    async def process_with_routing(self, documents: List[Path], max_concurrent=5) -> Dict:
        """
        Multi-model processing with intelligent complexity routing

        Returns:
        - results: List of processing results
        - metrics: Performance breakdown
        """

        start_time = time.time()

        print(f"\n[MultiModel] Processing {len(documents)} documents...")
        print(f"[MultiModel] Strategy: Fast triage → Intelligent routing → Parallel execution")

        # Phase 1: Fast triage with small model
        print(f"\n[MultiModel] Phase 1: Fast triage with qwen2.5:7b...")
        triage_start = time.time()

        triage_results = await self.fast_classifier.triage_batch(
            documents,
            max_concurrent=max_concurrent
        )

        triage_time = time.time() - triage_start

        simple_docs = triage_results['simple']
        complex_docs = triage_results['complex']

        print(f"[MultiModel] Phase 1 complete: {triage_time:.2f}s")
        print(f"[MultiModel]   Simple: {len(simple_docs)} docs (high confidence)")
        print(f"[MultiModel]   Complex: {len(complex_docs)} docs (need large model)")
        print(f"[MultiModel]   Complexity ratio: {triage_results['complexity_ratio']:.1%}")

        # Phase 2: Parallel processing of complex docs with large model
        if complex_docs:
            print(f"\n[MultiModel] Phase 2: Complex analysis with gpt-oss:120b...")
            complex_start = time.time()

            complex_paths = [item['document'] for item in complex_docs]
            complex_results = await self.complex_classifier.classify_batch(
                complex_paths,
                max_concurrent=2  # Limit for large model
            )

            complex_time = time.time() - complex_start
            print(f"[MultiModel] Phase 2 complete: {complex_time:.2f}s")
            print(f"[MultiModel]   Average: {complex_time/len(complex_docs):.1f}s per complex doc")
        else:
            complex_results = []
            complex_time = 0
            print(f"\n[MultiModel] Phase 2: Skipped (no complex docs)")

        # Phase 3: Database integration
        print(f"\n[MultiModel] Phase 3: Database lookup...")
        db_start = time.time()

        # Collect all categories
        categories = set()

        for item in simple_docs:
            if item['classification'].get('success'):
                cat = item['classification']['classification'].get('category', 'Other')
                categories.add(cat)

        for result in complex_results:
            if result.get('success'):
                cat = result['classification'].get('category', 'Other')
                categories.add(cat)

        # Batch query
        solutions_by_category = await asyncio.to_thread(
            self.db_agent.batch_query_solutions,
            list(categories)
        )

        db_time = time.time() - db_start
        print(f"[MultiModel] Phase 3 complete: {db_time:.2f}s ({len(categories)} categories)")

        # Phase 4: Assemble results
        print(f"\n[MultiModel] Phase 4: Assembling results...")

        all_results = []

        # Add simple doc results
        for item in simple_docs:
            classification = item['classification']
            if classification.get('success'):
                category = classification['classification'].get('category', 'Other')
                solutions = solutions_by_category.get(category, [])

                all_results.append({
                    "document": classification.get('document', ''),
                    "success": True,
                    "classification": classification['classification'],
                    "related_solutions": len(solutions),
                    "solutions_sample": solutions[:3] if solutions else [],
                    "model": "qwen2.5:7b",
                    "routing": "simple",
                    "pipeline": "multi_model"
                })
            else:
                all_results.append({
                    "document": classification.get('document', ''),
                    "success": False,
                    "error": classification.get('error', 'Fast classification failed'),
                    "model": "qwen2.5:7b",
                    "routing": "simple",
                    "pipeline": "multi_model"
                })

        # Add complex doc results
        for result in complex_results:
            if result.get('success'):
                category = result['classification'].get('category', 'Other')
                solutions = solutions_by_category.get(category, [])

                all_results.append({
                    "document": result.get('document', ''),
                    "success": True,
                    "classification": result['classification'],
                    "related_solutions": len(solutions),
                    "solutions_sample": solutions[:3] if solutions else [],
                    "model": "gpt-oss:120b-analytics",
                    "routing": "complex",
                    "pipeline": "multi_model"
                })
            else:
                all_results.append({
                    "document": result.get('document', ''),
                    "success": False,
                    "error": result.get('error', 'Complex classification failed'),
                    "model": "gpt-oss:120b-analytics",
                    "routing": "complex",
                    "pipeline": "multi_model"
                })

        total_time = time.time() - start_time

        # Calculate metrics
        success_count = sum(1 for r in all_results if r.get('success'))
        throughput = len(documents) / total_time * 3600

        print(f"\n[MultiModel] ✅ Complete!")
        print(f"[MultiModel] Total time: {total_time:.2f}s")
        print(f"[MultiModel] Success: {success_count}/{len(documents)} ({success_count/len(documents)*100:.1f}%)")
        print(f"[MultiModel] Throughput: {throughput:.1f} docs/hour")

        metrics = {
            "total_time": total_time,
            "triage_time": triage_time,
            "complex_processing_time": complex_time,
            "db_time": db_time,
            "total_documents": len(documents),
            "simple_documents": len(simple_docs),
            "complex_documents": len(complex_docs),
            "complexity_ratio": triage_results['complexity_ratio'],
            "success_count": success_count,
            "success_rate": success_count / len(documents) * 100 if documents else 0,
            "throughput_per_hour": throughput,
            "avg_time_per_doc": total_time / len(documents) if documents else 0
        }

        return {
            "results": all_results,
            "metrics": metrics
        }

    async def compare_with_legacy(self, documents: List[Path]) -> Dict:
        """
        Compare multi-model performance with single-model baseline
        For A/B testing and validation
        """

        print("\n" + "="*70)
        print("MULTI-MODEL A/B COMPARISON")
        print("="*70)

        # Run multi-model processing
        print("\n--- MULTI-MODEL PROCESSING ---")
        multi_result = await self.process_with_routing(documents)

        # Calculate comparison metrics
        multi_metrics = multi_result['metrics']

        # Estimate legacy performance (from Phase 2 data)
        # Legacy: ~14.5s per doc with single large model
        legacy_time_estimate = len(documents) * 14.5
        legacy_throughput_estimate = len(documents) / legacy_time_estimate * 3600

        speedup = legacy_time_estimate / multi_metrics['total_time'] if multi_metrics['total_time'] > 0 else 0

        comparison = {
            "multi_model": {
                "time": multi_metrics['total_time'],
                "throughput": multi_metrics['throughput_per_hour'],
                "success_rate": multi_metrics['success_rate']
            },
            "legacy_baseline": {
                "time": legacy_time_estimate,
                "throughput": legacy_throughput_estimate,
                "success_rate": 95  # Expected with 180s timeout
            },
            "improvement": {
                "speedup": speedup,
                "throughput_increase": (multi_metrics['throughput_per_hour'] / legacy_throughput_estimate - 1) * 100,
                "time_saved": legacy_time_estimate - multi_metrics['total_time']
            }
        }

        print("\n" + "="*70)
        print("COMPARISON RESULTS")
        print("="*70)
        print(f"\nMulti-Model: {multi_metrics['total_time']:.1f}s | {multi_metrics['throughput_per_hour']:.0f} docs/hr")
        print(f"Legacy Est:  {legacy_time_estimate:.1f}s | {legacy_throughput_estimate:.0f} docs/hr")
        print(f"\n🚀 Speedup: {speedup:.2f}x")
        print(f"⚡ Throughput increase: {comparison['improvement']['throughput_increase']:.1f}%")
        print(f"⏱️  Time saved: {comparison['improvement']['time_saved']:.1f}s")
        print("="*70)

        return {
            "multi_model_results": multi_result,
            "comparison": comparison
        }
