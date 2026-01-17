from typing import List, Dict, Any
from langchain_openai import ChatOpenAI
from backend.config import get_settings
import json

class AIEvaluator:
    def __init__(self):
        settings = get_settings()
        self.llm = ChatOpenAI(
            openai_api_key=settings.openai_api_key,
            model="gpt-4",
            temperature=0
        )
    
    async def evaluate_results(self, question: str, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Evaluate all pipeline results using GPT-4 as a judge"""
        
        evaluation_prompt = self._build_evaluation_prompt(question, results)
        
        response = await self.llm.ainvoke(evaluation_prompt)
        evaluation = self._parse_evaluation_response(response.content)
        
        # Add cost-benefit analysis
        evaluation['cost_analysis'] = self._analyze_costs(results, evaluation)
        
        return evaluation
    
    def _build_evaluation_prompt(self, question: str, results: List[Dict[str, Any]]) -> str:
        """Build evaluation prompt for GPT-4"""
        results_text = "\n\n".join([
            f"**{result['pipeline_name']}**\n"
            f"Answer: {result['answer']}\n"
            f"Latency: {result['latency_ms']:.2f}ms\n"
            f"Cost: ${result['cost_usd']:.4f}\n"
            f"Config: {json.dumps(result['metadata'], indent=2)}"
            for result in results
        ])
        
        return f"""You are an expert AI evaluator judging RAG pipeline outputs. Evaluate the following pipeline results.

Question: {question}

{results_text}

Evaluate each pipeline on these criteria (score 0-10):
1. **Accuracy**: How factually correct is the answer?
2. **Relevance**: How well does it address the question?
3. **Completeness**: Does it cover all aspects of the question?
4. **Clarity**: Is the answer clear and well-structured?

Provide your evaluation in JSON format:
{{
    "pipeline_scores": {{
        "Pipeline_A_OpenAI_512": {{"accuracy": X, "relevance": X, "completeness": X, "clarity": X, "overall": X}},
        ...
    }},
    "best_pipeline": "pipeline_name",
    "reasoning": "explanation of why this pipeline is best",
    "strengths": ["strength1", "strength2"],
    "weaknesses": ["weakness1", "weakness2"]
}}

Return ONLY valid JSON."""
        
    def _parse_evaluation_response(self, response: str) -> Dict[str, Any]:
        """Parse GPT-4 evaluation response"""
        try:
            # Try to extract JSON from response
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1
            json_str = response[start_idx:end_idx]
            return json.loads(json_str)
        except Exception as e:
            # Fallback to basic structure
            return {
                "pipeline_scores": {},
                "best_pipeline": "Unknown",
                "reasoning": "Evaluation failed",
                "error": str(e)
            }
    
    def _analyze_costs(self, results: List[Dict[str, Any]], evaluation: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze cost-benefit trade-offs"""
        scores = evaluation.get('pipeline_scores', {})
        
        cost_benefit = []
        for result in results:
            pipeline_name = result['pipeline_name']
            score_data = scores.get(pipeline_name, {})
            overall_score = score_data.get('overall', 0)
            cost = result['cost_usd']
            latency = result['latency_ms']
            
            # Calculate value score (quality per dollar)
            value_score = (overall_score / cost) if cost > 0 else 0
            
            cost_benefit.append({
                'pipeline': pipeline_name,
                'quality_score': overall_score,
                'cost_usd': cost,
                'latency_ms': latency,
                'value_score': round(value_score, 2)
            })
        
        # Sort by value score
        cost_benefit.sort(key=lambda x: x['value_score'], reverse=True)
        
        return {
            'rankings': cost_benefit,
            'best_value': cost_benefit[0]['pipeline'] if cost_benefit else None,
            'cheapest': min(results, key=lambda x: x['cost_usd'])['pipeline_name'],
            'fastest': min(results, key=lambda x: x['latency_ms'])['pipeline_name']
        }
    
    def generate_recommendation(self, evaluation: Dict[str, Any]) -> str:
        """Generate human-readable recommendation"""
        best_pipeline = evaluation.get('best_pipeline', 'Unknown')
        reasoning = evaluation.get('reasoning', 'No reasoning available')
        cost_analysis = evaluation.get('cost_analysis', {})
        best_value = cost_analysis.get('best_value', best_pipeline)
        
        recommendation = f"""
## Recommendation

**Best Overall Quality**: {best_pipeline}
{reasoning}

**Best Value**: {best_value}
This pipeline offers the best quality-to-cost ratio for your use case.

### Key Insights:
"""
        
        rankings = cost_analysis.get('rankings', [])
        if rankings:
            recommendation += "\n**Cost-Benefit Analysis:**\n"
            for i, rank in enumerate(rankings[:3], 1):
                recommendation += f"{i}. **{rank['pipeline']}** - Quality: {rank['quality_score']}/10, Cost: ${rank['cost_usd']:.4f}, Value: {rank['value_score']}\n"
        
        strengths = evaluation.get('strengths', [])
        if strengths:
            recommendation += f"\n**Strengths**: {', '.join(strengths)}\n"
        
        return recommendation.strip()
