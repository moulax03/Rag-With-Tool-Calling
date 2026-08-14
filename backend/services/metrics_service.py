from backend.services.llm_service import get_llm

llm = get_llm()


class MetricsService:

    def evaluate(self, query: str, context: str, answer: str):

        prompt = f"""
        You are an evaluation system.

        Evaluate the AI response based on:

        1. Groundedness (0 to 1):
           Is the answer supported by the provided context?

        2. Factuality (0 to 1):
           Is the answer factually correct?

        3. Relevance (0 to 1):
           Is the answer relevant to the question?

        4. Context Usage (0 to 1):
           How much of the provided context is used?

        Return ONLY JSON:

        {{
            "groundedness": float,
            "factuality": float,
            "relevance": float,
            "context_usage": float
        }}

        Question:
        {query}

        Context:
        {context}

        Answer:
        {answer}
        """

        response = llm.invoke(prompt)

        import json

        try:
            metrics = json.loads(response)
        except:
            metrics = {
                "groundedness": 0.0,
                "factuality": 0.0,
                "relevance": 0.0,
                "context_usage": 0.0
            }

        return metrics