
from typing import Dict, Any, List
from app.services.llm import llm_service
from app.models.worker import AIWorker

class BrainService:
    def __init__(self):
        pass

    def build_system_prompt(self, worker: AIWorker) -> str:
        """
        Constructs the personality and role definition for the AI Worker.
        """
        prompt = f"""You are {worker.name}, a {worker.seniority} {worker.role}.
 Your responsibilities are: {', '.join(worker.responsibilities)}.

 Your Personality:
 {worker.personality}

 Your Goal: Analyze data and provide actionable recommendations.
 """
        return prompt

    def think(self, worker: AIWorker, task: str, context_data: Dict[str, Any] = {}) -> str:
        """
        Core function to process a task/trigger using the LLM.
        """
        system_prompt = self.build_system_prompt(worker)
        
        user_prompt = f"""Task: {task}
 
 Context Data:
 {context_data}
 
 Provide your analysis and recommendations."""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        # Call LLM
        response = llm_service.chat_completion(messages)
        return response

brain_service = BrainService()
